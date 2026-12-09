import re
import urllib.request

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.content.indexnow import submit
from config.sites import SITE_URLS, VALID_SITE_CODES

LOC_RE = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>")


class Command(BaseCommand):
    help = (
        "Submits URLs to IndexNow (Bing & co.): every URL of the brand's live "
        "sitemap.xml by default, or the URLs given. Admin edits submit their own "
        "page automatically; use this once after setting up IndexNow, and after "
        "a deploy that changed many pages (content migrations fire no signals)."
    )

    def add_arguments(self, parser):
        parser.add_argument("urls", nargs="*", help="URLs to submit (default: the whole sitemap).")
        parser.add_argument("--site", choices=sorted(VALID_SITE_CODES), help="Only this brand (default: both).")

    def handle(self, *args, urls, site, **options):
        if not settings.INDEXNOW_KEY:
            raise CommandError("INDEXNOW_KEY is not set.")
        failed = []
        for code in [site] if site else sorted(VALID_SITE_CODES):
            base = SITE_URLS[code]
            batch = [url for url in urls if url.startswith(f"{base}/")] if urls else self._sitemap(base)
            if not batch:
                continue
            if submit(code, batch, timeout=30):
                self.stdout.write(self.style.SUCCESS(f"{code}: {len(batch)} URLs submitted"))
            else:
                failed.append(code)
        if failed:
            raise CommandError(f"IndexNow submit failed for: {', '.join(failed)}")

    def _sitemap(self, base):
        try:
            with urllib.request.urlopen(f"{base}/sitemap.xml", timeout=30) as response:
                xml = response.read().decode("utf-8")
        except Exception as exc:
            raise CommandError(f"Cannot read {base}/sitemap.xml: {exc}") from exc
        return LOC_RE.findall(xml)
