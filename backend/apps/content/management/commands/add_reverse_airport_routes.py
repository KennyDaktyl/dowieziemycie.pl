from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.content import indexnow, revalidation
from apps.content.models import FixedRoute, FixedRoutePhoto, FixedRouteVehiclePrice, RouteOrigin
from apps.content.seed import airport_groups_2026_12 as seed
from apps.fleet.models import Vehicle

SITE = "transfer247"


class Command(BaseCommand):
    help = (
        "transfer247.pl: creates or updates (by slug) the route groups by starting city (z-krakowa, z-katowic...) "
        "and the 14 missing airport routes (every city both ways, to Balice and to Pyrzowice) with their texts, "
        "price for the VW Multivan and photos; assigns group, direction and return route to the existing airport "
        "routes, orders each return right after its outbound route and links the existing texts to the new "
        "routes. Safe to run again: only what differs from the seed is saved, each text correction is applied "
        "once. A text changed in Admin since is not guessed: it is reported, and nothing at all is saved."
    )

    def add_arguments(self, parser):
        parser.add_argument("--vehicle", type=int, help="Vehicle id for the price (default: the active Multivan).")
        parser.add_argument("--dry-run", action="store_true", help="Show what would change, save nothing.")

    def handle(self, *args, vehicle=None, dry_run=False, **options):
        vehicle = self._vehicle(vehicle)
        self.stdout.write(f"Pojazd: #{vehicle.pk} {vehicle.name} {vehicle.model}")
        self.problems = []
        self.metadata_changed = False
        with transaction.atomic():
            origins = self._origins()
            self._new_routes(vehicle, origins)
            self._existing(origins)
            self._order()
            self._edits()
            if self.problems:
                raise CommandError("Nic nie zapisano:\n" + "\n".join(self.problems))
            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING("--dry-run: nic nie zapisano."))
                return
        # Group, direction, return route and order are written with
        # QuerySet.update() (no save signal, updated_at left alone), so the
        # frontend's cache is told here.
        if self.metadata_changed:
            transaction.on_commit(lambda: revalidation._committed([SITE], ("fixed-routes", "route-origins")))
        revalidation.flush_now()
        indexnow.flush_now()

    # --- helpers ---------------------------------------------------------------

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

    def _route(self, slug):
        route = FixedRoute.objects.filter(site=SITE, slug=slug).first()
        if route is None:
            raise CommandError(f"Brak trasy {slug} — komenda zakłada istniejące trasy z lotniska Balice i Pyrzowic.")
        return route

    def _point(self, key):
        slug, end = seed.AIRPORT_SOURCE.get(key) or seed.CITY_SOURCE[key]
        point = getattr(self._route(slug), f"default_{end}")
        if point is None:
            raise CommandError(f"{slug} nie ma ustawionego punktu „{end}” — ustaw go w Admin.")
        return point

    @staticmethod
    def _assign(obj, values):
        """Sets the fields that differ; returns their names."""
        changed = []
        for field, value in values.items():
            if getattr(obj, field) != value:
                setattr(obj, field, value)
                changed.append(field)
        return changed

    # --- steps -----------------------------------------------------------------

    def _origins(self):
        origins = {}
        for order, slug in enumerate(seed.ORIGIN_ORDER, start=1):
            origin = RouteOrigin.objects.filter(slug=slug).first()
            created = origin is None
            if created:
                origin = RouteOrigin(slug=slug)
            changed = self._assign(origin, {"site": SITE, "order": order, **seed.origin_fields(slug)})
            if created or changed:
                origin.full_clean()
                origin.save()
                self.stdout.write(self.style.SUCCESS(
                    f"{'+' if created else '~'} kategoria {slug}" + ("" if created else f": {', '.join(changed)}")))
            else:
                self.stdout.write(f"= kategoria {slug}")
            origins[slug] = origin
        return origins

    def _new_routes(self, vehicle, origins):
        for data in seed.NEW_ROUTES:
            slug = data["slug"]
            source = self._route(data.get("copy_from") or data["photos_from"])
            pickup, dropoff = self._point(data["pickup"]), self._point(data["dropoff"])
            values = {
                **seed.route_texts(slug),
                "site": SITE,
                "category": FixedRoute.Category.LOTNISKO,
                "duration": data.get("duration") or source.duration,
                "duration_minutes": data.get("duration_minutes") or source.duration_minutes,
                "default_pickup_label": pickup["label"],
                "default_pickup_lat": Decimal(str(pickup["lat"])),
                "default_pickup_lng": Decimal(str(pickup["lng"])),
                "default_dropoff_label": dropoff["label"],
                "default_dropoff_lat": Decimal(str(dropoff["lat"])),
                "default_dropoff_lng": Decimal(str(dropoff["lng"])),
                "origin": origins[data["origin"]],
                "direction": data["direction"],
                "is_published": True,
            }
            route = FixedRoute.objects.filter(slug=slug).first()
            created = route is None
            if created:
                route = FixedRoute(slug=slug, order=0)
            elif route.site != SITE:
                raise CommandError(f"Slug {slug} jest zajęty przez trasę innej strony ({route.site}).")
            changed = self._assign(route, values)
            if created or changed:
                route.full_clean()
                route.save()
            price, price_created = FixedRouteVehiclePrice.objects.get_or_create(
                route=route, vehicle=vehicle,
                defaults={"price": Decimal(data["price"]), "price_eur": Decimal(data["price_eur"])},
            )
            if not price_created and (price.price, price.price_eur) != (Decimal(data["price"]), Decimal(data["price_eur"])):
                # A price changed in Admin is the owner's decision: kept.
                self.stdout.write(self.style.WARNING(
                    f"  ! {slug}: cena w bazie {price.price} zł / {price.price_eur} € różni się od seeda "
                    f"({data['price']} / {data['price_eur']}) — zostawiam tę z bazy."))
            if not route.photos.exists():
                for photo in source.photos.all():
                    # Same files, new rows: deleting a photo row never deletes
                    # its file, so the routes can share them.
                    FixedRoutePhoto.objects.create(
                        route=route, image=photo.image.name, thumbnail=photo.thumbnail.name,
                        caption=photo.caption, order=photo.order,
                    )
            mark = "+" if created else ("~" if changed else "=")
            style = self.style.SUCCESS if mark != "=" else (lambda text: text)
            self.stdout.write(style(
                f"{mark} {slug}: {price.price} zł / {price.price_eur} €, {route.duration}, "
                f"blokada {route.duration_minutes} min, zdjęć {route.photos.count()}"
                + (f" ({', '.join(f for f in changed if not f.startswith(('body_', 'seo_')))[:120]})"
                   if changed and not created else "")))
        # Return links once every route exists.
        for data in seed.NEW_ROUTES:
            self._link(data["slug"], data["reverse"])

    def _link(self, slug, reverse_slug):
        reverse_id = self._route(reverse_slug).pk if reverse_slug else None
        updated = FixedRoute.objects.filter(site=SITE, slug=slug).exclude(reverse_route_id=reverse_id).update(
            reverse_route_id=reverse_id)
        if updated:
            self.metadata_changed = True
            self.stdout.write(self.style.SUCCESS(f"  ↔ {slug} → {reverse_slug or '—'}"))

    def _existing(self, origins):
        for slug, (origin_slug, direction, reverse_slug) in seed.EXISTING.items():
            route = self._route(slug)
            origin = origins[origin_slug]
            if (route.origin_id, route.direction) != (origin.pk, direction):
                FixedRoute.objects.filter(pk=route.pk).update(origin=origin, direction=direction)
                self.metadata_changed = True
                self.stdout.write(self.style.SUCCESS(f"~ {slug}: {origin_slug}, {direction}"))
            self._link(slug, reverse_slug)

    def _order(self):
        moved = []
        for order, slug in enumerate(seed.ORDER):
            if FixedRoute.objects.filter(site=SITE, slug=slug).exclude(order=order).update(order=order):
                moved.append(slug)
        if moved:
            self.metadata_changed = True
            self.stdout.write(self.style.SUCCESS(f"~ kolejność: {', '.join(moved)}"))

    def _edits(self):
        routes, changed = {}, {}
        for slug, field, old, new in seed.EDITS:
            if slug not in routes:
                routes[slug] = self._route(slug)
            route = routes[slug]
            value = getattr(route, field)
            # An Admin textarea saves Windows line endings; keep whichever the text has.
            crlf = "\r\n" in value
            text = value.replace("\r\n", "\n")
            # `new` may be a part of `old` (a removed section): applied when
            # `old` is still there, skipped once it is gone.
            if new in text and (old in new or old not in text):
                continue
            if text.count(old) != 1:
                self.problems.append(f"{slug}.{field}: {text.count(old)}× „{old[:80]}”")
                continue
            text = text.replace(old, new)
            setattr(route, field, text.replace("\n", "\r\n") if crlf else text)
            changed.setdefault(slug, []).append(field)
        if self.problems:
            return
        # Saved only when something changed, so updated_at (the sitemap's lastmod) stays true.
        for slug, fields in changed.items():
            routes[slug].full_clean()
            routes[slug].save()
            self.stdout.write(self.style.SUCCESS(f"~ tekst {slug}: {', '.join(dict.fromkeys(fields))}"))
