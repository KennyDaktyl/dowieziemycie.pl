"""transfer247.pl price list of December 2026 (profitability review of
19.12.2026, EUR at 4.30 zł rounded to a whole euro).

    manage.py update_prices_2026_12 --dry-run   # table old -> new, saves nothing
    manage.py update_prices_2026_12             # saves, in one transaction

Changes only the vehicle price rows (FixedRouteVehiclePrice /
TourVehiclePrice) of the VW Multivan; any other vehicle's row is listed and
left alone. Bookings keep the price they were made at (Booking.price is a
snapshot). Each row is saved with .save(), so the same signals as an Admin
save run: cache revalidation (tags fixed-routes / tours) and IndexNow.
Running it again changes nothing.
"""

from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.content import indexnow, revalidation
from apps.content.models import FixedRoute, FixedRouteVehiclePrice, Tour, TourVehiclePrice
from apps.fleet.models import Vehicle

SITE = "transfer247"
EUR_RATE = Decimal("4.30")

# slug: (PLN, EUR)
ROUTE_PRICES = {
    "balice-krakow": (189, 44),
    "transfer-na-lotnisko-balice": (179, 42),
    "dworzec-balice": (189, 44),
    "balice-zakopane": (699, 163),
    "zakopane-balice": (699, 163),
    "krakow-zakopane": (699, 163),
    "balice-katowice": (529, 123),
    "katowice-balice": (529, 123),
    "katowice-krakow": (629, 146),
    "krakow-pyrzowice": (629, 146),
    "balice-warszawa": (1499, 349),
    "warszawa-balice": (1499, 349),
    "balice-wroclaw": (1249, 290),
    "wroclaw-balice": (1249, 290),
    "balice-rzeszow": (999, 232),
    "rzeszow-balice": (999, 232),
    "pyrzowice-zakopane": (1149, 267),
    "zakopane-pyrzowice": (1149, 267),
    "pyrzowice-warszawa": (1599, 372),
    "warszawa-pyrzowice": (1599, 372),
    "pyrzowice-wroclaw": (1249, 290),
    "wroclaw-pyrzowice": (1249, 290),
    "pyrzowice-rzeszow": (1299, 302),
    "rzeszow-pyrzowice": (1299, 302),
    "dworzec-energylandia": (349, 81),
}

TOUR_PRICES = {
    "auschwitz-birkenau-transfer247": (849, 197),
    "wieliczka-transfer247": (499, 116),
    "krakow-energylandia": (699, 163),
    "krakow-splyw-dunajcem": (1099, 256),
    "krakow-zakopane": (1299, 302),
}


def _money(value):
    return f"{value:.0f}" if value is not None else "—"


class Command(BaseCommand):
    help = "transfer247.pl: ceny tras i wycieczek z grudnia 2026 (VW Multivan). --dry-run pokazuje tabelę i nic nie zapisuje."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Pokaż zmiany, nic nie zapisuj.")
        parser.add_argument("--vehicle", type=int, help="Id pojazdu, jeśli Multivan nie da się wybrać jednoznacznie.")

    def handle(self, *args, dry_run=False, vehicle=None, **options):
        vehicle = self._vehicle(vehicle)
        self.stdout.write(f"Pojazd: #{vehicle.pk} {vehicle.name} {vehicle.model}")
        self.changed = 0
        self.warnings = []
        with transaction.atomic():
            self._apply("Trasy", FixedRoute, FixedRouteVehiclePrice, "route", ROUTE_PRICES, vehicle, dry_run)
            self._apply("Wycieczki", Tour, TourVehiclePrice, "tour", TOUR_PRICES, vehicle, dry_run)
            if dry_run:
                transaction.set_rollback(True)
        if not dry_run and self.changed:
            # The signals queued revalidation and IndexNow for after the
            # commit; send them now rather than waiting for the process end.
            revalidation.flush_now()
            indexnow.flush_now()
        for warning in self.warnings:
            self.stdout.write(self.style.WARNING(f"! {warning}"))
        summary = f"Zmienionych cen: {self.changed}."
        self.stdout.write(f"{summary} --dry-run: nic nie zapisano." if dry_run else summary)

    def _vehicle(self, pk):
        if pk is not None:
            try:
                return Vehicle.objects.get(pk=pk)
            except Vehicle.DoesNotExist:
                raise CommandError(f"Nie ma pojazdu #{pk}.")
        found = list(Vehicle.objects.filter(is_active=True, model__icontains="multivan"))
        if len(found) != 1:
            names = ", ".join(f"#{v.pk} {v.name} {v.model}" for v in Vehicle.objects.all())
            raise CommandError(f"Nie da się jednoznacznie wybrać Multivana ({len(found)} trafień). "
                               f"Podaj --vehicle <id>. Pojazdy: {names}")
        return found[0]

    def _apply(self, heading, model, price_model, fk, prices, vehicle, dry_run):
        self.stdout.write(f"\n{heading}:")
        self.stdout.write(f"  {'slug':<32} {'stara PLN/EUR':>15}    {'nowa PLN/EUR':>14}")
        for slug, (pln, eur) in prices.items():
            obj = model.objects.filter(site=SITE, slug=slug).first()
            if obj is None:
                self.warnings.append(f"{heading.lower()}: brak {slug} w bazie — pominięto.")
                continue
            for other in price_model.objects.filter(**{fk: obj}).exclude(vehicle=vehicle).select_related("vehicle"):
                self.warnings.append(
                    f"{slug}: cena dla innego pojazdu ({other.vehicle.name} {other.vehicle.model}: "
                    f"{_money(other.price)} zł / {_money(other.price_eur)} €) — nie zmieniam."
                )
            row = price_model.objects.filter(**{fk: obj, "vehicle": vehicle}).first()
            new_pln, new_eur = Decimal(pln), Decimal(eur)
            if row is None:
                self.warnings.append(f"{slug}: brak ceny dla {vehicle.name} {vehicle.model} — pominięto (dodaj w Admin).")
                continue
            old = f"{_money(row.price)} / {_money(row.price_eur)}"
            new = f"{pln} / {eur}"
            if row.price == new_pln and row.price_eur == new_eur:
                self.stdout.write(f"  {slug:<32} {old:>15}    bez zmian")
                continue
            self.stdout.write(f"  {slug:<32} {old:>15} -> {new:>14}")
            self.changed += 1
            if not dry_run:
                row.price, row.price_eur = new_pln, new_eur
                row.save(update_fields=["price", "price_eur"])
