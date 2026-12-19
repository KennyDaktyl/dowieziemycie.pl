"""transfer247.pl, December 2026: route groups by starting city ("Z Krakowa",
"Z Katowic"...), the 14 missing airport routes (every city both ways, to
Kraków-Balice and to Katowice-Pyrzowice) and the links between each route and
its return. Used by manage.py add_reverse_airport_routes.

Texts are in texts.py and the .md files; this module holds what the command
does with them."""

from pathlib import Path

from apps.content.seed.zakopane_2026_12 import airports as _b3

from .texts import ORIGIN_TEXTS, ROUTE_TEXTS

HERE = Path(__file__).parent
LANGS = ("pl", "en", "de")

FROM, TO = "FROM_AIRPORT", "TO_AIRPORT"

# Airport points are taken from routes that already start there, so every
# route uses the same pin: Balice from balice-krakow, Pyrzowice from
# katowice-krakow (their default pickup).
KRK, KTW = "KRK", "KTW"
AIRPORT_SOURCE = {KRK: ("balice-krakow", "pickup"), KTW: ("katowice-krakow", "pickup")}
# City points: the drop-off of the existing route to that city; Kraków is
# the pickup of transfer-na-lotnisko-balice (Rondo Mogilskie).
CITY_SOURCE = {
    "zakopane": ("balice-zakopane", "dropoff"),
    "katowice": ("balice-katowice", "dropoff"),
    "warszawa": ("balice-warszawa", "dropoff"),
    "wroclaw": ("balice-wroclaw", "dropoff"),
    "rzeszow": ("balice-rzeszow", "dropoff"),
    "krakow": ("transfer-na-lotnisko-balice", "pickup"),
}


def body(kind, slug, lang):
    return (HERE / kind / f"{slug}.{lang}.md").read_text(encoding="utf-8").strip()


# --- groups -------------------------------------------------------------------

ORIGIN_ORDER = ["z-krakowa", "z-katowic", "z-zakopanego", "z-rzeszowa", "z-warszawy", "z-wroclawia"]


def origin_fields(slug):
    fields = dict(ORIGIN_TEXTS[slug])
    for lang in LANGS:
        fields[f"body_{lang}"] = body("origins", slug, lang)
    return fields


# --- new routes ---------------------------------------------------------------
# price / price_eur: the December 2026 price list, the same as in
# update_prices_2026_12 (the texts carry {price}, so a price changed in
# Admin needs no text edit). A return route copies the duration, the driver block and the photos
# of its outbound route; the new Pyrzowice pairs get the photos of the Balice
# route to the same city and a driver block of 3x the drive (owner's rule of
# 2026-12-17).

NEW_ROUTES = [
    {"slug": "zakopane-balice", "price": "699", "price_eur": "163", "copy_from": "balice-zakopane",
     "pickup": "zakopane", "dropoff": KRK, "origin": "z-zakopanego", "direction": TO, "reverse": "balice-zakopane"},
    {"slug": "katowice-balice", "price": "529", "price_eur": "123", "copy_from": "balice-katowice",
     "pickup": "katowice", "dropoff": KRK, "origin": "z-katowic", "direction": TO, "reverse": "balice-katowice"},
    {"slug": "warszawa-balice", "price": "1499", "price_eur": "349", "copy_from": "balice-warszawa",
     "pickup": "warszawa", "dropoff": KRK, "origin": "z-warszawy", "direction": TO, "reverse": "balice-warszawa"},
    {"slug": "wroclaw-balice", "price": "1249", "price_eur": "290", "copy_from": "balice-wroclaw",
     "pickup": "wroclaw", "dropoff": KRK, "origin": "z-wroclawia", "direction": TO, "reverse": "balice-wroclaw"},
    {"slug": "rzeszow-balice", "price": "999", "price_eur": "232", "copy_from": "balice-rzeszow",
     "pickup": "rzeszow", "dropoff": KRK, "origin": "z-rzeszowa", "direction": TO, "reverse": "balice-rzeszow"},
    {"slug": "krakow-pyrzowice", "price": "629", "price_eur": "146", "copy_from": "katowice-krakow",
     "pickup": "krakow", "dropoff": KTW, "origin": "z-krakowa", "direction": TO, "reverse": "katowice-krakow"},
    {"slug": "pyrzowice-zakopane", "price": "1149", "price_eur": "267", "photos_from": "balice-zakopane",
     "duration": "ok. 2 h 45 min – 3 h", "duration_minutes": 540,
     "pickup": KTW, "dropoff": "zakopane", "origin": "z-katowic", "direction": FROM, "reverse": "zakopane-pyrzowice"},
    {"slug": "zakopane-pyrzowice", "price": "1149", "price_eur": "267", "photos_from": "balice-zakopane",
     "duration": "ok. 2 h 45 min – 3 h", "duration_minutes": 540,
     "pickup": "zakopane", "dropoff": KTW, "origin": "z-zakopanego", "direction": TO, "reverse": "pyrzowice-zakopane"},
    {"slug": "pyrzowice-warszawa", "price": "1599", "price_eur": "372", "photos_from": "balice-warszawa",
     "duration": "~3 h", "duration_minutes": 540,
     "pickup": KTW, "dropoff": "warszawa", "origin": "z-katowic", "direction": FROM, "reverse": "warszawa-pyrzowice"},
    {"slug": "warszawa-pyrzowice", "price": "1599", "price_eur": "372", "photos_from": "balice-warszawa",
     "duration": "~3 h", "duration_minutes": 540,
     "pickup": "warszawa", "dropoff": KTW, "origin": "z-warszawy", "direction": TO, "reverse": "pyrzowice-warszawa"},
    {"slug": "pyrzowice-wroclaw", "price": "1249", "price_eur": "290", "photos_from": "balice-wroclaw",
     "duration": "~2 h 15 min", "duration_minutes": 405,
     "pickup": KTW, "dropoff": "wroclaw", "origin": "z-katowic", "direction": FROM, "reverse": "wroclaw-pyrzowice"},
    {"slug": "wroclaw-pyrzowice", "price": "1249", "price_eur": "290", "photos_from": "balice-wroclaw",
     "duration": "~2 h 15 min", "duration_minutes": 405,
     "pickup": "wroclaw", "dropoff": KTW, "origin": "z-wroclawia", "direction": TO, "reverse": "pyrzowice-wroclaw"},
    {"slug": "pyrzowice-rzeszow", "price": "1299", "price_eur": "302", "photos_from": "balice-rzeszow",
     "duration": "ok. 2 h 45 min – 3 h", "duration_minutes": 540,
     "pickup": KTW, "dropoff": "rzeszow", "origin": "z-katowic", "direction": FROM, "reverse": "rzeszow-pyrzowice"},
    {"slug": "rzeszow-pyrzowice", "price": "1299", "price_eur": "302", "photos_from": "balice-rzeszow",
     "duration": "ok. 2 h 45 min – 3 h", "duration_minutes": 540,
     "pickup": "rzeszow", "dropoff": KTW, "origin": "z-rzeszowa", "direction": TO, "reverse": "pyrzowice-rzeszow"},
]


def route_texts(slug):
    fields = dict(ROUTE_TEXTS[slug])
    for lang in LANGS:
        fields[f"body_{lang}"] = body("routes", slug, lang)
    return fields


# --- existing routes ------------------------------------------------------------
# slug -> (group, direction, return route or None). The return links are set
# on both ends; balice-krakow and transfer-na-lotnisko-balice stay two
# separate services, now each other's return.

EXISTING = {
    "balice-krakow": ("z-krakowa", FROM, "transfer-na-lotnisko-balice"),
    "transfer-na-lotnisko-balice": ("z-krakowa", TO, "balice-krakow"),
    "balice-zakopane": ("z-krakowa", FROM, "zakopane-balice"),
    "balice-katowice": ("z-krakowa", FROM, "katowice-balice"),
    "balice-warszawa": ("z-krakowa", FROM, "warszawa-balice"),
    "balice-wroclaw": ("z-krakowa", FROM, "wroclaw-balice"),
    "balice-rzeszow": ("z-krakowa", FROM, "rzeszow-balice"),
    "dworzec-balice": ("z-krakowa", TO, None),
    "katowice-krakow": ("z-katowic", FROM, "krakow-pyrzowice"),
}

# Airport routes (category LOTNISKO) in display order: each return right
# after its outbound route. Applied as a renumbering of `order` only.
ORDER = [
    "balice-krakow", "transfer-na-lotnisko-balice",
    "katowice-krakow", "krakow-pyrzowice",
    "balice-zakopane", "zakopane-balice",
    "balice-katowice", "katowice-balice",
    "balice-warszawa", "warszawa-balice",
    "balice-wroclaw", "wroclaw-balice",
    "balice-rzeszow", "rzeszow-balice",
    "pyrzowice-zakopane", "zakopane-pyrzowice",
    "pyrzowice-warszawa", "warszawa-pyrzowice",
    "pyrzowice-wroclaw", "wroclaw-pyrzowice",
    "pyrzowice-rzeszow", "rzeszow-pyrzowice",
]

# --- corrections of existing texts ------------------------------------------------
# (slug, field, old, new), applied once (same rule as apply_zakopane_content).

def _b3_new(slug, field, old_prefix=""):
    """The text the 2026-12-17 corrections (zakopane_2026_12.airports) wrote
    into a field — what is on the page now."""
    hits = [new for kind, s, f, old, new in _b3.EDITS if s == slug and f == field and old.startswith(old_prefix)]
    assert len(hits) == 1, (slug, field, old_prefix, len(hits))
    return hits[0]


TO_KTW = "/transfery-lotniskowe/krakow-pyrzowice"


def _faq_link(slug, field, question, old_answer, new_answer):
    return (slug, field, f"**{question}**\n{old_answer}", f"**{question}**\n{new_answer}")


EDITS = [
    # katowice-krakow goes back to "from the airport" only (owner, 2026-12-19):
    # the ride from Kraków to Pyrzowice now has its own page, krakow-pyrzowice.
    ("katowice-krakow", "h1_pl", _b3_new("katowice-krakow", "h1_pl"),
     "Transfer z lotniska Katowice-Pyrzowice do Krakowa"),
    ("katowice-krakow", "h1_en", _b3_new("katowice-krakow", "h1_en"),
     "Katowice Pyrzowice Airport to Krakow Transfer"),
    ("katowice-krakow", "h1_de", _b3_new("katowice-krakow", "h1_de"),
     "Flughafentransfer Katowice-Pyrzowice nach Krakau"),
    ("katowice-krakow", "seo_title_pl", _b3_new("katowice-krakow", "seo_title_pl"),
     "Transfer Pyrzowice – Kraków od {price} | Lotnisko Katowice"),
    ("katowice-krakow", "seo_title_en", _b3_new("katowice-krakow", "seo_title_en"),
     "Katowice Airport to Krakow Transfer from {price} | 24/7"),
    ("katowice-krakow", "seo_title_de", _b3_new("katowice-krakow", "seo_title_de"),
     "Transfer Flughafen Kattowitz – Krakau ab {price} | 24/7"),
    ("katowice-krakow", "seo_description_pl", _b3_new("katowice-krakow", "seo_description_pl"),
     "Transfer z lotniska Katowice-Pyrzowice do Krakowa. Ok. 1 h 30 min, stała cena od {price}, odbiór z terminala "
     "z tablicą, śledzenie lotu, 24/7, do 6 osób."),
    ("katowice-krakow", "seo_description_en", _b3_new("katowice-krakow", "seo_description_en"),
     "Private transfer from Katowice Pyrzowice Airport (KTW) to Krakow. About 1 h 30 min, fixed price from {price}, "
     "meet & greet at the terminal, flight tracking, 24/7."),
    ("katowice-krakow", "seo_description_de", _b3_new("katowice-krakow", "seo_description_de"),
     "Privater Transfer vom Flughafen Kattowitz-Pyrzowice nach Krakau. Ca. 1 Std. 30 Min., Festpreis ab {price}, "
     "Abholung am Terminal mit Namensschild, bis 6 Personen, 24/7."),
    # The "Kraków -> Pyrzowice" section added on 2026-12-17.
    ("katowice-krakow", "body_pl", _b3._PYRZOWICE_PL + "## Transfer Pyrzowice - Kraków: cena i czas przejazdu",
     "## Transfer Pyrzowice - Kraków: cena i czas przejazdu"),
    ("katowice-krakow", "body_en", _b3._PYRZOWICE_EN + "## Katowice Airport to Krakow: price and travel time",
     "## Katowice Airport to Krakow: price and travel time"),
    ("katowice-krakow", "body_de", _b3._PYRZOWICE_DE + "## Transfer Pyrzowice – Krakau: Preis und Fahrzeit",
     "## Transfer Pyrzowice – Krakau: Preis und Fahrzeit"),
    ("katowice-krakow", "body_pl",
     "Jeśli potrzebujesz trasy w drugą stronę, z Krakowa do Pyrzowic, wybierasz tę samą stronę i wpisujesz odwrotny "
     "kierunek w rezerwacji.",
     f"Lecisz z Pyrzowic? Zarezerwuj [transfer z Krakowa na lotnisko Pyrzowice]({TO_KTW})."),
    ("katowice-krakow", "body_de",
     "Für die Gegenrichtung, von Krakau nach Pyrzowice, nutzen Sie dieselbe Seite und geben bei der Buchung die "
     "umgekehrte Richtung an.",
     f"Sie fliegen ab Kattowitz? Buchen Sie den [Transfer von Krakau zum Flughafen Kattowitz]({TO_KTW})."),
    ("katowice-krakow", "body_pl", _b3_new("katowice-krakow", "body_pl", "**Czy mogę"),
     "**Czy mogę pojechać z Krakowa na lotnisko Katowice-Pyrzowice?**\n"
     f"Tak, zobacz [transfer z Krakowa na lotnisko Pyrzowice]({TO_KTW}).\n\n"
     "**Czy to regularny bus Pyrzowice–Kraków?**\nNie, to prywatny przejazd. Rezerwujesz cały samochód na wybraną "
     "godzinę, a nie miejsce w autobusie."),
    ("katowice-krakow", "body_en", _b3_new("katowice-krakow", "body_en", "**Can I"),
     "**Can I book Krakow to Katowice Airport too?**\n"
     f"Yes, see [Krakow to Katowice Airport]({TO_KTW}).\n\n"
     "**Is this a scheduled Katowice Airport–Krakow bus?**\nNo, it's a private ride. You book the whole van for the "
     "time you choose, not a seat on a bus."),
    ("katowice-krakow", "body_de", _b3_new("katowice-krakow", "body_de", "**Kann ich"),
     "**Kann ich von Krakau zum Flughafen Katowice-Pyrzowice fahren?**\n"
     f"Ja, siehe [Transfer von Krakau zum Flughafen Kattowitz]({TO_KTW}).\n\n"
     "**Ist das ein Linienbus Pyrzowice–Krakau?**\nNein, es ist eine private Fahrt. Sie buchen das ganze Fahrzeug "
     "für Ihre Wunschzeit, keinen Sitzplatz im Bus."),

    # balice-katowice: the 2026-12-17 link for "starting in the city" now has its own page.
    ("balice-katowice", "body_pl",
     "Zobacz [transfer Kraków – lotnisko Katowice-Pyrzowice](/transfery-lotniskowe/katowice-krakow)",
     f"Zobacz [transfer Kraków – lotnisko Katowice-Pyrzowice]({TO_KTW})"),
    ("balice-katowice", "body_en",
     "See the [Krakow – Katowice Airport transfer](/transfery-lotniskowe/katowice-krakow)",
     f"See the [Krakow – Katowice Airport transfer]({TO_KTW})"),
    ("balice-katowice", "body_de",
     "[Transfer Krakau – Flughafen Kattowitz](/transfery-lotniskowe/katowice-krakow)",
     f"[Transfer Krakau – Flughafen Kattowitz]({TO_KTW})"),

    # "Can I book the other way?" answers -> the new return routes.
    _faq_link("balice-katowice", "body_pl", "Czy mogę zamówić transfer w drugą stronę, z Katowic do Balic?",
              "Tak, ta sama trasa i zasady obowiązują w obie strony.",
              "Tak, to osobna trasa: [transfer z Katowic na lotnisko Balice](/transfery-lotniskowe/katowice-balice), "
              "ta sama stała cena."),
    _faq_link("balice-katowice", "body_en", "Can I book the transfer the other way, from Katowice to Balice?",
              "Yes, the same route and terms apply in both directions.",
              "Yes, see [Katowice to Krakow Airport](/transfery-lotniskowe/katowice-balice), same fixed price."),
    _faq_link("balice-katowice", "body_de", "Kann ich den Transfer auch in Gegenrichtung buchen, von Katowice nach Balice?",
              "Ja, Strecke und Bedingungen gelten in beide Richtungen.",
              "Ja, das ist eine eigene Strecke: [Transfer von Kattowitz zum Flughafen Krakau]"
              "(/transfery-lotniskowe/katowice-balice), zum gleichen Festpreis."),
    _faq_link("balice-zakopane", "body_pl", "Czy mogę zamówić transfer w drugą stronę, z Zakopanego na lotnisko?",
              "Tak, ta sama trasa i zasady obowiązują w obie strony.",
              "Tak, to osobna trasa: [transfer z Zakopanego na lotnisko Balice](/transfery-lotniskowe/zakopane-balice), "
              "w tej samej stałej cenie."),
    _faq_link("balice-zakopane", "body_en", "Can I book the transfer the other way, from Zakopane to the airport?",
              "Yes, the same route and terms apply in both directions.",
              "Yes, see [Zakopane to Krakow Airport](/transfery-lotniskowe/zakopane-balice), same fixed price."),
    _faq_link("balice-zakopane", "body_de", "Kann ich den Transfer auch in Gegenrichtung buchen, von Zakopane zum Flughafen?",
              "Ja, Strecke und Bedingungen gelten in beide Richtungen.",
              "Ja, das ist eine eigene Strecke: [Transfer von Zakopane zum Flughafen Krakau]"
              "(/transfery-lotniskowe/zakopane-balice), zum gleichen Festpreis."),
    _faq_link("balice-warszawa", "body_pl", "Czy można zamówić kurs w drugą stronę, z Warszawy na lotnisko Balice?",
              "Tak, odbierzemy Was spod domu w Warszawie i zawieziemy na lotnisko w Krakowie w tej samej cenie.",
              "Tak, to osobna trasa: [transfer z Warszawy na lotnisko Balice](/transfery-lotniskowe/warszawa-balice). "
              "Odbierzemy Was spod domu w Warszawie, w tej samej cenie."),
    _faq_link("balice-warszawa", "body_en", "Can I book the other way, from Warsaw to Krakow Airport?",
              "Yes. We pick you up at your door in Warsaw and drive you to Krakow Airport for the same price.",
              "Yes, see [Warsaw to Krakow Airport](/transfery-lotniskowe/warszawa-balice). We pick you up at your "
              "door in Warsaw, for the same price."),
    _faq_link("balice-warszawa", "body_de", "Kann ich auch in die andere Richtung buchen, von Warschau zum Flughafen Krakau?",
              "Ja. Wir holen Sie an Ihrer Haustür in Warschau ab und bringen Sie zum gleichen Preis zum Flughafen Krakau.",
              "Ja, siehe [Transfer von Warschau zum Flughafen Krakau](/transfery-lotniskowe/warszawa-balice). Wir "
              "holen Sie an Ihrer Haustür in Warschau ab, zum gleichen Preis."),
    _faq_link("balice-wroclaw", "body_pl", "Czy można zamówić kurs z Wrocławia na lotnisko Balice?",
              "Tak, odbierzemy Was spod domu we Wrocławiu i zawieziemy na lotnisko w Krakowie w tej samej cenie.",
              "Tak, to osobna trasa: [transfer z Wrocławia na lotnisko Balice](/transfery-lotniskowe/wroclaw-balice). "
              "Odbierzemy Was spod domu we Wrocławiu, w tej samej cenie."),
    _faq_link("balice-wroclaw", "body_en", "Can I book the other way, from Wroclaw to Krakow Airport?",
              "Yes. We pick you up at your door in Wroclaw and drive you to Krakow Airport for the same price.",
              "Yes, see [Wroclaw to Krakow Airport](/transfery-lotniskowe/wroclaw-balice). We pick you up at your "
              "door in Wroclaw, for the same price."),
    _faq_link("balice-wroclaw", "body_de", "Kann ich auch in die andere Richtung buchen, von Breslau zum Flughafen Krakau?",
              "Ja. Wir holen Sie an Ihrer Haustür in Breslau ab und bringen Sie zum gleichen Preis zum Flughafen Krakau.",
              "Ja, siehe [Transfer von Breslau zum Flughafen Krakau](/transfery-lotniskowe/wroclaw-balice). Wir holen "
              "Sie an Ihrer Haustür in Breslau ab, zum gleichen Preis."),
    _faq_link("balice-rzeszow", "body_pl", "Czy można zamówić kurs z Rzeszowa na lotnisko Balice?",
              "Tak, odbierzemy Was spod domu i zawieziemy na lotnisko w Krakowie w tej samej cenie.",
              "Tak, to osobna trasa: [transfer z Rzeszowa na lotnisko Balice](/transfery-lotniskowe/rzeszow-balice). "
              "Odbierzemy Was spod domu, w tej samej cenie."),
    _faq_link("balice-rzeszow", "body_en", "Can I book the other way, from Rzeszow to Krakow Airport?",
              "Yes. We pick you up at your door and drive you to Krakow Airport for the same price.",
              "Yes, see [Rzeszow to Krakow Airport](/transfery-lotniskowe/rzeszow-balice). We pick you up at your "
              "door, for the same price."),
    _faq_link("balice-rzeszow", "body_de", "Kann ich auch in die andere Richtung buchen, von Rzeszów zum Flughafen Krakau?",
              "Ja. Wir holen Sie an Ihrer Haustür ab und bringen Sie zum gleichen Preis zum Flughafen Krakau.",
              "Ja, siehe [Transfer von Rzeszów zum Flughafen Krakau](/transfery-lotniskowe/rzeszow-balice). Wir holen "
              "Sie an Ihrer Haustür ab, zum gleichen Preis."),
]
