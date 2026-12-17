from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Max

from apps.content import indexnow
from apps.content.models import (
    BlogPost, BlogPostLink, FixedRoute, Tour, TourPhoto, TourVehiclePrice,
)
from apps.content.revalidation import flush_now
from apps.content.seed import zakopane_2026_12 as seed
from apps.fleet.models import Vehicle

SITE = "transfer247"
MODELS = {"route": FixedRoute, "tour": Tour, "post": BlogPost}


class Command(BaseCommand):
    help = (
        "transfer247.pl: adds the Kraków – Zakopane day trip and the train/bus/transfer guide, fills the missing "
        "EN/DE versions of three guides and corrects existing texts. Safe to run again: existing pages are never "
        "overwritten, translations go only into blank fields, each correction is applied once. A text that has "
        "been changed in Admin since is not guessed: it is reported, and nothing at all is saved."
    )

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Show what would change, save nothing.")

    def handle(self, *args, dry_run=False, **options):
        self.problems = []
        with transaction.atomic():
            self._tour()
            self._guide()
            self._translations()
            self._edits()
            if self.problems:
                raise CommandError("Nic nie zapisano:\n" + "\n".join(self.problems))
            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING("--dry-run: nic nie zapisano."))
        if not dry_run:
            flush_now()
            indexnow.flush_now()

    def _done(self, text):
        self.stdout.write(self.style.SUCCESS(text))

    def _tour(self):
        if Tour.objects.filter(slug=seed.TOUR_SLUG).exists():
            self.stdout.write(f"= wycieczka {seed.TOUR_SLUG} już jest")
            return
        vans = list(Vehicle.objects.filter(is_active=True, model__icontains="multivan"))
        if len(vans) != 1:
            raise CommandError(f"Oczekiwano jednego aktywnego Multivana, jest: {len(vans)}")
        last = Tour.objects.filter(site=SITE).aggregate(m=Max("order"))["m"] or 0
        tour = Tour(slug=seed.TOUR_SLUG, site=SITE, order=last + 1, cover_image=seed.PHOTO, **seed.TOUR)
        tour.full_clean()
        tour.save()
        TourVehiclePrice.objects.create(
            tour=tour, vehicle=vans[0], **{k: Decimal(v) for k, v in seed.TOUR_PRICE.items()},
        )
        # The same file as the Balice – Zakopane gallery: deleting a photo row never deletes its file.
        TourPhoto.objects.create(
            tour=tour, image=seed.PHOTO, thumbnail=seed.PHOTO_THUMB, caption=seed.PHOTO_CAPTION,
        )
        self._done(f"+ wycieczka {tour.slug}")

    def _guide(self):
        if BlogPost.objects.filter(slug=seed.GUIDE_SLUG).exists():
            self.stdout.write(f"= wpis {seed.GUIDE_SLUG} już jest")
            return
        fields = {**seed.GUIDE, "published_at": date.fromisoformat(seed.GUIDE["published_at"])}
        post = BlogPost(slug=seed.GUIDE_SLUG, site=SITE, cover_image=seed.PHOTO, **fields)
        post.full_clean()
        post.save()
        BlogPostLink.objects.create(post=post, **seed.GUIDE_LINK)
        self._done(f"+ wpis {post.slug}")

    def _translations(self):
        for slug, fields in seed.TRANSLATIONS.items():
            post = BlogPost.objects.filter(site=SITE, slug=slug).first()
            if post is None:
                self.problems.append(f"brak wpisu {slug}")
                continue
            blank = [field for field in fields if not getattr(post, field).strip()]
            if not blank:
                self.stdout.write(f"= {slug}: tłumaczenia już są")
                continue
            for field in blank:
                setattr(post, field, fields[field])
            post.full_clean()
            post.save()
            self._done(f"+ {slug}: {', '.join(blank)}")

    def _edits(self):
        objects, changed = {}, {}
        for kind, slug, field, old, new in seed.EDITS:
            key = (kind, slug)
            if key not in objects:
                objects[key] = MODELS[kind].objects.filter(site=SITE, slug=slug).first()
            obj = objects[key]
            if obj is None:
                self.problems.append(f"brak: {kind} {slug}")
                continue
            value = getattr(obj, field)
            # An Admin textarea saves Windows line endings; keep whichever the text has.
            crlf = "\r\n" in value
            text = value.replace("\r\n", "\n")
            # Either text may contain the other: a sentence added after `old`,
            # or (the h1 that lost its price) `new` being a part of `old`.
            if new in text and (old in new or old not in text):
                continue
            if text.count(old) != 1:
                self.problems.append(f"{slug}.{field}: {text.count(old)}× „{old[:70]}”")
                continue
            text = text.replace(old, new)
            setattr(obj, field, text.replace("\n", "\r\n") if crlf else text)
            changed.setdefault(key, []).append(field)
        # Saved only when something changed, so updated_at (the sitemap's lastmod) stays true.
        for key, fields in changed.items():
            objects[key].full_clean()
            objects[key].save()
            self._done(f"~ {key[1]}: {', '.join(dict.fromkeys(fields))}")
