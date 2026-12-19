from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.content import indexnow
from apps.content.models import FixedRoute
from apps.content.revalidation import flush_now

SITE = "transfer247"

# The business is licensed for private passenger transport by car, not as a
# taxi: titles and headings must not present it as one. Body copy that
# compares the transfer with a taxi ("Taxi vs. private transfer", "How much is
# a taxi…?") stays, since it names the alternative, not the service.
EDITS = [
    ("balice-krakow", "h1_en",
     "Krakow Airport Taxi & Private Transfer",
     "Krakow Airport Private Transfer to the City Centre"),
    ("balice-krakow", "h1_de",
     "Flughafentransfer Krakau Taxi-Balice ins Stadtzentrum",
     "Flughafentransfer Krakau-Balice ins Stadtzentrum"),
    ("balice-krakow", "seo_title_en",
     "Krakow Airport Taxi & Transfer to City Centre from {price}",
     "Krakow Airport Transfer to City Centre from {price} | 24/7"),
    ("balice-krakow", "seo_title_de",
     "Flughafen Krakau Taxi & Privattransfer ins Zentrum ab {price}",
     "Flughafen Krakau Privattransfer ins Zentrum ab {price}"),
    ("balice-krakow", "seo_description_en",
     "Fixed-price Krakow Airport (KRK) taxi and private transfer to the city centre from {price}. "
     "VW Multivan for up to 6 with luggage, meet & greet, 24/7.",
     "Looking for a Krakow Airport taxi? Book a private transfer to the city centre at a fixed price "
     "from {price}. VW Multivan for up to 6, meet & greet, 24/7."),
    ("balice-krakow", "body_en",
     "Book a private **Krakow Airport taxi** at a fixed price: your driver",
     "Looking for a **Krakow Airport taxi**? Book a private transfer at a fixed price instead: your driver"),
    ("balice-warszawa", "h1_en",
     "Krakow Airport to Warsaw: Taxi & Private Transfer",
     "Krakow Airport to Warsaw: Private Transfer"),
    ("balice-warszawa", "h1_de",
     "Transfer vom Flughafen Krakau nach Warschau: Taxi & Privattransfer",
     "Privattransfer vom Flughafen Krakau nach Warschau"),
    ("balice-warszawa", "seo_title_en",
     "Krakow Airport to Warsaw Taxi from {price} | Private Van",
     "Krakow Airport to Warsaw Transfer from {price} | Private Van"),
    ("balice-wroclaw", "h1_en",
     "Krakow Airport to Wroclaw: Taxi & Private Transfer",
     "Krakow Airport to Wroclaw: Private Transfer"),
    ("balice-wroclaw", "h1_de",
     "Transfer vom Flughafen Krakau nach Breslau (Wrocław): Taxi & Privattransfer",
     "Privattransfer vom Flughafen Krakau nach Breslau (Wrocław)"),
    ("balice-wroclaw", "seo_title_en",
     "Krakow Airport to Wroclaw Taxi from {price} | Private Van",
     "Krakow Airport to Wroclaw Transfer from {price} | Private Van"),
    ("balice-rzeszow", "h1_en",
     "Krakow Airport to Rzeszow: Taxi & Private Transfer",
     "Krakow Airport to Rzeszow: Private Transfer"),
    ("balice-rzeszow", "h1_de",
     "Transfer vom Flughafen Krakau nach Rzeszów: Taxi & Privattransfer",
     "Privattransfer vom Flughafen Krakau nach Rzeszów"),
    ("balice-rzeszow", "seo_title_en",
     "Krakow Airport to Rzeszow Taxi from {price} | Private Van",
     "Krakow Airport to Rzeszow Transfer from {price} | Private Van"),
]


class Command(BaseCommand):
    help = (
        "transfer247.pl: takes 'Taxi' out of the headings and SEO titles of the Balice airport routes. "
        "Safe to run again: each change is applied once. A text changed in Admin since is not guessed: "
        "it is reported, and nothing at all is saved."
    )

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Show what would change, save nothing.")

    def handle(self, *args, dry_run=False, **options):
        problems, routes, changed = [], {}, {}
        with transaction.atomic():
            for slug, field, old, new in EDITS:
                if slug not in routes:
                    routes[slug] = FixedRoute.objects.filter(site=SITE, slug=slug).first()
                route = routes[slug]
                if route is None:
                    problems.append(f"brak trasy {slug}")
                    continue
                value = getattr(route, field)
                # An Admin textarea saves Windows line endings; keep whichever the text has.
                crlf = "\r\n" in value
                text = value.replace("\r\n", "\n")
                if new in text and old not in text:
                    continue
                if text.count(old) != 1:
                    problems.append(f"{slug}.{field}: {text.count(old)}× „{old[:70]}”")
                    continue
                text = text.replace(old, new)
                setattr(route, field, text.replace("\n", "\r\n") if crlf else text)
                changed.setdefault(slug, []).append(field)
            if problems:
                raise CommandError("Nic nie zapisano:\n" + "\n".join(problems))
            # Saved only when something changed, so updated_at (the sitemap's lastmod) stays true.
            for slug, fields in changed.items():
                routes[slug].full_clean()
                routes[slug].save()
                self.stdout.write(self.style.SUCCESS(f"~ {slug}: {', '.join(fields)}"))
            if not changed:
                self.stdout.write("= nic do zmiany")
            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING("--dry-run: nic nie zapisano."))
        if changed and not dry_run:
            flush_now()
            indexnow.flush_now()
