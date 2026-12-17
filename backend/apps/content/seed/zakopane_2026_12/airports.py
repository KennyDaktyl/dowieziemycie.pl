"""Corrections from 2026-12-17: the amount left in an h1, the closest airport
to Auschwitz, rides TO Katowice Airport and links to the ride to Balice.
Same format as EDITS in __init__.py."""

TO_BALICE = "/transfery-lotniskowe/transfer-na-lotnisko-balice"

_AUSCHWITZ = "closest-airport-to-auschwitz"

_PYRZOWICE_PL = """## Transport na lotnisko Pyrzowice z Krakowa

Lecisz z Katowic-Pyrzowic? Odbieramy Cię spod wskazanego adresu w Krakowie — domu, hotelu albo apartamentu — i jedziemy prosto pod terminal.

- **Czas przejazdu:** około 1 h 30 min, zależnie od ruchu na A4.
- **Cena:** stała, od {price} za cały samochód do 6 osób, a nie za osobę.
- **Nocny wylot:** bez dopłaty, jeździmy 24/7.
- **Kiedy wyjechać:** zaplanuj wyjazd z Krakowa ok. 4 godziny przed wylotem w strefie Schengen i ok. 4,5 godziny przed lotem poza nią. Dokładną godzinę ustalimy przy rezerwacji.

### Bus Kraków–Pyrzowice czy prywatny przewóz osób?

Autobus kursuje według rozkładu i zatrzymuje się na wyznaczonych przystankach, więc sprawdzi się przy jednej osobie z lekkim bagażem. **Nie jesteśmy regularną linią autobusową** i nie sprzedajemy biletów na pojedyncze miejsca. To prywatny przewóz osób: rezerwujesz cały samochód, wybierasz godzinę i jedziesz od drzwi do terminala bez przesiadek.

"""
_PYRZOWICE_EN = """## Krakow to Katowice Airport: getting to your flight

Flying out of Katowice-Pyrzowice? We pick you up at your address in Krakow — home, hotel or apartment — and drive straight to the terminal.

- **Travel time:** about 1 hour 30 minutes, depending on traffic on the A4.
- **Price:** fixed, from {price} for the whole van with up to 6 people, not per person.
- **Night flights:** no surcharge, we drive 24/7.
- **When to leave:** plan to leave Krakow about 4 hours before a Schengen flight and about 4.5 hours before a non-Schengen one. We'll agree the exact time when you book.

### Krakow–Katowice Airport bus or a private ride?

A bus runs to a timetable and stops at fixed points, which suits one person with light luggage. **We are not a scheduled bus line** and we don't sell single seats. This is a private ride: you book the whole van, choose the time and travel from your door to the terminal without changing.

"""
_PYRZOWICE_DE = """## Von Krakau zum Flughafen Kattowitz-Pyrzowice

Sie fliegen ab Kattowitz-Pyrzowice? Wir holen Sie an Ihrer Adresse in Krakau ab – zu Hause, am Hotel oder Apartment – und fahren direkt zum Terminal.

- **Fahrzeit:** etwa 1 Stunde 30 Minuten, je nach Verkehr auf der A4.
- **Preis:** Festpreis ab {price} für das ganze Fahrzeug mit bis zu 6 Personen, nicht pro Person.
- **Nachtflüge:** ohne Zuschlag, wir fahren rund um die Uhr.
- **Abfahrtszeit:** Planen Sie die Abfahrt in Krakau etwa 4 Stunden vor einem Flug im Schengen-Raum und etwa 4,5 Stunden vor einem Flug außerhalb ein. Die genaue Zeit vereinbaren wir bei der Buchung.

### Bus Krakau–Pyrzowice oder private Fahrt?

Ein Bus fährt nach Fahrplan und hält an festen Haltestellen – das passt für eine Person mit wenig Gepäck. **Wir sind keine Linienbus-Verbindung** und verkaufen keine Einzelplätze. Sie buchen das ganze Fahrzeug, wählen die Uhrzeit und fahren ohne Umsteigen von der Haustür bis zum Terminal.

"""

EDITS = [
    # An amount typed into the h1, long out of date with the price list.
    ("route", "transfer-na-lotnisko-balice", "h1_pl", "Transfer na lotnisko Balice z Krakowa — 149 zł",
     "Transfer na lotnisko Balice z Krakowa"),
    ("route", "transfer-na-lotnisko-balice", "h1_de", "Transfer zum Flughafen Krakau-Balice — ab 35 €",
     "Transfer zum Flughafen Krakau-Balice"),
    ("route", "transfer-na-lotnisko-balice", "name_de", "Transfer zum Flughafen Balice from Krakow",
     "Transfer von Krakau zum Flughafen Balice"),

    # Krakow Airport is the closer one (about 60 km and 63 km by road).
    ("post", _AUSCHWITZ, "seo_title_pl", "Najbliższe lotnisko do Auschwitz | Kraków czy Katowice?",
     "Najbliższe lotnisko Auschwitz: Kraków (KRK) czy Katowice"),
    ("post", _AUSCHWITZ, "seo_title_en", "Closest Airport to Auschwitz: Krakow or Katowice? (2026)",
     "Closest Airport to Auschwitz: Krakow (KRK) vs Katowice"),
    ("post", _AUSCHWITZ, "seo_title_de", "Flughafen nahe Auschwitz: Krakau oder Kattowitz? (2026)",
     "Nächster Flughafen Auschwitz: Krakau (KRK) oder Kattowitz"),
    ("post", _AUSCHWITZ, "seo_description_pl",
     "Najbliższe lotnisko do Auschwitz: Kraków-Balice czy Katowice-Pyrzowice? Porównanie czasu dojazdu, kosztów i "
     "prywatnego transferu z lotniska do Muzeum.",
     "Najbliżej Auschwitz-Birkenau leży lotnisko Kraków-Balice, ok. 50–60 km. Katowice-Pyrzowice: ok. 60–70 km. "
     "Porównanie odległości i czasu dojazdu."),
    ("post", _AUSCHWITZ, "seo_description_en",
     "Which airport is closest to Auschwitz? Krakow vs Katowice compared: drive time, cost and a private transfer "
     "from the airport to the Memorial.",
     "Krakow Airport (KRK) is the closest to Auschwitz, about 50–60 km by road. Katowice (KTW) is about 60–70 km "
     "away. Distances and drive times compared."),
    ("post", _AUSCHWITZ, "seo_description_de",
     "Welcher Flughafen liegt am nächsten an Auschwitz? Krakau oder Kattowitz im Vergleich: Fahrzeit, Kosten und "
     "privater Transfer ab dem Flughafen.",
     "Krakau (KRK) liegt Auschwitz am nächsten: etwa 50–60 km. Kattowitz (KTW) ist etwa 60–70 km entfernt. "
     "Entfernungen und Fahrzeiten im Vergleich."),
    ("post", _AUSCHWITZ, "excerpt_pl",
     "Które lotnisko wybrać do Auschwitz-Birkenau: Kraków Balice czy Katowice Pyrzowice?",
     "Bliżej jest Kraków-Balice (ok. 50–60 km) niż Katowice-Pyrzowice (ok. 60–70 km). Kiedy wybrać które?"),
    ("post", _AUSCHWITZ, "excerpt_en",
     "Which airport is best for Auschwitz-Birkenau: Krakow Balice or Katowice Pyrzowice?",
     "Krakow Airport (about 50–60 km) is closer than Katowice (about 60–70 km). When does each one make sense?"),
    ("post", _AUSCHWITZ, "excerpt_de",
     "Welcher Flughafen ist besser für Auschwitz-Birkenau: Krakau Balice oder Katowice Pyrzowice?",
     "Krakau (etwa 50–60 km) liegt näher als Kattowitz (etwa 60–70 km). Wann passt welcher Flughafen?"),
    ("post", _AUSCHWITZ, "body_pl",
     "Najbliższe duże lotniska do Muzeum Auschwitz-Birkenau to **Kraków-Balice (KRK)** i **Katowice-Pyrzowice "
     "(KTW)**. Oba sprawdzają się dobrze, a wybór",
     "Najbliżej Auschwitz-Birkenau leży lotnisko **Kraków-Balice (KRK)**, ok. 50–60 km drogą. Lotnisko "
     "**Katowice-Pyrzowice (KTW)** jest nieco dalej, ok. 60–70 km. Różnica jest niewielka, więc wybór"),
    ("post", _AUSCHWITZ, "body_en",
     "The closest major airports to Auschwitz-Birkenau are **Krakow Airport (KRK Balice)** and **Katowice Airport "
     "(KTW Pyrzowice)**. Both can work well, but the best choice depends",
     "The closest airport to Auschwitz-Birkenau is **Krakow Airport (KRK)**, about 50–60 km away by road. "
     "**Katowice Airport (KTW)** is slightly further, about 60–70 km. The difference is small, so the best choice "
     "also depends"),
    ("post", _AUSCHWITZ, "body_de",
     "Die nächstgelegenen großen Flughäfen für Auschwitz-Birkenau sind der **Flughafen Krakau (KRK Balice)** und der "
     "**Flughafen Katowice (KTW Pyrzowice)**. Beide eignen sich gut, aber die beste Wahl hängt von Flugzeiten,",
     "Der nächstgelegene Flughafen zu Auschwitz-Birkenau ist **Krakau (KRK)**, etwa 50–60 km entfernt. Der Flughafen "
     "**Kattowitz (KTW)** liegt mit etwa 60–70 km etwas weiter weg. Der Unterschied ist gering, deshalb hängt die "
     "beste Wahl auch von Flugzeiten,"),
    ("post", _AUSCHWITZ, "body_pl",
     "Z Pyrzowic do Oświęcimia jest drogowo często nieco bliżej, ale lotnisko w Balicach jest zwykle wygodniejsze, "
     "jeśli nocujesz w Krakowie albo chcesz połączyć Auschwitz z Wieliczką lub zwiedzaniem miasta. W obu",
     "| Lotnisko | Odległość drogą | Czas przejazdu bez korków | Kiedy wybrać |\n|---|---|---|---|\n"
     "| Kraków-Balice (KRK) | ok. 50–60 km | ok. 55 min | nocujesz w Krakowie albo łączysz Auschwitz z Wieliczką lub "
     "zwiedzaniem miasta |\n"
     "| Katowice-Pyrzowice (KTW) | ok. 60–70 km | ok. 1 h | lot jest tańszy lub ma lepsze godziny |\n\nW obu"),
    ("post", _AUSCHWITZ, "body_en",
     "Katowice Airport is often slightly closer by road to Oświęcim, while Krakow Airport is usually more convenient "
     "if your hotel is in Krakow or if you want to combine Auschwitz with Wieliczka or the city centre. In both",
     "| Airport | Distance by road | Drive time without traffic | When to choose it |\n|---|---|---|---|\n"
     "| Krakow (KRK) | about 50–60 km | about 55 min | you're staying in Krakow or combining Auschwitz with Wieliczka "
     "or the city |\n"
     "| Katowice (KTW) | about 60–70 km | about 1 h | the flight is cheaper or has better times |\n\nIn both"),
    ("post", _AUSCHWITZ, "body_de",
     "Der Flughafen Katowice liegt auf der Straße oft etwas näher an Oświęcim, während der Flughafen Krakau meist "
     "praktischer ist, wenn Ihr Hotel in Krakau liegt oder Sie Auschwitz mit Wieliczka oder der Innenstadt verbinden "
     "möchten. In beiden",
     "| Flughafen | Entfernung (Straße) | Fahrzeit ohne Stau | Wann sinnvoll |\n|---|---|---|---|\n"
     "| Krakau (KRK) | etwa 50–60 km | etwa 55 Min. | Sie übernachten in Krakau oder verbinden Auschwitz mit Wieliczka "
     "oder der Altstadt |\n"
     "| Kattowitz (KTW) | etwa 60–70 km | etwa 1 Std. | der Flug ist günstiger oder liegt zeitlich besser |\n\n"
     "In beiden"),
    ("post", _AUSCHWITZ, "body_pl",
     "Praktycznie wchodzą w grę dwa: Katowice-Pyrzowice i Kraków-Balice. Z Katowic bywa drogowo nieco bliżej, a Kraków "
     "jest zwykle lepszy, jeśli nocujesz w mieście.",
     "Kraków-Balice (KRK), ok. 50–60 km drogą. Katowice-Pyrzowice (KTW) leży nieco dalej, ok. 60–70 km."),
    ("post", _AUSCHWITZ, "body_en",
     "Katowice Airport and Krakow Airport are the two practical choices. Katowice can be slightly closer by road, while "
     "Krakow is usually better for hotels and city trips.",
     "Krakow Airport (KRK), about 50–60 km away by road. Katowice Airport (KTW) is slightly further, about 60–70 km."),
    ("post", _AUSCHWITZ, "body_de",
     "Die Flughäfen Katowice und Krakau sind die beiden praktischen Optionen. Katowice kann auf der Straße etwas näher "
     "sein, Krakau ist meist besser für Hotels und Stadtausflüge.",
     "Krakau (KRK), etwa 50–60 km entfernt. Der Flughafen Kattowitz (KTW) liegt mit etwa 60–70 km etwas weiter weg."),

    # People look for a ride TO Katowice Airport; the page only spoke of rides from it.
    ("route", "katowice-krakow", "h1_pl", "Lotnisko Katowice (Pyrzowice) - Kraków | Bus z lotniska Katowice do hotelu",
     "Transfer Kraków – lotnisko Katowice-Pyrzowice (w obie strony)"),
    ("route", "katowice-krakow", "h1_en", "Katowice Pyrzowice Airport to Krakow Transfer",
     "Krakow – Katowice-Pyrzowice Airport Transfer (Both Ways)"),
    ("route", "katowice-krakow", "h1_de", "Flughafentransfer Katowice-Pyrzowice nach Krakau",
     "Transfer Krakau – Flughafen Kattowitz-Pyrzowice (in beide Richtungen)"),
    ("route", "katowice-krakow", "seo_title_pl", "Transfer Pyrzowice – Kraków od {price} | Lotnisko Katowice",
     "Transfer Kraków – Pyrzowice i z lotniska od {price} | 24/7"),
    ("route", "katowice-krakow", "seo_title_en", "Katowice Airport to Krakow Transfer from {price} | 24/7",
     "Krakow – Katowice Airport Transfer from {price} | 24/7"),
    ("route", "katowice-krakow", "seo_title_de", "Transfer Flughafen Kattowitz – Krakau ab {price} | 24/7",
     "Transfer Krakau – Flughafen Kattowitz ab {price} | 24/7"),
    ("route", "katowice-krakow", "seo_description_pl",
     "Transfer z lotniska Katowice-Pyrzowice do Krakowa i na lotnisko. Ok. 1h30, stała cena od {price}, odbiór z "
     "terminala, śledzenie lotu 24/7, do 6 osób.",
     "Transport na lotnisko Pyrzowice z Krakowa i z powrotem. Ok. 1 h 30 min, stała cena od {price} za cały samochód "
     "do 6 osób, 24/7, bez dopłat nocnych."),
    ("route", "katowice-krakow", "seo_description_en",
     "Private transfer from Katowice Pyrzowice airport to Krakow and back. About 1h30, fixed price from {price}, "
     "terminal pickup, flight tracking 24/7.",
     "Private transfer from Krakow to Katowice Airport (KTW) and back. About 1 h 30 min, fixed price from {price} per "
     "van, up to 6 people, 24/7."),
    ("route", "katowice-krakow", "seo_description_de",
     "Privater Transfer vom Flughafen Kattowitz-Pyrzowice nach Krakau und zurück. Ca. 1,5 h, Festpreis ab {price}, "
     "Abholung am Terminal, bis 6 Personen.",
     "Privater Transfer von Krakau zum Flughafen Kattowitz (KTW) und zurück. Ca. 1 Std. 30 Min., Festpreis ab {price} "
     "pro Van, bis 6 Personen, 24/7."),
    ("route", "katowice-krakow", "body_pl", "## Transfer Pyrzowice - Kraków: cena i czas przejazdu",
     _PYRZOWICE_PL + "## Transfer Pyrzowice - Kraków: cena i czas przejazdu"),
    ("route", "katowice-krakow", "body_en", "## Katowice Airport to Krakow: price and travel time",
     _PYRZOWICE_EN + "## Katowice Airport to Krakow: price and travel time"),
    ("route", "katowice-krakow", "body_de", "## Transfer Pyrzowice – Krakau: Preis und Fahrzeit",
     _PYRZOWICE_DE + "## Transfer Pyrzowice – Krakau: Preis und Fahrzeit"),
    ("route", "katowice-krakow", "body_pl",
     "**Czy mogę pojechać z Krakowa na lotnisko Katowice-Pyrzowice?**\nTak, trasa działa w obie strony.",
     "**Czy mogę pojechać z Krakowa na lotnisko Katowice-Pyrzowice?**\nTak, trasa działa w obie strony. Odbieramy Cię "
     "spod adresu w Krakowie, a cena jest taka sama.\n\n"
     "**Ile wcześniej wyjechać z Krakowa na lotnisko Pyrzowice?**\nOk. 4 godziny przed wylotem w strefie Schengen i "
     "ok. 4,5 godziny przed lotem poza nią.\n\n"
     "**Czy to regularny bus Kraków–Pyrzowice?**\nNie, to prywatny przejazd. Rezerwujesz cały samochód na wybraną "
     "godzinę, a nie miejsce w autobusie."),
    ("route", "katowice-krakow", "body_en",
     "**Can I book Krakow to Katowice Airport too?**\nYes, the route works both ways.",
     "**Can I book Krakow to Katowice Airport too?**\nYes, the route works both ways. We pick you up at your address in "
     "Krakow and the price is the same.\n\n"
     "**How early should I leave Krakow for Katowice Airport?**\nAbout 4 hours before a Schengen flight and about 4.5 "
     "hours before a non-Schengen one.\n\n"
     "**Is this a scheduled Krakow–Katowice Airport bus?**\nNo, it's a private ride. You book the whole van for the "
     "time you choose, not a seat on a bus."),
    ("route", "katowice-krakow", "body_de",
     "**Kann ich von Krakau zum Flughafen Katowice-Pyrzowice fahren?**\nJa, die Strecke gilt in beide Richtungen.",
     "**Kann ich von Krakau zum Flughafen Katowice-Pyrzowice fahren?**\nJa, die Strecke gilt in beide Richtungen. Wir "
     "holen Sie an Ihrer Adresse in Krakau ab, der Preis ist derselbe.\n\n"
     "**Wie früh sollte ich in Krakau zum Flughafen Pyrzowice losfahren?**\nEtwa 4 Stunden vor einem Flug im "
     "Schengen-Raum und etwa 4,5 Stunden vor einem Flug außerhalb.\n\n"
     "**Ist das ein Linienbus Krakau–Pyrzowice?**\nNein, es ist eine private Fahrt. Sie buchen das ganze Fahrzeug für "
     "Ihre Wunschzeit, keinen Sitzplatz im Bus."),

    # Links to the ride to Balice; the homepage and balice-krakow already have them.
    ("route", "dworzec-balice", "body_pl",
     "To cena za auto, nie za osobę, bez dopłat nocnych, weekendowych i za standardowy bagaż.",
     "To cena za auto, nie za osobę, bez dopłat nocnych, weekendowych i za standardowy bagaż. Wyjeżdżasz spod domu albo "
     f"hotelu, a nie z dworca? Wybierz [transfer na lotnisko Balice]({TO_BALICE})."),
    ("route", "dworzec-balice", "body_en",
     "or another address where the driver can stop safely.",
     "or another address where the driver can stop safely. Leaving from home or a hotel instead? Choose the [transfer "
     f"to Krakow Airport]({TO_BALICE})."),
    ("route", "dworzec-balice", "body_de",
     "ohne Zuschläge für Nacht, Wochenende oder normales Gepäck.",
     "ohne Zuschläge für Nacht, Wochenende oder normales Gepäck. Sie starten zu Hause oder am Hotel statt am Bahnhof? "
     f"Dann passt der [Transfer zum Flughafen Krakau]({TO_BALICE})."),
    ("post", "ile-kosztuje-transfer-na-lotnisko-balice", "body_pl",
     "W transfer247 taki kurs na lotnisko Balice kosztuje od",
     f"W transfer247 [transfer na lotnisko Balice]({TO_BALICE}) kosztuje od"),
]
