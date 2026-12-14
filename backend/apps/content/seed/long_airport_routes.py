"""transfer247.pl: long-distance transfers from Kraków-Balice airport to
Warszawa, Wrocław and Rzeszów. Loaded by `manage.py add_long_airport_routes`.

No amounts in the texts: {price} is filled by the frontend from the route's
vehicle price (PLN on /pl, EUR on /en and /de)."""

AIRPORT = {"label": "Lotnisko Kraków-Balice", "lat": "50.0777", "lng": "19.7848"}

# Minutes the whole job blocks the driver's schedule: there and back plus an
# hour of slack (same rule as krakow-zakopane: ~2 h one way -> 300).
ROUTES = [
    {
        "slug": "balice-warszawa",
        "price": "1199", "price_eur": "285",
        "duration": "~3 h 45 min", "duration_minutes": 510,
        "dropoff": {"label": "Warszawa Centrum", "lat": "52.2297", "lng": "21.0122"},
        "name_pl": "Lotnisko Kraków-Balice – Warszawa",
        "name_en": "Krakow Airport – Warsaw",
        "h1_pl": "Transfer z lotniska Kraków-Balice do Warszawy",
        "h1_en": "Krakow Airport to Warsaw: Taxi & Private Transfer",
        "seo_title_pl": "Transfer Balice – Warszawa od {price} | Bus do 6 osób pod drzwi",
        "seo_description_pl": (
            "Prywatny transfer z lotniska Kraków-Balice do Warszawy: stała cena od {price} za cały bus do 6 osób, "
            "bagaż w cenie, odbiór z tablicą, dowóz pod wskazany adres. 24/7."
        ),
        "seo_title_en": "Krakow Airport to Warsaw Taxi from {price} | Private Van",
        "seo_description_en": (
            "Private transfer from Krakow Airport (KRK) to Warsaw: fixed price from {price} for the whole VW Multivan, "
            "up to 6 passengers with luggage, door to door, 24/7."
        ),
        "body_pl": """Przylatujesz do Krakowa, a jedziesz do Warszawy? Kierowca czeka w hali przylotów z tablicą z Twoim nazwiskiem, pomaga z bagażem i zawozi Was prosto pod wskazany adres w Warszawie: dom, hotel, biuro. Jedziecie Volkswagenem Multivanem, cena od {price} jest za cały samochód do 6 osób, a nie za osobę.

## Ile kosztuje transfer z Balic do Warszawy?

Stała cena od {price} za cały bus, ustalona przy rezerwacji. Bez taksometru, bez dopłaty nocnej, bez dopłaty za bagaż i opóźniony lot. Przy 5–6 osobach to tyle co bilety na Pendolino dla wszystkich plus pociąg na lotnisko i taksówka w Warszawie, a często mniej.

## Ile trwa przejazd?

Trasa ma ok. 300 km i prowadzi drogą ekspresową S7. Przejazd trwa zwykle 3,5–4 godziny, zależnie od ruchu przy wjeździe do Warszawy. Liczymy od drzwi lotniska do Twoich drzwi.

## Transfer czy pociąg do Warszawy?

Pendolino z Krakowa jedzie ok. 2,5 godziny, ale to tylko część podróży. Z lotniska trzeba dojechać na Kraków Główny (pociąg ok. 18 minut plus czekanie), przesiąść się z walizkami, a w Warszawie złapać taksówkę z dworca. Realnie wychodzi 4–4,5 godziny i trzy przesiadki.

| | Prywatny transfer | Pociąg |
|---|---|---|
| Cena | od {price} za cały bus do 6 osób | bilet za każdą osobę + pociąg na lotnisko + taksówka w Warszawie |
| Od drzwi do drzwi | tak | nie: lotnisko → Kraków Główny → Warszawa Centralna → taksówka |
| Bagaż | walizki dla 6 osób, wózek, narty | sam nosisz walizki przez peron i wagon |
| Przesiadki | zero | 2–3 |
| Godzina wyjazdu | kiedy wylądujesz, także w nocy | według rozkładu |

Pociąg wygrywa, gdy podróżujesz sam z plecakiem. Transfer wygrywa, gdy macie więcej niż jedną walizkę na osobę, jedziecie z dziećmi albo lądujecie późnym wieczorem.

## Jak wygląda odbiór na lotnisku

Śledzimy numer lotu, więc opóźnienie nie jest problemem. Kierowca czeka w hali przylotów z tablicą, pomaga z bagażem i prowadzi do auta. Foteliki dla dzieci przygotujemy na życzenie, wystarczy podać wiek dzieci przy rezerwacji. Po drodze możemy zrobić krótki postój na kawę lub toaletę.

## Rezerwacja i płatność

Zarezerwuj online w formularzu powyżej. Po potwierdzeniu przez dyspozytora płacisz zaliczkę kartą lub BLIK-iem, resztę kierowcy kartą lub gotówką.

## Najczęściej zadawane pytania

**Ile kosztuje transfer z lotniska Kraków-Balice do Warszawy?**
Od {price} za cały samochód (VW Multivan) dla maksymalnie 6 osób z bagażem. Cena jest stała i ustalona przy rezerwacji.

**Ile trwa przejazd z Balic do Warszawy?**
Zwykle 3,5–4 godziny (ok. 300 km drogą S7), od lotniska do wskazanego adresu w Warszawie.

**Czy transfer opłaca się bardziej niż pociąg?**
Dla 1 osoby z plecakiem pociąg jest tańszy. Dla grupy 5–6 osób z walizkami koszt jest podobny, a jedziecie bez przesiadek prosto pod drzwi.

**Czy zmieszczą się nasze bagaże?**
Tak. Multivan mieści 6 osób z dużymi walizkami, a także wózek dziecięcy lub narty.

**Co jeśli mój lot się spóźni?**
Śledzimy lot i dostosowujemy godzinę odbioru. Za opóźnienie nie dopłacasz.

**Czy można zamówić kurs w drugą stronę, z Warszawy na lotnisko Balice?**
Tak, odbierzemy Was spod domu w Warszawie i zawieziemy na lotnisko w Krakowie w tej samej cenie.

**Czy jeździcie w nocy?**
Tak, 24/7, bez dopłaty nocnej.

**Czy macie foteliki dla dzieci?**
Tak, bez dodatkowej opłaty. Podaj liczbę i wiek dzieci przy rezerwacji.
""",
        "body_en": """Landing at Krakow Airport (KRK) but heading to Warsaw? Your driver waits in the arrivals hall with a name sign, helps with your luggage and drives you straight to your address in Warsaw: home, hotel or office. You travel in a spacious VW Multivan, and the price from {price} is for the whole vehicle for up to 6 passengers, not per person.

## How much is a taxi from Krakow Airport to Warsaw?

A fixed price from {price} for the whole van, agreed when you book. No meter, no night surcharge, no extra charge for luggage or a delayed flight. For 5–6 people it costs about the same as fast-train tickets for everyone plus the airport train and a taxi in Warsaw, often less.

## How long does it take?

The route is about 300 km, mostly on the S7 expressway. The drive usually takes 3.5–4 hours door to door, depending on traffic into Warsaw.

## Private transfer or train to Warsaw?

The fast train from Krakow to Warsaw takes about 2.5 hours, but that is only part of the trip. You first take the airport train to Kraków Główny (about 18 minutes plus waiting), change trains with your suitcases, then find a taxi from Warszawa Centralna. In practice that is 4–4.5 hours and up to three changes.

| | Private transfer | Train |
|---|---|---|
| Price | from {price} per van, up to 6 people | a ticket per person + airport train + taxi in Warsaw |
| Door to door | yes | no: airport → Kraków Główny → Warszawa Centralna → taxi |
| Luggage | room for 6 people with suitcases, pushchair, skis | you carry it on and off every train |
| Changes | none | 2–3 |
| Departure | when you land, also late at night | fixed timetable |

The train is the better choice if you travel alone with a backpack. A private transfer makes sense if you have more than one suitcase each, travel with children or land late in the evening.

## How the airport pickup works

We track your flight, so a delay is not a problem. Your driver waits in the arrivals hall with your name on a sign and walks you to the car. Child seats are available on request. We can make a short stop on the way for coffee or a restroom.

## Booking and payment

Book online with the form above. Once the dispatcher confirms, you pay a deposit by card, and the rest to the driver by card or cash.

## FAQ

**How much is a taxi from Krakow Airport to Warsaw?**
A private transfer costs from {price} for the whole VW Multivan for up to 6 passengers with luggage. The price is fixed when you book.

**How long is the drive from Krakow Airport to Warsaw?**
Usually 3.5–4 hours (about 300 km on the S7 expressway), from the airport to your address in Warsaw.

**Is a private transfer better than the train?**
For one person with light luggage the train is cheaper. For a group of 5–6 with suitcases the cost is similar, and you go door to door with no changes.

**Will all our luggage fit?**
Yes. The Multivan takes 6 passengers with large suitcases, plus a pushchair or skis.

**What if my flight is delayed?**
We track your flight and adjust the pickup time. You do not pay extra for a delay.

**Can I book the other way, from Warsaw to Krakow Airport?**
Yes. We pick you up at your door in Warsaw and drive you to Krakow Airport for the same price.

**Do you drive at night?**
Yes, 24/7, with no night surcharge.

**Do you provide child seats?**
Yes, free of charge. Add the number and age of the children when booking.
""",
    },
    {
        "slug": "balice-wroclaw",
        "price": "1099", "price_eur": "259",
        "duration": "~3 h", "duration_minutes": 420,
        "dropoff": {"label": "Wrocław Rynek", "lat": "51.1100", "lng": "17.0320"},
        "name_pl": "Lotnisko Kraków-Balice – Wrocław",
        "name_en": "Krakow Airport – Wroclaw",
        "h1_pl": "Transfer z lotniska Kraków-Balice do Wrocławia",
        "h1_en": "Krakow Airport to Wroclaw: Taxi & Private Transfer",
        "seo_title_pl": "Transfer Balice – Wrocław od {price} | Bus do 6 osób pod drzwi",
        "seo_description_pl": (
            "Prywatny transfer z lotniska Kraków-Balice do Wrocławia autostradą A4: stała cena od {price} za cały bus "
            "do 6 osób z bagażem, odbiór z tablicą, dowóz pod adres. 24/7."
        ),
        "seo_title_en": "Krakow Airport to Wroclaw Taxi from {price} | Private Van",
        "seo_description_en": (
            "Private transfer from Krakow Airport (KRK) to Wroclaw on the A4 motorway: fixed price from {price} for the "
            "whole VW Multivan, up to 6 passengers with luggage, 24/7."
        ),
        "body_pl": """Tańszy lub wygodniejszy lot trafił się do Krakowa, a mieszkasz we Wrocławiu? Kierowca czeka w hali przylotów z tablicą z Twoim nazwiskiem i zawozi Was autostradą A4 prosto pod wskazany adres we Wrocławiu. Jedziecie Volkswagenem Multivanem, cena od {price} jest za cały samochód do 6 osób.

## Ile kosztuje transfer z Balic do Wrocławia?

Stała cena od {price} za cały bus, ustalona przy rezerwacji. Bez taksometru, bez dopłaty nocnej, bez dopłaty za bagaż i opóźniony lot.

## Ile trwa przejazd?

Trasa ma ok. 260 km i prawie w całości prowadzi autostradą A4 przez Katowice i Opole. Przejazd trwa zwykle ok. 3 godzin.

## Transfer czy pociąg do Wrocławia?

Pociąg Intercity z Krakowa do Wrocławia jedzie ok. 3 godzin, ale najpierw trzeba dojechać z lotniska na Kraków Główny (ok. 18 minut plus czekanie na pociąg i przesiadka), a we Wrocławiu dojechać z dworca do domu. Realnie wychodzi 4–4,5 godziny z walizkami w ręku. Transferem jedziecie ok. 3 godzin bez przesiadek, spod lotniska pod drzwi.

| | Prywatny transfer | Pociąg |
|---|---|---|
| Cena | od {price} za cały bus do 6 osób | bilet za każdą osobę + pociąg na lotnisko + taksówka |
| Czas od drzwi do drzwi | ok. 3 h | ok. 4–4,5 h |
| Bagaż | walizki dla 6 osób, wózek, rowery na zapytanie | sam nosisz walizki |
| Przesiadki | zero | 2–3 |
| Godzina wyjazdu | kiedy wylądujesz | według rozkładu |

Dla jednej osoby z małym bagażem pociąg jest tańszy. Transfer opłaca się rodzinom i grupom z walizkami, po późnym przylocie albo gdy liczy się czas.

## Odbiór na lotnisku, postój i foteliki

Śledzimy numer lotu i czekamy w hali przylotów z tablicą. Po drodze możemy zrobić krótki postój na kawę lub toaletę. Foteliki dla dzieci przygotujemy na życzenie.

## Rezerwacja i płatność

Zarezerwuj online w formularzu powyżej. Po potwierdzeniu płacisz zaliczkę kartą lub BLIK-iem, resztę kierowcy kartą lub gotówką.

## Najczęściej zadawane pytania

**Ile kosztuje transfer z lotniska Kraków-Balice do Wrocławia?**
Od {price} za cały samochód (VW Multivan) dla maksymalnie 6 osób z bagażem. Cena jest stała i ustalona przy rezerwacji.

**Ile trwa przejazd z Balic do Wrocławia?**
Zwykle ok. 3 godzin (ok. 260 km autostradą A4), od lotniska pod wskazany adres.

**Czy opłaty za autostradę są w cenie?**
Tak, cena obejmuje paliwo i opłaty drogowe.

**Czy transfer opłaca się bardziej niż pociąg?**
Dla 1 osoby z plecakiem pociąg jest tańszy. Dla rodziny lub grupy z walizkami transfer jest szybszy o ok. godzinę, bez przesiadek i noszenia bagażu.

**Co jeśli mój lot się spóźni?**
Śledzimy lot i dostosowujemy godzinę odbioru. Za opóźnienie nie dopłacasz.

**Czy można zamówić kurs z Wrocławia na lotnisko Balice?**
Tak, odbierzemy Was spod domu we Wrocławiu i zawieziemy na lotnisko w Krakowie w tej samej cenie.

**Czy jeździcie w nocy?**
Tak, 24/7, bez dopłaty nocnej.

**Czy macie foteliki dla dzieci?**
Tak, bez dodatkowej opłaty. Podaj liczbę i wiek dzieci przy rezerwacji.
""",
        "body_en": """Found a better flight to Krakow but going to Wroclaw? Your driver waits in the arrivals hall with a name sign and takes you along the A4 motorway straight to your address in Wroclaw. You travel in a VW Multivan, and the price from {price} is for the whole vehicle for up to 6 passengers.

## How much is a taxi from Krakow Airport to Wroclaw?

A fixed price from {price} for the whole van, agreed when you book. No meter, no night surcharge, no extra charge for luggage or a delayed flight.

## How long does it take?

The route is about 260 km, almost all on the A4 motorway via Katowice and Opole. The drive usually takes about 3 hours.

## Private transfer or train to Wroclaw?

The Intercity train from Krakow to Wroclaw takes about 3 hours, but first you need the airport train to Kraków Główny (about 18 minutes plus waiting and a change), and in Wroclaw a taxi from the station. Door to door that is 4–4.5 hours carrying your suitcases. A private transfer takes about 3 hours, with no changes.

| | Private transfer | Train |
|---|---|---|
| Price | from {price} per van, up to 6 people | a ticket per person + airport train + taxi |
| Door to door | about 3 h | about 4–4.5 h |
| Luggage | room for 6 people with suitcases | you carry it yourself |
| Changes | none | 2–3 |
| Departure | when you land | fixed timetable |

For one person with light luggage the train is cheaper. The transfer is worth it for families and groups with suitcases, after a late arrival, or when time matters.

## Pickup, stops and child seats

We track your flight and wait in the arrivals hall with a name sign. We can stop on the way for coffee or a restroom. Child seats are available on request.

## Booking and payment

Book online with the form above. Once confirmed, you pay a deposit by card, and the rest to the driver by card or cash.

## FAQ

**How much is a taxi from Krakow Airport to Wroclaw?**
A private transfer costs from {price} for the whole VW Multivan for up to 6 passengers with luggage. The price is fixed when you book.

**How long is the drive from Krakow Airport to Wroclaw?**
Usually about 3 hours (about 260 km on the A4 motorway), from the airport to your address.

**Are motorway tolls included?**
Yes, the price includes fuel and road tolls.

**Is a private transfer better than the train?**
For one person with a backpack the train is cheaper. For a family or group with suitcases the transfer is about an hour faster, with no changes and no carrying luggage.

**What if my flight is delayed?**
We track your flight and adjust the pickup time. You do not pay extra for a delay.

**Can I book the other way, from Wroclaw to Krakow Airport?**
Yes. We pick you up at your door in Wroclaw and drive you to Krakow Airport for the same price.

**Do you drive at night?**
Yes, 24/7, with no night surcharge.

**Do you provide child seats?**
Yes, free of charge. Add the number and age of the children when booking.
""",
    },
    {
        "slug": "balice-rzeszow",
        "price": "999", "price_eur": "239",
        "duration": "~2 h", "duration_minutes": 300,
        "dropoff": {"label": "Rzeszów Rynek", "lat": "50.0375", "lng": "22.0049"},
        "name_pl": "Lotnisko Kraków-Balice – Rzeszów",
        "name_en": "Krakow Airport – Rzeszow",
        "h1_pl": "Transfer z lotniska Kraków-Balice do Rzeszowa",
        "h1_en": "Krakow Airport to Rzeszow: Taxi & Private Transfer",
        "seo_title_pl": "Transfer Balice – Rzeszów od {price} | Bus do 6 osób pod drzwi",
        "seo_description_pl": (
            "Prywatny transfer z lotniska Kraków-Balice do Rzeszowa i okolic: stała cena od {price} za cały bus do "
            "6 osób z bagażem, odbiór z tablicą, dowóz pod adres. 24/7."
        ),
        "seo_title_en": "Krakow Airport to Rzeszow Taxi from {price} | Private Van",
        "seo_description_en": (
            "Private transfer from Krakow Airport (KRK) to Rzeszow and the Podkarpacie region: fixed price from {price} "
            "for the whole VW Multivan, up to 6 passengers with luggage, 24/7."
        ),
        "body_pl": """Z Krakowa jest dużo więcej lotów niż z Rzeszowa, więc wiele osób z Podkarpacia ląduje w Balicach. Kierowca czeka w hali przylotów z tablicą z Twoim nazwiskiem i zawozi Was autostradą A4 prosto pod dom w Rzeszowie lub okolicy. Jedziecie Volkswagenem Multivanem, cena od {price} jest za cały samochód do 6 osób.

## Ile kosztuje transfer z Balic do Rzeszowa?

Stała cena od {price} za cały bus, ustalona przy rezerwacji. Bez taksometru, bez dopłaty nocnej, bez dopłaty za bagaż i opóźniony lot. Dowieziemy też do miejscowości wokół Rzeszowa, wystarczy wpisać adres w formularzu.

## Ile trwa przejazd?

Trasa ma ok. 180 km, prawie w całości autostradą A4 przez Tarnów. Przejazd trwa zwykle ok. 2 godzin.

## Transfer czy pociąg do Rzeszowa?

Pociąg z Krakowa do Rzeszowa jest szybki i tani, ale startuje z Krakowa Głównego. Z lotniska trzeba tam najpierw dojechać (ok. 18 minut plus czekanie), przesiąść się z bagażem, a w Rzeszowie dojechać z dworca do domu. Z walizkami i dziećmi to zwykle ok. 3 godziny i kilka przesiadek. Transferem jedziecie ok. 2 godzin spod lotniska pod same drzwi, także po późnym przylocie, kiedy pociągów już nie ma.

| | Prywatny transfer | Pociąg |
|---|---|---|
| Cena | od {price} za cały bus do 6 osób | bilet za każdą osobę + pociąg na lotnisko + taksówka |
| Czas od drzwi do drzwi | ok. 2 h | ok. 2,5–3 h |
| Bagaż | walizki dla 6 osób, wózek | sam nosisz walizki |
| Dojazd pod dom poza Rzeszowem | tak | nie |
| Późny przylot | tak, 24/7 | zależnie od rozkładu |

Jeśli lecisz sam z plecakiem i lądujesz w dzień, pociąg wystarczy. Transfer wybierają rodziny wracające z wakacji, grupy z dużym bagażem i osoby mieszkające poza miastem.

## Odbiór na lotnisku i foteliki

Śledzimy numer lotu i czekamy w hali przylotów z tablicą. Foteliki dla dzieci przygotujemy na życzenie.

## Rezerwacja i płatność

Zarezerwuj online w formularzu powyżej. Po potwierdzeniu płacisz zaliczkę kartą lub BLIK-iem, resztę kierowcy kartą lub gotówką.

## Najczęściej zadawane pytania

**Ile kosztuje transfer z lotniska Kraków-Balice do Rzeszowa?**
Od {price} za cały samochód (VW Multivan) dla maksymalnie 6 osób z bagażem. Cena jest stała i ustalona przy rezerwacji.

**Ile trwa przejazd z Balic do Rzeszowa?**
Zwykle ok. 2 godzin (ok. 180 km autostradą A4), od lotniska pod wskazany adres.

**Czy dowozicie do miejscowości wokół Rzeszowa?**
Tak. Wpisz dokładny adres w formularzu, a cenę potwierdzimy przy rezerwacji.

**Czy transfer opłaca się bardziej niż pociąg?**
Dla 1 osoby z plecakiem pociąg jest tańszy. Dla rodziny lub grupy z walizkami transfer jest szybszy, bez przesiadek, i dowozi pod same drzwi, także w nocy.

**Co jeśli mój lot się spóźni?**
Śledzimy lot i dostosowujemy godzinę odbioru. Za opóźnienie nie dopłacasz.

**Czy można zamówić kurs z Rzeszowa na lotnisko Balice?**
Tak, odbierzemy Was spod domu i zawieziemy na lotnisko w Krakowie w tej samej cenie.

**Czy jeździcie w nocy?**
Tak, 24/7, bez dopłaty nocnej.

**Czy macie foteliki dla dzieci?**
Tak, bez dodatkowej opłaty. Podaj liczbę i wiek dzieci przy rezerwacji.
""",
        "body_en": """Krakow Airport has many more flights than Rzeszow, so many travellers to south-eastern Poland land in Balice. Your driver waits in the arrivals hall with a name sign and takes you along the A4 motorway straight to your door in Rzeszow or a nearby town. You travel in a VW Multivan, and the price from {price} is for the whole vehicle for up to 6 passengers.

## How much is a taxi from Krakow Airport to Rzeszow?

A fixed price from {price} for the whole van, agreed when you book. No meter, no night surcharge, no extra charge for luggage or a delayed flight. We also drive to towns around Rzeszow: just enter the address in the booking form.

## How long does it take?

The route is about 180 km, almost all on the A4 motorway via Tarnów. The drive usually takes about 2 hours.

## Private transfer or train to Rzeszow?

The train from Krakow to Rzeszow is fast and cheap, but it leaves from Kraków Główny. You first need the airport train there (about 18 minutes plus waiting), then change with your luggage, and in Rzeszow get from the station to your door. With suitcases and children that is usually about 3 hours. A private transfer takes about 2 hours, door to door, even after a late arrival when the trains have stopped.

| | Private transfer | Train |
|---|---|---|
| Price | from {price} per van, up to 6 people | a ticket per person + airport train + taxi |
| Door to door | about 2 h | about 2.5–3 h |
| Luggage | room for 6 people with suitcases | you carry it yourself |
| Towns outside Rzeszow | yes | no |
| Late arrival | yes, 24/7 | depends on timetable |

If you travel alone with a backpack and land during the day, the train is fine. Families coming home from holiday, groups with lots of luggage and people living outside the city usually choose the transfer.

## Pickup and child seats

We track your flight and wait in the arrivals hall with a name sign. Child seats are available on request.

## Booking and payment

Book online with the form above. Once confirmed, you pay a deposit by card, and the rest to the driver by card or cash.

## FAQ

**How much is a taxi from Krakow Airport to Rzeszow?**
A private transfer costs from {price} for the whole VW Multivan for up to 6 passengers with luggage. The price is fixed when you book.

**How long is the drive from Krakow Airport to Rzeszow?**
Usually about 2 hours (about 180 km on the A4 motorway), from the airport to your address.

**Do you drive to towns around Rzeszow?**
Yes. Enter the exact address in the booking form and we confirm the price when you book.

**Is a private transfer better than the train?**
For one person with a backpack the train is cheaper. For a family or group with suitcases the transfer is faster, with no changes, and takes you to your door, also at night.

**What if my flight is delayed?**
We track your flight and adjust the pickup time. You do not pay extra for a delay.

**Can I book the other way, from Rzeszow to Krakow Airport?**
Yes. We pick you up at your door and drive you to Krakow Airport for the same price.

**Do you drive at night?**
Yes, 24/7, with no night surcharge.

**Do you provide child seats?**
Yes, free of charge. Add the number and age of the children when booking.
""",
    },
]

# --- internal links added to existing routes ------------------------------------

MARKER = "](/transfery-lotniskowe/balice-warszawa)"

LIST_EN = """- [Krakow Airport to Warsaw](/transfery-lotniskowe/balice-warszawa)
- [Krakow Airport to Wroclaw](/transfery-lotniskowe/balice-wroclaw)
- [Krakow Airport to Rzeszow](/transfery-lotniskowe/balice-rzeszow)"""

LIST_PL = """- [Transfer z lotniska Balice do Warszawy](/transfery-lotniskowe/balice-warszawa)
- [Transfer z lotniska Balice do Wrocławia](/transfery-lotniskowe/balice-wroclaw)
- [Transfer z lotniska Balice do Rzeszowa](/transfery-lotniskowe/balice-rzeszow)"""

# balice-krakow PL has no route list: a new section, mirroring the EN one.
SECTION_PL = """## Popularne trasy z lotniska Balice

- [Transfer z lotniska Balice do Zakopanego](/transfery-lotniskowe/balice-zakopane) — ok. 2 godzin, od {price:route:balice-zakopane}
- [Transfer lotnisko Balice – lotnisko Katowice](/transfery-lotniskowe/balice-katowice) — od {price:route:balice-katowice}
- [Wycieczka do Kopalni Soli w Wieliczce z Krakowa](/wycieczki/wieliczka-transfer247)
- [Wycieczka do Auschwitz-Birkenau z Krakowa](/wycieczki/auschwitz-birkenau-transfer247)
- [Transfer Kraków – Energylandia](/transfery/dworzec-energylandia) — od {price:route:dworzec-energylandia}
""" + LIST_PL

TO_AIRPORT_PL = (
    "Jedziesz na lotnisko z Warszawy, Wrocławia albo Rzeszowa? Zabierzemy Cię spod domu, zobacz "
    "[transfer Warszawa – Balice](/transfery-lotniskowe/balice-warszawa)."
)
TO_AIRPORT_EN = (
    "Flying out of Krakow from Warsaw, Wroclaw or Rzeszow? We pick you up at your door, see "
    "[Warsaw to Krakow Airport](/transfery-lotniskowe/balice-warszawa)."
)

FAQ_HEADINGS = ("## Najczęściej zadawane pytania", "## FAQ", "## Frequently asked questions")

# (slug, field, where): "section" = append to the section whose heading starts
# with one of `headings` (after its list, if it has one); "before_faq" = new
# block right before the FAQ heading (end of the text when there is none).
LINK_EDITS = [
    ("balice-krakow", "body_en", {"headings": ("## Popular routes from Krakow Airport",), "block": LIST_EN}),
    ("balice-krakow", "body_pl", {"headings": ("## Popularne trasy",), "block": LIST_PL, "else_before_faq": SECTION_PL}),
    ("balice-zakopane", "body_en", {"headings": ("## Other routes from Krakow Airport",), "block": LIST_EN}),
    ("balice-zakopane", "body_pl", {"headings": ("## Inne kierunki z lotniska Balice",), "block": LIST_PL}),
    ("transfer-na-lotnisko-balice", "body_pl", {"before_faq": TO_AIRPORT_PL}),
    ("transfer-na-lotnisko-balice", "body_en", {"before_faq": TO_AIRPORT_EN}),
]


# --- German ----------------------------------------------------------------------

DE = {
    "balice-warszawa": {
        "name_de": "Flughafen Krakau-Balice – Warschau",
        "h1_de": "Transfer vom Flughafen Krakau nach Warschau: Taxi & Privattransfer",
        "seo_title_de": "Transfer Flughafen Krakau – Warschau ab {price} | Privat-Van",
        "seo_description_de": (
            "Privattransfer vom Flughafen Krakau (KRK) nach Warschau: Festpreis ab {price} für den ganzen VW Multivan, "
            "bis 6 Personen mit Gepäck, von Tür zu Tür, 24/7."
        ),
        "body_de": """Sie landen in Krakau, wollen aber nach Warschau? Ihr Fahrer wartet in der Ankunftshalle mit einem Namensschild, hilft mit dem Gepäck und bringt Sie direkt zu Ihrer Adresse in Warschau: nach Hause, ins Hotel oder ins Büro. Sie fahren in einem geräumigen VW Multivan, und der Preis ab {price} gilt für das ganze Fahrzeug mit bis zu 6 Personen, nicht pro Person.

## Was kostet ein Taxi vom Flughafen Krakau nach Warschau?

Ein Festpreis ab {price} für den ganzen Van, vereinbart bei der Buchung. Kein Taxameter, kein Nachtzuschlag, kein Aufpreis für Gepäck oder einen verspäteten Flug. Für 5–6 Personen kostet es etwa so viel wie Schnellzugtickets für alle plus Flughafenzug und Taxi in Warschau, oft weniger.

## Wie lange dauert die Fahrt?

Die Strecke ist rund 300 km lang und führt größtenteils über die Schnellstraße S7. Die Fahrt dauert meist 3,5–4 Stunden von Tür zu Tür, je nach Verkehr bei der Einfahrt nach Warschau.

## Privattransfer oder Zug nach Warschau?

Der Schnellzug von Krakau nach Warschau braucht etwa 2,5 Stunden, aber das ist nur ein Teil der Reise. Zuerst fahren Sie mit dem Flughafenzug nach Kraków Główny (etwa 18 Minuten plus Wartezeit), steigen mit Ihren Koffern um und suchen dann am Bahnhof Warszawa Centralna ein Taxi. In der Praxis sind das 4–4,5 Stunden und bis zu drei Umstiege.

| | Privattransfer | Zug |
|---|---|---|
| Preis | ab {price} pro Van, bis 6 Personen | ein Ticket pro Person + Flughafenzug + Taxi in Warschau |
| Von Tür zu Tür | ja | nein: Flughafen → Kraków Główny → Warszawa Centralna → Taxi |
| Gepäck | Platz für 6 Personen mit Koffern, Kinderwagen, Ski | Sie tragen es in jeden Zug und wieder heraus |
| Umstiege | keine | 2–3 |
| Abfahrt | wenn Sie landen, auch spät nachts | nach Fahrplan |

Der Zug ist die bessere Wahl, wenn Sie allein mit Rucksack reisen. Ein Privattransfer lohnt sich, wenn Sie mehr als einen Koffer pro Person haben, mit Kindern reisen oder spät am Abend landen.

## So läuft die Abholung am Flughafen

Wir verfolgen Ihren Flug, eine Verspätung ist also kein Problem. Ihr Fahrer wartet in der Ankunftshalle mit Ihrem Namen auf einem Schild und begleitet Sie zum Auto. Kindersitze auf Anfrage. Unterwegs können wir kurz für einen Kaffee oder eine Toilettenpause anhalten.

## Buchung und Bezahlung

Buchen Sie online über das Formular oben. Nach der Bestätigung durch den Disponenten zahlen Sie eine Anzahlung mit Karte, den Rest beim Fahrer mit Karte oder bar.

## Häufig gestellte Fragen

**Was kostet ein Taxi vom Flughafen Krakau nach Warschau?**
Ein Privattransfer kostet ab {price} für den ganzen VW Multivan mit bis zu 6 Personen und Gepäck. Der Preis wird bei der Buchung festgelegt.

**Wie lange dauert die Fahrt vom Flughafen Krakau nach Warschau?**
Meist 3,5–4 Stunden (rund 300 km über die Schnellstraße S7), vom Flughafen bis zu Ihrer Adresse in Warschau.

**Ist ein Privattransfer besser als der Zug?**
Für eine Person mit leichtem Gepäck ist der Zug günstiger. Für eine Gruppe von 5–6 Personen mit Koffern sind die Kosten ähnlich, und Sie fahren ohne Umstieg von Tür zu Tür.

**Passt unser ganzes Gepäck hinein?**
Ja. Der Multivan bietet Platz für 6 Personen mit großen Koffern, dazu einen Kinderwagen oder Ski.

**Was passiert, wenn mein Flug Verspätung hat?**
Wir verfolgen Ihren Flug und passen die Abholzeit an. Für eine Verspätung zahlen Sie nichts extra.

**Kann ich auch in die andere Richtung buchen, von Warschau zum Flughafen Krakau?**
Ja. Wir holen Sie an Ihrer Haustür in Warschau ab und bringen Sie zum gleichen Preis zum Flughafen Krakau.

**Fahren Sie auch nachts?**
Ja, rund um die Uhr, ohne Nachtzuschlag.

**Haben Sie Kindersitze?**
Ja, kostenlos. Geben Sie bei der Buchung die Anzahl und das Alter der Kinder an.
""",
    },
    "balice-wroclaw": {
        "name_de": "Flughafen Krakau-Balice – Breslau",
        "h1_de": "Transfer vom Flughafen Krakau nach Breslau (Wrocław): Taxi & Privattransfer",
        "seo_title_de": "Transfer Flughafen Krakau – Breslau ab {price} | Privat-Van",
        "seo_description_de": (
            "Privattransfer vom Flughafen Krakau (KRK) nach Breslau (Wrocław) über die A4: Festpreis ab {price} für den "
            "ganzen VW Multivan, bis 6 Personen mit Gepäck, 24/7."
        ),
        "body_de": """Einen besseren Flug nach Krakau gefunden, aber unterwegs nach Breslau (Wrocław)? Ihr Fahrer wartet in der Ankunftshalle mit einem Namensschild und bringt Sie über die Autobahn A4 direkt zu Ihrer Adresse in Breslau. Sie fahren in einem VW Multivan, und der Preis ab {price} gilt für das ganze Fahrzeug mit bis zu 6 Personen.

## Was kostet ein Taxi vom Flughafen Krakau nach Breslau?

Ein Festpreis ab {price} für den ganzen Van, vereinbart bei der Buchung. Kein Taxameter, kein Nachtzuschlag, kein Aufpreis für Gepäck oder einen verspäteten Flug.

## Wie lange dauert die Fahrt?

Die Strecke ist rund 260 km lang und führt fast vollständig über die Autobahn A4 via Kattowitz und Oppeln. Die Fahrt dauert meist etwa 3 Stunden.

## Privattransfer oder Zug nach Breslau?

Der Intercity von Krakau nach Breslau braucht etwa 3 Stunden, aber zuerst müssen Sie mit dem Flughafenzug nach Kraków Główny (etwa 18 Minuten plus Wartezeit und Umstieg) und in Breslau vom Bahnhof mit dem Taxi weiter. Von Tür zu Tür sind das 4–4,5 Stunden mit Koffern in der Hand. Ein Privattransfer dauert etwa 3 Stunden, ohne Umstieg.

| | Privattransfer | Zug |
|---|---|---|
| Preis | ab {price} pro Van, bis 6 Personen | ein Ticket pro Person + Flughafenzug + Taxi |
| Von Tür zu Tür | etwa 3 Std. | etwa 4–4,5 Std. |
| Gepäck | Platz für 6 Personen mit Koffern | Sie tragen es selbst |
| Umstiege | keine | 2–3 |
| Abfahrt | wenn Sie landen | nach Fahrplan |

Für eine Person mit leichtem Gepäck ist der Zug günstiger. Der Transfer lohnt sich für Familien und Gruppen mit Koffern, nach einer späten Landung oder wenn die Zeit drängt.

## Abholung, Pausen und Kindersitze

Wir verfolgen Ihren Flug und warten in der Ankunftshalle mit einem Namensschild. Unterwegs können wir für einen Kaffee oder eine Toilettenpause anhalten. Kindersitze auf Anfrage.

## Buchung und Bezahlung

Buchen Sie online über das Formular oben. Nach der Bestätigung zahlen Sie eine Anzahlung mit Karte, den Rest beim Fahrer mit Karte oder bar.

## Häufig gestellte Fragen

**Was kostet ein Taxi vom Flughafen Krakau nach Breslau?**
Ein Privattransfer kostet ab {price} für den ganzen VW Multivan mit bis zu 6 Personen und Gepäck. Der Preis wird bei der Buchung festgelegt.

**Wie lange dauert die Fahrt vom Flughafen Krakau nach Breslau?**
Meist etwa 3 Stunden (rund 260 km über die Autobahn A4), vom Flughafen bis zu Ihrer Adresse.

**Ist die Autobahnmaut im Preis enthalten?**
Ja, der Preis umfasst Kraftstoff und Mautgebühren.

**Ist ein Privattransfer besser als der Zug?**
Für eine Person mit Rucksack ist der Zug günstiger. Für eine Familie oder Gruppe mit Koffern ist der Transfer etwa eine Stunde schneller, ohne Umstieg und ohne Gepäckschleppen.

**Was passiert, wenn mein Flug Verspätung hat?**
Wir verfolgen Ihren Flug und passen die Abholzeit an. Für eine Verspätung zahlen Sie nichts extra.

**Kann ich auch in die andere Richtung buchen, von Breslau zum Flughafen Krakau?**
Ja. Wir holen Sie an Ihrer Haustür in Breslau ab und bringen Sie zum gleichen Preis zum Flughafen Krakau.

**Fahren Sie auch nachts?**
Ja, rund um die Uhr, ohne Nachtzuschlag.

**Haben Sie Kindersitze?**
Ja, kostenlos. Geben Sie bei der Buchung die Anzahl und das Alter der Kinder an.
""",
    },
    "balice-rzeszow": {
        "name_de": "Flughafen Krakau-Balice – Rzeszów",
        "h1_de": "Transfer vom Flughafen Krakau nach Rzeszów: Taxi & Privattransfer",
        "seo_title_de": "Transfer Flughafen Krakau – Rzeszów ab {price} | Privat-Van",
        "seo_description_de": (
            "Privattransfer vom Flughafen Krakau (KRK) nach Rzeszów und ins Karpatenvorland: Festpreis ab {price} für den "
            "ganzen VW Multivan, bis 6 Personen mit Gepäck, 24/7."
        ),
        "body_de": """Der Flughafen Krakau hat viel mehr Flüge als Rzeszów, deshalb landen viele Reisende nach Südostpolen in Balice. Ihr Fahrer wartet in der Ankunftshalle mit einem Namensschild und bringt Sie über die Autobahn A4 direkt zu Ihrer Haustür in Rzeszów oder einem Ort in der Nähe. Sie fahren in einem VW Multivan, und der Preis ab {price} gilt für das ganze Fahrzeug mit bis zu 6 Personen.

## Was kostet ein Taxi vom Flughafen Krakau nach Rzeszów?

Ein Festpreis ab {price} für den ganzen Van, vereinbart bei der Buchung. Kein Taxameter, kein Nachtzuschlag, kein Aufpreis für Gepäck oder einen verspäteten Flug. Wir fahren auch in Orte rund um Rzeszów: Geben Sie einfach die Adresse im Buchungsformular ein.

## Wie lange dauert die Fahrt?

Die Strecke ist rund 180 km lang und führt fast vollständig über die Autobahn A4 via Tarnów. Die Fahrt dauert meist etwa 2 Stunden.

## Privattransfer oder Zug nach Rzeszów?

Der Zug von Krakau nach Rzeszów ist schnell und günstig, fährt aber ab Kraków Główny. Dorthin müssen Sie zuerst mit dem Flughafenzug (etwa 18 Minuten plus Wartezeit), dann mit Gepäck umsteigen und in Rzeszów vom Bahnhof nach Hause kommen. Mit Koffern und Kindern sind das meist etwa 3 Stunden. Ein Privattransfer dauert etwa 2 Stunden von Tür zu Tür, auch nach einer späten Landung, wenn keine Züge mehr fahren.

| | Privattransfer | Zug |
|---|---|---|
| Preis | ab {price} pro Van, bis 6 Personen | ein Ticket pro Person + Flughafenzug + Taxi |
| Von Tür zu Tür | etwa 2 Std. | etwa 2,5–3 Std. |
| Gepäck | Platz für 6 Personen mit Koffern | Sie tragen es selbst |
| Orte außerhalb von Rzeszów | ja | nein |
| Späte Ankunft | ja, 24/7 | je nach Fahrplan |

Wenn Sie allein mit Rucksack reisen und tagsüber landen, reicht der Zug. Familien auf dem Heimweg aus dem Urlaub, Gruppen mit viel Gepäck und Menschen, die außerhalb der Stadt wohnen, wählen meist den Transfer.

## Abholung und Kindersitze

Wir verfolgen Ihren Flug und warten in der Ankunftshalle mit einem Namensschild. Kindersitze auf Anfrage.

## Buchung und Bezahlung

Buchen Sie online über das Formular oben. Nach der Bestätigung zahlen Sie eine Anzahlung mit Karte, den Rest beim Fahrer mit Karte oder bar.

## Häufig gestellte Fragen

**Was kostet ein Taxi vom Flughafen Krakau nach Rzeszów?**
Ein Privattransfer kostet ab {price} für den ganzen VW Multivan mit bis zu 6 Personen und Gepäck. Der Preis wird bei der Buchung festgelegt.

**Wie lange dauert die Fahrt vom Flughafen Krakau nach Rzeszów?**
Meist etwa 2 Stunden (rund 180 km über die Autobahn A4), vom Flughafen bis zu Ihrer Adresse.

**Fahren Sie auch in Orte rund um Rzeszów?**
Ja. Geben Sie die genaue Adresse im Buchungsformular ein, wir bestätigen den Preis bei der Buchung.

**Ist ein Privattransfer besser als der Zug?**
Für eine Person mit Rucksack ist der Zug günstiger. Für eine Familie oder Gruppe mit Koffern ist der Transfer schneller, ohne Umstieg, und bringt Sie bis vor die Haustür, auch nachts.

**Was passiert, wenn mein Flug Verspätung hat?**
Wir verfolgen Ihren Flug und passen die Abholzeit an. Für eine Verspätung zahlen Sie nichts extra.

**Kann ich auch in die andere Richtung buchen, von Rzeszów zum Flughafen Krakau?**
Ja. Wir holen Sie an Ihrer Haustür ab und bringen Sie zum gleichen Preis zum Flughafen Krakau.

**Fahren Sie auch nachts?**
Ja, rund um die Uhr, ohne Nachtzuschlag.

**Haben Sie Kindersitze?**
Ja, kostenlos. Geben Sie bei der Buchung die Anzahl und das Alter der Kinder an.
""",
    },
}

for _route in ROUTES:
    _route.update(DE[_route["slug"]])

LIST_DE = """- [Flughafen Krakau – Warschau](/transfery-lotniskowe/balice-warszawa)
- [Flughafen Krakau – Breslau](/transfery-lotniskowe/balice-wroclaw)
- [Flughafen Krakau – Rzeszów](/transfery-lotniskowe/balice-rzeszow)"""

TO_AIRPORT_DE = (
    "Sie fliegen ab Krakau und wohnen in Warschau, Breslau oder Rzeszów? Wir holen Sie an der Haustür ab, siehe "
    "[Warschau – Flughafen Krakau](/transfery-lotniskowe/balice-warszawa)."
)

FAQ_HEADINGS += ("## Häufig gestellte Fragen",)

LINK_EDITS += [
    ("balice-krakow", "body_de", {"headings": ("## Beliebte Strecken ab Flughafen Krakau",), "block": LIST_DE}),
    ("balice-zakopane", "body_de", {"headings": ("## Weitere Strecken ab Flughafen Balice",), "block": LIST_DE}),
    ("transfer-na-lotnisko-balice", "body_de", {"before_faq": TO_AIRPORT_DE}),
]
