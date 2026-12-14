from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Max

from apps.content import indexnow
from apps.content.models import FixedRoute, FixedRoutePhoto, FixedRouteVehiclePrice
from apps.content.revalidation import flush_now
from apps.content.seed.long_airport_routes import AIRPORT, FAQ_HEADINGS, LINK_EDITS, MARKER, ROUTES
from apps.fleet.models import Vehicle

SITE = "transfer247"
PHOTO_SOURCE = "balice-zakopane"
TEXT_FIELDS = [
    "name_pl", "name_en", "h1_pl", "h1_en", "seo_title_pl", "seo_title_en",
    "seo_description_pl", "seo_description_en", "body_pl", "body_en",
    "name_de", "h1_de", "seo_title_de", "seo_description_de", "body_de",
]


class Command(BaseCommand):
    help = (
        "transfer247.pl: creates or updates (by slug) the airport routes Balice – Warszawa / Wrocław / Rzeszów "
        "with their texts, price for the VW Multivan and the photos of balice-zakopane, then adds links to them "
        "in balice-krakow, balice-zakopane and transfer-na-lotnisko-balice. Safe to run again: texts and prices "
        "are overwritten with the seed, links are added once. A link whose anchor heading is missing is not "
        "guessed: the command prints the text to paste in Admin."
    )

    def add_arguments(self, parser):
        parser.add_argument("--vehicle", type=int, help="Vehicle id for the price (default: the active Multivan).")
        parser.add_argument("--dry-run", action="store_true", help="Show what would change, save nothing.")

    def handle(self, *args, vehicle=None, dry_run=False, **options):
        vehicle = self._vehicle(vehicle)
        self.stdout.write(f"Pojazd: #{vehicle.pk} {vehicle.name} {vehicle.model} ({vehicle.plate})")
        with transaction.atomic():
            self._routes(vehicle)
            self._links()
            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING("--dry-run: nic nie zapisano."))
        if not dry_run:
            flush_now()
            indexnow.flush_now()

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

    def _routes(self, vehicle):
        slugs = [r["slug"] for r in ROUTES]
        last = (FixedRoute.objects.filter(site=SITE, category=FixedRoute.Category.LOTNISKO)
                .exclude(slug__in=slugs).aggregate(m=Max("order"))["m"] or 0)
        photos = list(FixedRoutePhoto.objects.filter(route__slug=PHOTO_SOURCE))
        if not photos:
            self.stdout.write(self.style.WARNING(f"! {PHOTO_SOURCE} nie ma zdjęć — nowe trasy będą bez galerii."))

        for i, data in enumerate(ROUTES, start=1):
            dropoff = data["dropoff"]
            defaults = {field: data[field] for field in TEXT_FIELDS}
            defaults.update(
                site=SITE,
                category=FixedRoute.Category.LOTNISKO,
                duration=data["duration"],
                duration_minutes=data["duration_minutes"],
                default_pickup_label=AIRPORT["label"],
                default_pickup_lat=Decimal(AIRPORT["lat"]),
                default_pickup_lng=Decimal(AIRPORT["lng"]),
                default_dropoff_label=dropoff["label"],
                default_dropoff_lat=Decimal(dropoff["lat"]),
                default_dropoff_lng=Decimal(dropoff["lng"]),
                order=last + i,
                is_published=True,
            )
            route, created = FixedRoute.objects.update_or_create(slug=data["slug"], defaults=defaults)
            route.full_clean()
            FixedRouteVehiclePrice.objects.update_or_create(
                route=route, vehicle=vehicle,
                defaults={"price": Decimal(data["price"]), "price_eur": Decimal(data["price_eur"])},
            )
            other_prices = route.vehicle_prices.exclude(vehicle=vehicle)
            if other_prices.exists():
                self.stdout.write(self.style.WARNING(
                    f"  ! {route.slug} ma też ceny dla innych pojazdów (zostawione): "
                    + ", ".join(str(p) for p in other_prices)))
            if not route.photos.exists():
                for photo in photos:
                    # Same files, new rows: deleting a photo row never deletes
                    # its file, so the routes can share them.
                    FixedRoutePhoto.objects.create(
                        route=route, image=photo.image.name, thumbnail=photo.thumbnail.name,
                        caption=photo.caption, order=photo.order,
                    )
            self.stdout.write(self.style.SUCCESS(
                f"{'+' if created else '~'} {route.slug}: {data['price']} zł / {data['price_eur']} €, "
                f"{route.duration}, order {route.order}, zdjęć {route.photos.count()}"))

    def _links(self):
        for slug, field, edit in LINK_EDITS:
            route = FixedRoute.objects.filter(slug=slug).first()
            if route is None:
                self.stdout.write(self.style.WARNING(f"! {slug}: brak trasy, pomijam linki"))
                continue
            body = getattr(route, field)
            if MARKER in body:
                self.stdout.write(f"= {slug}.{field}: linki już są")
                continue
            new_body = add_links(body, edit)
            if new_body is None:
                self.stdout.write(self.style.ERROR(
                    f"! {slug}.{field}: nie znalazłem nagłówka {edit['headings']} — wklej ręcznie w Admin:\n"
                    f"{edit['block']}\n"))
                continue
            setattr(route, field, new_body)
            route.save(update_fields=[field, "updated_at"])
            self.stdout.write(self.style.SUCCESS(f"+ {slug}.{field}: dodane linki"))


def add_links(body, edit):
    """Returns `body` with the edit applied, or None when its anchor heading
    is missing. Keeps the CRLF line endings an Admin textarea saves."""
    crlf = "\r\n" in body
    lines = body.replace("\r\n", "\n").split("\n")

    def heading_index(prefixes):
        return next((i for i, line in enumerate(lines) if line.strip().startswith(prefixes)), None)

    def insert_paragraph(at, block):
        # A blank line on both sides, so Markdown keeps it a separate block.
        before = lines[:at]
        while before and not before[-1].strip():
            before.pop()
        after = lines[at:]
        while after and not after[0].strip():
            after.pop(0)
        return before + ([""] if before else []) + block.split("\n") + ([""] + after if after else [""])

    if "headings" in edit:
        start = heading_index(edit["headings"])
        if start is None:
            if "else_before_faq" not in edit:
                return None
            lines = _before_faq(lines, heading_index, insert_paragraph, edit["else_before_faq"])
        else:
            end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("#")), len(lines))
            items = [i for i in range(start + 1, end) if lines[i].lstrip().startswith(("- ", "* "))]
            if items:
                lines = lines[: items[-1] + 1] + edit["block"].split("\n") + lines[items[-1] + 1:]
            else:
                lines = insert_paragraph(end, edit["block"])
    else:
        lines = _before_faq(lines, heading_index, insert_paragraph, edit["before_faq"])

    text = "\n".join(lines)
    return text.replace("\n", "\r\n") if crlf else text


def _before_faq(lines, heading_index, insert_paragraph, block):
    faq = heading_index(FAQ_HEADINGS)
    return insert_paragraph(len(lines) if faq is None else faq, block)
