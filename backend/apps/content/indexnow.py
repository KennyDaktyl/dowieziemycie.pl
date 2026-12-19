"""IndexNow: tell Bing (and through it ChatGPT search, Yandex, Seznam...)
which public pages changed, so they are recrawled within minutes instead of
whenever the crawler comes back.

An Admin save of a page-backed object (route, tour, blog post, event,
service page) or of a row embedded in one (its price or photo) submits that
page's URL in every language the frontend publishes it in. Deleted and
unpublished pages are submitted too: IndexNow is also how a search engine
learns a URL is gone. Changes of one Admin save are collected and sent once,
after commit, from a background thread, like revalidation.py.

The key is public by design: each frontend serves it as /<key>.txt (its
public/ folder), and INDEXNOW_KEY in the backend's environment turns
submitting on; empty (dev, tests) is a silent no-op.
"""

import json
import logging
import threading
import urllib.request

from django.conf import settings
from django.db import transaction
from django.db.models.signals import post_delete, post_save

from config.sites import SITE_DOWIEZIEMYCIE, SITE_TRANSFER247, SITE_URLS

logger = logging.getLogger(__name__)

ENDPOINT = "https://api.indexnow.org/indexnow"


def _filled(obj, *fields):
    return all((getattr(obj, field, "") or "").strip() for field in fields)


def _locales(obj, site, fields):
    """Languages a page exists in, as the frontend's sitemap lists them:
    dowieziemycie publishes PL and EN of every page; transfer247 publishes
    PL always and EN/DE only once that language's copy is written
    (translatedLocales in its lib/seo.ts)."""
    if site == SITE_DOWIEZIEMYCIE:
        return ["pl", "en"]
    return ["pl"] + [lang for lang in ("en", "de") if _filled(obj, *(f"{field}_{lang}" for field in fields))]


def _fixed_route(obj):
    section = "transfery-lotniskowe" if obj.category == "LOTNISKO" else "transfery"
    return obj, obj.site, f"/{section}/{obj.slug}", ("h1", "body")


def _route_origin(obj):
    # The frontend publishes a group page only once it has two routes
    # (hasGroupPage in its lib/route-groups.ts).
    if obj.pk is None or obj.routes.filter(is_published=True).count() < 2:
        return None
    return obj, obj.site, f"/transfery-lotniskowe/{obj.slug}", ("h1", "body")


def _tour(obj):
    return obj, obj.site, f"/wycieczki/{obj.slug}", ("title", "body")


def _blog(obj):
    return obj, obj.site, f"/blog/{obj.slug}", ("title", "body")


def _local_route(obj):
    # LocalRoute has no site field: /trasa/<slug> exists only on dowieziemycie.
    return obj, SITE_DOWIEZIEMYCIE, f"/trasa/{obj.slug}", ("title", "body")


def _event(obj):
    return obj, obj.site, f"/imprezy/{obj.slug}", ("title", "body")


def _service_page(obj):
    if obj.noindex:
        return None
    path = f"/{obj.parent.slug}/{obj.slug}" if obj.parent_id else f"/{obj.slug}"
    return obj, obj.site, path, ("title", "body")


def _via(attr, page):
    return lambda obj: page(getattr(obj, attr))


def _registry():
    """(app_label, model_name) -> function(obj) -> (page object, site, path,
    translated fields) or None — a price/photo row resolves to its page. Built lazily so model imports don't run at import time."""
    return {
        ("content", "FixedRoute"): _fixed_route,
        ("content", "FixedRouteVehiclePrice"): _via("route", _fixed_route),
        ("content", "FixedRoutePhoto"): _via("route", _fixed_route),
        ("content", "RouteOrigin"): _route_origin,
        ("content", "Tour"): _tour,
        ("content", "TourVehiclePrice"): _via("tour", _tour),
        ("content", "TourPhoto"): _via("tour", _tour),
        ("content", "BlogPost"): _blog,
        ("content", "BlogPostPhoto"): _via("post", _blog),
        ("content", "BlogPostLink"): _via("post", _blog),
        ("content", "LocalRoute"): _local_route,
        ("content", "EventOffer"): _event,
        ("content", "EventOfferPhoto"): _via("offer", _event),
        ("content", "ServicePage"): _service_page,
        ("content", "ServicePricingOption"): _via("page", _service_page),
        ("content", "ServicePagePhoto"): _via("page", _service_page),
    }


def page_urls(instance):
    """(site, [absolute URLs]) of the public page an object belongs to, or
    None when it has none (noindex page, parent already gone)."""
    page = _registry()[(instance._meta.app_label, type(instance).__name__)]
    try:
        found = page(instance)
    except Exception:  # parent deleted in the same cascade, etc.
        return None
    if not found:
        return None
    page_obj, site, path, fields = found
    base = SITE_URLS.get(site)
    if not base:
        return None
    return site, [f"{base}/{lang}{path}" for lang in _locales(page_obj, site, fields)]


# --- collecting committed changes ---------------------------------------------

FLUSH_DELAY_SECONDS = 0.5

_lock = threading.Lock()
_batch = {}
_timer = None


def _committed(site, urls):
    global _timer
    with _lock:
        _batch.setdefault(site, set()).update(urls)
        if _timer is None:
            _timer = threading.Timer(FLUSH_DELAY_SECONDS, _flush)
            _timer.daemon = True
            _timer.start()


def _flush():
    global _timer
    with _lock:
        batch = {site: sorted(urls) for site, urls in _batch.items()}
        _batch.clear()
        _timer = None
    for site in sorted(batch):
        submit(site, batch[site])


def flush_now():
    """Submit whatever is queued right away — for management commands, which
    exit before the flush timer would fire."""
    with _lock:
        if _timer is not None:
            _timer.cancel()
    _flush()


def _on_change(sender, instance, **kwargs):
    if kwargs.get("raw") or not settings.INDEXNOW_KEY:
        return
    found = page_urls(instance)
    if found:
        site, urls = found
        transaction.on_commit(lambda: _committed(site, urls))


def connect_signals():
    from django.apps import apps

    for app_label, model_name in _registry():
        model = apps.get_model(app_label, model_name)
        uid = f"indexnow-{app_label}-{model_name}"
        post_save.connect(_on_change, sender=model, dispatch_uid=f"{uid}-save")
        post_delete.connect(_on_change, sender=model, dispatch_uid=f"{uid}-delete")


# --- sending ------------------------------------------------------------------


def submit(site, urls, timeout=10):
    """POST the URLs of one brand to IndexNow. Returns True when accepted
    (200/202); no key, no URLs or an unknown brand is a no-op returning
    False. Never raises: a search engine being down must not break a save."""
    key = settings.INDEXNOW_KEY
    base = SITE_URLS.get(site)
    if not key or not base or not urls:
        return False
    host = base.split("://", 1)[1]
    payload = {
        "host": host,
        "key": key,
        "keyLocation": f"{base}/{key}.txt",
        "urlList": list(urls)[:10_000],  # the protocol's per-request maximum
    }
    request = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            ok = response.status in (200, 202)
    except Exception as exc:
        logger.warning("IndexNow submit of %s (%d URLs) failed: %s", site, len(payload["urlList"]), exc)
        return False
    if ok:
        logger.info("IndexNow %s: %s", site, ", ".join(payload["urlList"][:20]))
    return ok
