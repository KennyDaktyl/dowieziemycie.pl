from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.content import indexnow
from apps.content.models import ContentPage
from apps.content.revalidation import flush_now

SITE = "transfer247"

# Passenger transport by car is taxed at the reduced 8% VAT rate in Poland,
# not 23%. Only transfer247.pl's own pages: dowieziemycie.pl also carries
# goods transport and other services, so its texts are the owner's call.
EDITS = [
    ("regulamin-transfer247", "body_pl",
     "(zawierają podatek VAT w stawce 23%)",
     "(zawierają podatek VAT w stawce 8%)"),
    ("regulamin-transfer247", "body_en",
     "(they include 23% VAT)",
     "(they include 8% VAT)"),
]


class Command(BaseCommand):
    help = (
        "transfer247.pl: VAT 8% instead of 23% in the terms of service. Safe to run again: each change is "
        "applied once. A text changed in Admin since is not guessed: it is reported, and nothing is saved."
    )

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Show what would change, save nothing.")

    def handle(self, *args, dry_run=False, **options):
        problems, pages, changed = [], {}, {}
        with transaction.atomic():
            for slug, field, old, new in EDITS:
                if slug not in pages:
                    pages[slug] = ContentPage.objects.filter(site=SITE, slug=slug).first()
                page = pages[slug]
                if page is None:
                    problems.append(f"brak strony {slug}")
                    continue
                value = getattr(page, field)
                crlf = "\r\n" in value
                text = value.replace("\r\n", "\n")
                if new in text and old not in text:
                    continue
                if text.count(old) != 1:
                    problems.append(f"{slug}.{field}: {text.count(old)}× „{old}”")
                    continue
                text = text.replace(old, new)
                setattr(page, field, text.replace("\n", "\r\n") if crlf else text)
                changed.setdefault(slug, []).append(field)
            if problems:
                raise CommandError("Nic nie zapisano:\n" + "\n".join(problems))
            for slug, fields in changed.items():
                pages[slug].full_clean()
                pages[slug].save()
                self.stdout.write(self.style.SUCCESS(f"~ {slug}: {', '.join(fields)}"))
            if not changed:
                self.stdout.write("= nic do zmiany")
            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING("--dry-run: nic nie zapisano."))
        if changed and not dry_run:
            flush_now()
            indexnow.flush_now()
