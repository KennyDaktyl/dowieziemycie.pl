"""transfer247.pl, December 2026: the Kraków – Zakopane day trip, the
train/bus/transfer guide, EN/DE versions of three Polish-only guides and
corrections of existing texts. Bodies are the .md files next to this one;
used by manage.py apply_zakopane_content."""

from pathlib import Path

from .airports import EDITS as AIRPORT_EDITS

HERE = Path(__file__).parent


def body(name):
    return (HERE / f"{name}.md").read_text(encoding="utf-8").strip()


PHOTO = "routes/gallery/transfer-to-zakopane-from-krakow-airport.webp"
PHOTO_THUMB = "routes/gallery/thumbs/transfer-to-zakopane-from-krakow-airport_thumb.webp"
PHOTO_CAPTION = "transfer247.pl – Volkswagen Multivan, Zakopane"

TOUR_SLUG = "krakow-zakopane"
TOUR_PRICE = {"price": "999", "price_eur": "238"}
TOUR = {
    "duration": "do 10 h",
    "duration_minutes": 600,
    "title_pl": "Wycieczka do Zakopanego",
    "title_en": "Zakopane Day Trip",
    "title_de": "Tagesausflug Zakopane",
    "h1_pl": "Wycieczka do Zakopanego z Krakowa",
    "h1_en": "Krakow to Zakopane Day Trip by Private Van",
    "h1_de": "Tagesausflug von Krakau nach Zakopane",
    "summary_pl": "Krupówki, Gubałówka i termy w jeden dzień, z kierowcą, który czeka na miejscu.",
    "summary_en": "Krupówki Street, Gubałówka and thermal baths in one day, with a driver who waits for you.",
    "summary_de": "Krupówki, Gubałówka und Thermalbad an einem Tag – mit Fahrer, der vor Ort wartet.",
    "seo_title_pl": "Wycieczka do Zakopanego z Krakowa od {price} | Prywatny bus",
    "seo_title_en": "Krakow to Zakopane Day Trip from {price} | Private Van",
    "seo_title_de": "Tagesausflug Krakau – Zakopane ab {price} | Privat-Van",
    "seo_description_pl": (
        "Prywatna wycieczka z Krakowa do Zakopanego i z powrotem. Kierowca czeka na miejscu, bus do 6 osób, "
        "stała cena od {price} za samochód."
    ),
    "seo_description_en": (
        "Private day trip from Krakow to Zakopane and back. Your driver waits while you explore. Van for up to 6, "
        "fixed price from {price} per vehicle."
    ),
    "seo_description_de": (
        "Privater Tagesausflug von Krakau nach Zakopane und zurück. Der Fahrer wartet vor Ort, Van für bis zu "
        "6 Personen, Festpreis ab {price}."
    ),
    "body_pl": body("tour_pl"), "body_en": body("tour_en"), "body_de": body("tour_de"),
}

GUIDE_SLUG = "krakow-zakopane-pociag-autobus-czy-transfer"
GUIDE = {
    "published_at": "2026-12-17",
    "tag_pl": "Poradnik", "tag_en": "Guide", "tag_de": "Ratgeber",
    "title_pl": "Jak dojechać z Krakowa do Zakopanego: pociąg, autobus czy prywatny transfer?",
    "title_en": "How to Get from Krakow to Zakopane: Train, Bus or Private Transfer",
    "title_de": "Von Krakau nach Zakopane: Zug, Bus oder privater Transfer?",
    "excerpt_pl": "Porównanie pociągu, autobusu i prywatnego transferu: czas, ceny, bagaż i korki na zakopiance.",
    "excerpt_en": "Train, bus and private transfer compared by travel time, price, luggage and traffic.",
    "excerpt_de": "Zug, Bus und privater Transfer im Vergleich: Fahrzeit, Preise, Gepäck und Verkehr.",
    "seo_title_pl": "Kraków – Zakopane: pociąg, autobus czy transfer? (2026/2027)",
    "seo_title_en": "Krakow to Zakopane: Train, Bus or Private Transfer? (2026/27)",
    "seo_title_de": "Krakau – Zakopane: Zug, Bus oder Transfer? (2026/27)",
    "seo_description_pl": (
        "Jak dojechać z Krakowa do Zakopanego? Porównanie pociągu, autobusu i prywatnego transferu: czas, ceny, "
        "bagaż i korki na zakopiance."
    ),
    "seo_description_en": (
        "How to get from Krakow to Zakopane: train, bus and private transfer compared by travel time, price, "
        "luggage and traffic, with tips for winter."
    ),
    "seo_description_de": (
        "Von Krakau nach Zakopane: Zug, Bus und privater Transfer im Vergleich – Fahrzeit, Preise, Gepäck und "
        "Verkehr, mit Tipps für den Winter."
    ),
    "body_pl": body("guide_pl"), "body_en": body("guide_en"), "body_de": body("guide_de"),
}
GUIDE_LINK = {
    "label_pl": "Koleje Małopolskie: rozkład i cena biletu",
    "label_en": "Koleje Małopolskie: train timetable and fare",
    "label_de": "Koleje Małopolskie: Fahrplan und Fahrpreis",
    "url": "https://kolejemalopolskie.com.pl/pl/rozklad-jazdy/rozklady-kolejowe/krakow-glowny-zakopane",
}

# Filled only where the field is still blank, so a later Admin edit is safe.
TRANSLATIONS = {
    "balice-zakopane-ile-kosztuje": {
        "body_en": body("balice_zakopane_en"), "body_de": body("balice_zakopane_de"),
        "seo_title_en": "Krakow Airport to Zakopane 2026: Price & Travel Time",
        "seo_title_de": "Flughafen Krakau – Zakopane 2026: Preis & Fahrzeit",
        "seo_description_en": (
            "Krakow Airport to Zakopane transfer: fixed price from {price:route:balice-zakopane}, 24/7, no "
            "surcharges. Travel time, route, ski luggage and online booking."
        ),
        "seo_description_de": (
            "Transfer Flughafen Krakau – Zakopane: Festpreis ab {price:route:balice-zakopane}, 24/7, ohne "
            "Zuschläge. Fahrzeit, Strecke, Skigepäck und Online-Buchung."
        ),
    },
    "auschwitz-birkenau-jak-zaplanowac-wycieczke": {
        "body_en": body("auschwitz_en"), "body_de": body("auschwitz_de"),
        "seo_title_en": "How to Visit Auschwitz-Birkenau from Krakow: A Guide",
        "seo_title_de": "Auschwitz-Birkenau ab Krakau besuchen: Ratgeber",
        "seo_description_en": (
            "Plan a visit to Auschwitz-Birkenau from Krakow: entry cards, visiting rules and a private transfer "
            "with a waiting driver from {price:tour:auschwitz-birkenau-transfer247}."
        ),
        "seo_description_de": (
            "Besuch in Auschwitz-Birkenau ab Krakau planen: Einlasskarten, Regeln und privater Transfer mit "
            "wartendem Fahrer ab {price:tour:auschwitz-birkenau-transfer247}."
        ),
    },
    "kopalnia-soli-wieliczka-transfer-i-bilety": {
        "body_en": body("wieliczka_en"), "body_de": body("wieliczka_de"),
        "seo_title_en": "Wieliczka Salt Mine from Krakow: Transfer & Tickets",
        "seo_title_de": "Salzbergwerk Wieliczka ab Krakau: Transfer & Tickets",
        "seo_description_en": (
            "Krakow to Wieliczka Salt Mine from {price:tour:wieliczka-transfer247} with a waiting driver. "
            "Tickets, Tourist or Miners' Route and how much time to allow."
        ),
        "seo_description_de": (
            "Von Krakau zum Salzbergwerk Wieliczka ab {price:tour:wieliczka-transfer247}, der Fahrer wartet. "
            "Tickets, Routen und wie viel Zeit Sie einplanen sollten."
        ),
    },
}

_RAFT_PRICE = {
    "pl": (
        "Cena ustalana jest indywidualnie, w zależności od wybranej przystani i liczby osób — skontaktuj się z "
        "nami, a przygotujemy wycenę.",
        "Stała cena od {price} za cały samochód do 6 osób, w obie strony i z oczekiwaniem kierowcy. Bilet na "
        "tratwę kupuje się osobno, w przystani.",
    ),
    "en": (
        "The price is set individually, depending on the starting harbour and the number of people. Contact us "
        "and we will prepare a quote.",
        "A fixed price from {price} for the whole van, up to 6 people, including the return journey and the "
        "driver's waiting time. Raft tickets are bought separately at the harbour.",
    ),
    "de": (
        "Der Preis wird individuell festgelegt, je nach Anlegestelle und Personenzahl. Kontaktieren Sie uns, und "
        "wir erstellen Ihnen ein Angebot.",
        "Festpreis ab {price} für das ganze Fahrzeug mit bis zu 6 Personen, inklusive Rückfahrt und Wartezeit des "
        "Fahrers. Das Floßticket kaufen Sie separat an der Anlegestelle.",
    ),
}

_AIRPORT_PYRZOWICE = {
    "pl": " Możemy też zawieźć Cię z Balic na lotnisko Katowice-Pyrzowice — podaj ten adres w formularzu, a cenę "
          "potwierdzimy przy rezerwacji. Jedziesz z miasta? Zobacz [transfer Kraków – lotnisko "
          "Katowice-Pyrzowice](/transfery-lotniskowe/katowice-krakow).",
    "en": " We can also take you from Balice to Katowice-Pyrzowice Airport — enter that address in the form and "
          "we'll confirm the price when you book. Starting in the city? See the [Krakow – Katowice Airport "
          "transfer](/transfery-lotniskowe/katowice-krakow).",
    "de": " Auf Wunsch fahren wir auch von Balice zum Flughafen Kattowitz-Pyrzowice – geben Sie diese Adresse im "
          "Formular an, den Preis bestätigen wir bei der Buchung. Sie starten in der Stadt? Sehen Sie sich den "
          "[Transfer Krakau – Flughafen Kattowitz](/transfery-lotniskowe/katowice-krakow) an.",
}


def _add(anchor, extra):
    return anchor, anchor + extra


# (model, slug, field, old, new): `old` is replaced by `new` once; when `new`
# is already there the edit is done, when neither is, the command reports it.
EDITS = [
    *AIRPORT_EDITS,

    ("route", "balice-zakopane", "duration", "~1 h 40 minutes", "ok. 1 h 45 min – 2 h"),
    ("route", "balice-zakopane", "seo_description_pl",
     "Ok. 2 h, stała cena od {price}, bus do 6 osób, śledzenie lotu, 24/7. Zarezerwuj.",
     "Ok. 1 h 45 min – 2 h, stała cena od {price}, bus do 6 osób, śledzenie lotu, 24/7."),
    ("route", "balice-zakopane", "seo_description_en",
     "from Krakow Balice airport to your Zakopane hotel. About 2 h,",
     "from Krakow Airport to your Zakopane hotel. Approx. 1 h 45 min – 2 h,"),
    ("route", "balice-zakopane", "seo_description_de",
     "Ca. 2 h, Festpreis ab {price}, Van bis 6 Personen, Flugverfolgung, 24/7.",
     "Ca. 1 Std. 45 Min. – 2 Std., Festpreis ab {price}, Van bis 6 Personen, 24/7."),
    ("route", "balice-zakopane", "body_pl", "Przejazd trwa około 2 godzin, więc", "Przejazd trwa ok. 1 h 45 min – 2 h, więc"),
    ("route", "balice-zakopane", "body_en", "The ride takes about 2 hours, so", "The ride takes approx. 1 h 45 min – 2 h, so"),
    ("route", "balice-zakopane", "body_de", "Die Fahrt dauert etwa 2 Stunden, daher",
     "Die Fahrt dauert ca. 1 Std. 45 Min. – 2 Std., daher"),
    ("route", "balice-krakow", "body_pl", "(/transfery-lotniskowe/balice-zakopane) — ok. 2 godzin,",
     "(/transfery-lotniskowe/balice-zakopane) — ok. 1 h 45 min – 2 h,"),
    ("route", "balice-krakow", "body_en", "(/transfery-lotniskowe/balice-zakopane) — about 2 hours,",
     "(/transfery-lotniskowe/balice-zakopane) — approx. 1 h 45 min – 2 h,"),

    ("route", "balice-katowice", "duration", "~1 h", "ok. 1 h 20 min"),
    ("route", "balice-katowice", "seo_title_pl", "Transfer Balice – Pyrzowice (Kraków ↔ Katowice) | 24/7",
     "Transfer Balice – Katowice od {price} | Bus do 6 osób"),
    ("route", "balice-katowice", "seo_title_en", "Krakow – Katowice Airport Transfer from {price} | 24/7",
     "Krakow Airport to Katowice Transfer from {price} | Private Van"),
    ("route", "balice-katowice", "seo_title_de", "Transfer Flughafen Krakau – Kattowitz ab {price} | 24/7",
     "Transfer Flughafen Krakau – Kattowitz ab {price} | Privat-Van"),
    ("route", "balice-katowice", "seo_description_pl",
     "Transfer między lotniskami Kraków Balice i Katowice Pyrzowice w obie strony. Ok. 1h20, stała cena od "
     "{price}, bus do 6 osób, śledzenie lotu 24/7.",
     "Prywatny transfer z lotniska Kraków-Balice do Katowic pod wskazany adres. Ok. 1 h 20 min, stała cena od "
     "{price}, bus do 6 osób, śledzenie lotu, 24/7."),
    ("route", "balice-katowice", "seo_description_en",
     "Transfer between Krakow Balice and Katowice Pyrzowice airports, both ways. About 1h20, fixed price from "
     "{price}, van for up to 6, flight tracking 24/7.",
     "Private transfer from Krakow Airport to your address in Katowice. Approx. 1 h 20 min, fixed price from "
     "{price}, van for up to 6, flight tracking, 24/7."),
    ("route", "balice-katowice", "seo_description_de",
     "Transfer zwischen den Flughäfen Krakau-Balice und Kattowitz-Pyrzowice in beide Richtungen. Ca. 1,3 h, "
     "Festpreis ab {price}, Van bis 6 Personen.",
     "Privater Transfer vom Flughafen Krakau zu Ihrer Adresse in Kattowitz. Ca. 1 Std. 20 Min., Festpreis ab "
     "{price}, Van bis 6 Personen, 24/7."),
    ("route", "balice-katowice", "body_pl",
     *_add("spotkanie biznesowe, wydarzenie w Katowicach lub dalszą podróż koleją z katowickiego dworca.",
           _AIRPORT_PYRZOWICE["pl"])),
    ("route", "balice-katowice", "body_en",
     *_add("a business meeting, an event in Katowice, or an onward train from Katowice station.",
           _AIRPORT_PYRZOWICE["en"])),
    ("route", "balice-katowice", "body_de",
     *_add("einer Veranstaltung in Katowice oder zur Weiterreise mit dem Zug ab dem Bahnhof Katowice.",
           _AIRPORT_PYRZOWICE["de"])),
    ("post", "krakow-airport-transfer-to-hotel-guide", "body_pl",
     "przejazd między lotniskami [Balice – Katowice]", "przejazd [Balice – Katowice]"),

    ("route", "katowice-krakow", "body_pl",
     "Tak, wybierz większy pojazd w tabeli cen, jeśli jest dostępny dla tej trasy.",
     "Jeździmy jednym mikrobusem dla maksymalnie 6 pasażerów. Przy większej grupie napisz do nas przed "
     "rezerwacją — sprawdzimy, czy możemy zorganizować drugi pojazd."),
    ("route", "katowice-krakow", "body_en", "Yes, choose an available larger vehicle in the booking table.",
     "We drive one van for up to 6 passengers. If your group is larger, message us before booking and we'll "
     "check whether a second vehicle can be arranged."),
    ("route", "katowice-krakow", "body_de",
     "Ja, wählen Sie in der Preistabelle ein größeres Fahrzeug, sofern es für diese Strecke verfügbar ist.",
     "Wir fahren mit einem Kleinbus für bis zu 6 Fahrgäste. Bei größeren Gruppen schreiben Sie uns bitte vor "
     "der Buchung — wir prüfen, ob ein zweites Fahrzeug möglich ist."),

    *(("tour", "krakow-splyw-dunajcem", f"body_{lang}", *_RAFT_PRICE[lang]) for lang in ("pl", "en", "de")),
    ("tour", "krakow-splyw-dunajcem", "body_pl", "z Sromowiec Kątów lub Katy do Szczawnicy",
     "ze Sromowiec Wyżnych-Kątów do Szczawnicy"),
    ("tour", "krakow-splyw-dunajcem", "body_pl", "Najczęściej z Sromowiec Kątów lub Katy —",
     "Najczęściej ze Sromowiec Wyżnych-Kątów —"),
    ("tour", "krakow-splyw-dunajcem", "body_en", "from Sromowce Kąty or Sromowce Niżne to",
     "from Sromowce Wyżne-Kąty or Sromowce Niżne to"),
    ("tour", "krakow-splyw-dunajcem", "body_en", "Usually from Sromowce Kąty or",
     "Usually from Sromowce Wyżne-Kąty or"),
    ("tour", "krakow-splyw-dunajcem", "body_de", "von Sromowce Kąty oder", "von Sromowce Wyżne-Kąty oder"),
    ("tour", "krakow-splyw-dunajcem", "body_de", "Meistens in Sromowce Kąty oder",
     "Meistens in Sromowce Wyżne-Kąty oder"),

    ("post", "balice-zakopane-ile-kosztuje", "body_pl",
     "Jeśli masz w planach więcej niż same Tatry, w okolicy warto rozważyć [wycieczkę do Kopalni Soli "
     "Wieliczka](/wycieczki/wieliczka-transfer247) po drodze z lotniska, rodzinny dzień na trasie rowerowej Velo "
     "Czorsztyn wokół Jeziora Czorsztyńskiego, albo [spływ Dunajcem przełomem "
     "pienińskim](/wycieczki/krakow-splyw-dunajcem) — obie atrakcje leżą niedaleko trasy Balice–Zakopane i dobrze "
     "łączą się w jednodniową wycieczkę.",
     "Masz tylko jeden dzień? Wybierz [wycieczkę do Zakopanego z Krakowa](/wycieczki/krakow-zakopane) z kierowcą, "
     "który czeka na miejscu. Przy dłuższym pobycie warto rozważyć rodzinny dzień na trasie rowerowej Velo "
     "Czorsztyn wokół Jeziora Czorsztyńskiego albo [spływ Dunajcem przełomem "
     "pienińskim](/wycieczki/krakow-splyw-dunajcem). [Kopalnia Soli Wieliczka](/wycieczki/wieliczka-transfer247) "
     "to osobna wycieczka z Krakowa — leży w innym kierunku.\n\nJedziesz z miasta, a nie z lotniska? Porównaj "
     "możliwości w poradniku [Kraków – Zakopane: pociąg, autobus czy "
     "transfer](/blog/krakow-zakopane-pociag-autobus-czy-transfer)."),
    ("post", "balice-zakopane-ile-kosztuje", "body_pl", "## Co warto zobaczyć po drodze lub przy okazji wyjazdu w Tatry",
     "## Co warto zobaczyć przy okazji wyjazdu w Tatry"),

    # Links to the new day trip and guide.
    ("route", "krakow-zakopane", "body_pl",
     *_add("Zobacz też [transfer z lotniska Balice do Zakopanego](/transfery-lotniskowe/balice-zakopane).",
           "\n\nJedziesz tylko na jeden dzień? Wybierz [wycieczkę do Zakopanego z "
           "Krakowa](/wycieczki/krakow-zakopane) — kierowca czeka na miejscu i odwozi Was z powrotem. Wahasz się "
           "jeszcze nad środkiem transportu? Przeczytaj [porównanie pociągu, autobusu i "
           "transferu](/blog/krakow-zakopane-pociag-autobus-czy-transfer).")),
    ("route", "krakow-zakopane", "body_en",
     *_add("See also the [transfer from Balice Airport to Zakopane](/transfery-lotniskowe/balice-zakopane).",
           "\n\nOnly going for the day? Choose the [Krakow to Zakopane day trip](/wycieczki/krakow-zakopane) — "
           "the driver waits for you and takes you back. Still deciding how to travel? Read our [train, bus and "
           "transfer comparison](/blog/krakow-zakopane-pociag-autobus-czy-transfer).")),
    ("route", "krakow-zakopane", "body_de",
     *_add("Sehen Sie auch den [Transfer vom Flughafen Balice nach "
           "Zakopane](/transfery-lotniskowe/balice-zakopane).",
           "\n\nSie möchten nur einen Tag bleiben? Dann passt der [Tagesausflug von Krakau nach "
           "Zakopane](/wycieczki/krakow-zakopane) – der Fahrer wartet vor Ort und bringt Sie zurück. Noch "
           "unentschlossen? Lesen Sie den [Vergleich von Zug, Bus und "
           "Transfer](/blog/krakow-zakopane-pociag-autobus-czy-transfer).")),
    ("route", "balice-zakopane", "body_pl",
     *_add("[Balice – Zakopane: ile trwa transfer i ile kosztuje](/blog/balice-zakopane-ile-kosztuje).",
           " Startujesz z Krakowa? Zobacz jednodniową [wycieczkę do Zakopanego](/wycieczki/krakow-zakopane) i "
           "porównanie [pociąg, autobus czy transfer](/blog/krakow-zakopane-pociag-autobus-czy-transfer).")),
    ("route", "balice-zakopane", "body_en",
     *_add("or the [Krakow Airport transfer to the city centre](/transfery-lotniskowe/balice-krakow).",
           " Starting from Krakow? See our [Zakopane day trip](/wycieczki/krakow-zakopane) and the guide to [train, "
           "bus or transfer](/blog/krakow-zakopane-pociag-autobus-czy-transfer).")),
    ("route", "balice-zakopane", "body_de",
     *_add("den [Flughafentransfer Krakau ins Stadtzentrum](/transfery-lotniskowe/balice-krakow).",
           " Sie starten in Krakau? Sehen Sie sich den [Tagesausflug nach Zakopane](/wycieczki/krakow-zakopane) "
           "und den Vergleich [Zug, Bus oder Transfer](/blog/krakow-zakopane-pociag-autobus-czy-transfer) an.")),

    # Polish guides corrected against auschwitz.org and wieliczka-saltmine.com (December 2026).
    ("post", "auschwitz-birkenau-jak-zaplanowac-wycieczke", "body_pl",
     "Wstęp na teren byłego obozu jest **bezpłatny indywidualnie poza godzinami szczytu**, natomiast w godzinach "
     "największego ruchu (zwykle 10:00–15:00) obowiązkowe jest zwiedzanie z przewodnikiem w zorganizowanej grupie "
     "— bilet na taką wizytę trzeba zarezerwować z wyprzedzeniem. Oficjalną rezerwację i aktualny cennik "
     "znajdziesz na stronie Miejsca Pamięci i Muzeum Auschwitz-Birkenau. Cena transferu, który organizujemy, "
     "**nie obejmuje** biletu wstępu — to opłata pobierana bezpośrednio przez muzeum.",
     "Wstęp na teren Miejsca Pamięci jest **bezpłatny**, ale każdy potrzebuje imiennej karty wstępu na konkretną "
     "godzinę. Karty są dostępne **wyłącznie online** na [visit.auschwitz.org](https://visit.auschwitz.org/) — przy "
     "wejściu ich nie dostaniesz, a ich liczba jest ograniczona. Możesz zwiedzać samodzielnie albo dołączyć do "
     "grupy z przewodnikiem-edukatorem (zwiedzanie płatne); grupy zorganizowane muszą mieć przewodnika. Aktualny "
     "cennik i wolne terminy sprawdzisz na oficjalnej stronie. Cena transferu, który organizujemy, **nie "
     "obejmuje** karty wstępu ani przewodnika — opłaty pobiera bezpośrednio muzeum."),
    ("post", "auschwitz-birkenau-jak-zaplanowac-wycieczke", "body_pl",
     "Bilety wstępu (jeśli wymagane w danej godzinie) kupuje się osobno, bezpośrednio przez Miejsce Pamięci.",
     "Kartę wstępu rezerwujesz osobno, online na visit.auschwitz.org."),
    ("post", "auschwitz-birkenau-jak-zaplanowac-wycieczke", "body_pl",
     "W godzinach szczytu (10:00–15:00) zwiedzanie indywidualne jest ograniczone i wymaga rezerwacji grupy z "
     "przewodnikiem — warto sprawdzić to wcześniej na oficjalnej stronie muzeum.",
     "Przy wizycie indywidualnej nie jest to obowiązkowe, ale muzeum je zaleca. Podstawowe zwiedzanie z "
     "przewodnikiem trwa ok. 3,5 godziny. Termin zarezerwuj wcześniej na visit.auschwitz.org."),
    ("post", "kopalnia-soli-wieliczka-transfer-i-bilety", "body_pl", "i trwa około 2–2,5 godziny.",
     "i trwa około 2–3 godzin."),
    ("post", "kopalnia-soli-wieliczka-transfer-i-bilety", "body_pl",
     "Trwa około 3 godzin i wymaga wcześniejszej rezerwacji.",
     "Trwa około 2–3 godzin, a liczba miejsc jest ograniczona, więc warto zarezerwować ją wcześniej."),
    ("post", "kopalnia-soli-wieliczka-transfer-i-bilety", "body_pl",
     "Tak, oba pojazdy mają miejsce na foteliki dziecięce — poinformuj o tym przy rezerwacji.",
     "Tak, w naszym Multivanie jest miejsce na foteliki dziecięce — poinformuj o tym przy rezerwacji."),
]
