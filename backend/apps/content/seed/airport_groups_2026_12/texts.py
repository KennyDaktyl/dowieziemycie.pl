"""Short fields of the new routes and the route groups, from the owner's brief of 2026-12-19
(departure times recalculated to the rule already on the site, no "Taxi" in headings).
Bodies are the .md files in routes/ and origins/."""

ROUTE_TEXTS = {'zakopane-balice': {'name_pl': 'Zakopane – lotnisko Kraków-Balice',
                     'name_en': 'Zakopane – Krakow Airport',
                     'name_de': 'Zakopane – Flughafen Krakau-Balice',
                     'h1_pl': 'Transfer z Zakopanego na lotnisko Kraków-Balice',
                     'h1_en': 'Zakopane to Krakow Airport: Private Transfer',
                     'h1_de': 'Transfer von Zakopane zum Flughafen Krakau-Balice',
                     'seo_title_pl': 'Transfer Zakopane – lotnisko Balice od {price} | Bus do 6 osób',
                     'seo_description_pl': 'Transfer z Zakopanego na lotnisko Kraków-Balice: odbiór spod pensjonatu '
                                           'lub hotelu, stała cena od {price} za cały bus do 6 osób, narty i bagaż w '
                                           'cenie, 24/7.',
                     'seo_title_en': 'Zakopane to Krakow Airport Transfer from {price} | Private Van',
                     'seo_description_en': 'Private transfer from Zakopane to Krakow Airport (KRK): pickup at your '
                                           'hotel or guesthouse, fixed price from {price} for the whole van, up to 6 '
                                           'people with skis.',
                     'seo_title_de': 'Transfer Zakopane – Flughafen Krakau ab {price} | Van bis 6 Pers.',
                     'seo_description_de': 'Privattransfer von Zakopane zum Flughafen Krakau-Balice: Abholung an '
                                           'Ihrer Unterkunft, Festpreis ab {price} für den ganzen Van bis 6 '
                                           'Personen, Ski inklusive, 24/7.'},
 'katowice-balice': {'name_pl': 'Katowice – lotnisko Kraków-Balice',
                     'name_en': 'Katowice – Krakow Airport',
                     'name_de': 'Katowice – Flughafen Krakau-Balice',
                     'h1_pl': 'Transfer z Katowic na lotnisko Kraków-Balice',
                     'h1_en': 'Katowice to Krakow Airport: Private Transfer',
                     'h1_de': 'Transfer von Katowice zum Flughafen Krakau-Balice',
                     'seo_title_pl': 'Transfer Katowice – lotnisko Balice od {price} | Bus do 6 osób',
                     'seo_description_pl': 'Transfer z Katowic i Śląska na lotnisko Kraków-Balice: odbiór spod domu, '
                                           'hotelu lub biura, stała cena od {price} za cały bus do 6 osób, 24/7, bez '
                                           'dopłaty nocnej.',
                     'seo_title_en': 'Katowice to Krakow Airport Transfer from {price} | Private Van',
                     'seo_description_en': 'Private transfer from Katowice to Krakow Airport (KRK): door-to-door '
                                           'pickup, fixed price from {price} for the whole van, up to 6 passengers '
                                           'with luggage, 24/7.',
                     'seo_title_de': 'Transfer Kattowitz – Flughafen Krakau ab {price} | Van bis 6 Pers.',
                     'seo_description_de': 'Privattransfer von Kattowitz zum Flughafen Krakau-Balice: Abholung an '
                                           'Ihrer Adresse, Festpreis ab {price} für den ganzen Van bis 6 Personen '
                                           'mit Gepäck, 24/7.'},
 'warszawa-balice': {'name_pl': 'Warszawa – lotnisko Kraków-Balice',
                     'name_en': 'Warsaw – Krakow Airport',
                     'name_de': 'Warschau – Flughafen Krakau-Balice',
                     'h1_pl': 'Transfer z Warszawy na lotnisko Kraków-Balice',
                     'h1_en': 'Warsaw to Krakow Airport: Private Transfer',
                     'h1_de': 'Transfer von Warschau zum Flughafen Krakau-Balice',
                     'seo_title_pl': 'Transfer Warszawa – lotnisko Balice od {price} | Bus do 6 osób',
                     'seo_description_pl': 'Transfer z Warszawy na lotnisko Kraków-Balice spod drzwi: stała cena od '
                                           '{price} za cały bus do 6 osób, bagaż w cenie, wyjazd o każdej porze, '
                                           '24/7.',
                     'seo_title_en': 'Warsaw to Krakow Airport Transfer from {price} | Private Van',
                     'seo_description_en': 'Private transfer from Warsaw to Krakow Airport (KRK), door to door: '
                                           'fixed price from {price} for the whole van, up to 6 passengers with '
                                           'luggage, any time of day.',
                     'seo_title_de': 'Transfer Warschau – Flughafen Krakau ab {price} | Van bis 6 Pers.',
                     'seo_description_de': 'Privattransfer von Warschau zum Flughafen Krakau-Balice von Tür zu Tür: '
                                           'Festpreis ab {price} für den ganzen Van bis 6 Personen mit Gepäck, zu '
                                           'jeder Uhrzeit.'},
 'wroclaw-balice': {'name_pl': 'Wrocław – lotnisko Kraków-Balice',
                    'name_en': 'Wroclaw – Krakow Airport',
                    'name_de': 'Breslau – Flughafen Krakau-Balice',
                    'h1_pl': 'Transfer z Wrocławia na lotnisko Kraków-Balice',
                    'h1_en': 'Wroclaw to Krakow Airport: Private Transfer',
                    'h1_de': 'Transfer von Breslau zum Flughafen Krakau-Balice',
                    'seo_title_pl': 'Transfer Wrocław – lotnisko Balice od {price} | Bus do 6 osób',
                    'seo_description_pl': 'Transfer z Wrocławia na lotnisko Kraków-Balice spod drzwi: stała cena od '
                                          '{price} za cały bus do 6 osób, bagaż w cenie, bez przesiadek, 24/7.',
                    'seo_title_en': 'Wroclaw to Krakow Airport Transfer from {price} | Private Van',
                    'seo_description_en': 'Private transfer from Wroclaw to Krakow Airport (KRK), door to door: '
                                          'fixed price from {price} for the whole van, up to 6 passengers with '
                                          'luggage, 24/7.',
                    'seo_title_de': 'Transfer Breslau – Flughafen Krakau ab {price} | Van bis 6 Pers.',
                    'seo_description_de': 'Privattransfer von Breslau zum Flughafen Krakau-Balice von Tür zu Tür: '
                                          'Festpreis ab {price} für den ganzen Van bis 6 Personen mit Gepäck, ohne '
                                          'Umstieg, 24/7.'},
 'rzeszow-balice': {'name_pl': 'Rzeszów – lotnisko Kraków-Balice',
                    'name_en': 'Rzeszow – Krakow Airport',
                    'name_de': 'Rzeszów – Flughafen Krakau-Balice',
                    'h1_pl': 'Transfer z Rzeszowa na lotnisko Kraków-Balice',
                    'h1_en': 'Rzeszow to Krakow Airport: Private Transfer',
                    'h1_de': 'Transfer von Rzeszów zum Flughafen Krakau-Balice',
                    'seo_title_pl': 'Transfer Rzeszów – lotnisko Balice od {price} | Bus do 6 osób',
                    'seo_description_pl': 'Transfer z Rzeszowa i Podkarpacia na lotnisko Kraków-Balice spod drzwi: '
                                          'stała cena od {price} za cały bus do 6 osób, bagaż w cenie, 24/7.',
                    'seo_title_en': 'Rzeszow to Krakow Airport Transfer from {price} | Private Van',
                    'seo_description_en': 'Private transfer from Rzeszow to Krakow Airport (KRK), door to door: '
                                          'fixed price from {price} for the whole van, up to 6 passengers with '
                                          'luggage, 24/7.',
                    'seo_title_de': 'Transfer Rzeszów – Flughafen Krakau ab {price} | Van bis 6 Pers.',
                    'seo_description_de': 'Privattransfer von Rzeszów zum Flughafen Krakau-Balice von Tür zu Tür: '
                                          'Festpreis ab {price} für den ganzen Van bis 6 Personen mit Gepäck, 24/7.'},
 'krakow-pyrzowice': {'name_pl': 'Kraków – lotnisko Katowice-Pyrzowice',
                      'name_en': 'Krakow – Katowice Airport',
                      'name_de': 'Krakau – Flughafen Katowice-Pyrzowice',
                      'h1_pl': 'Transfer z Krakowa na lotnisko Katowice-Pyrzowice',
                      'h1_en': 'Krakow to Katowice Airport: Private Transfer',
                      'h1_de': 'Transfer von Krakau zum Flughafen Katowice-Pyrzowice',
                      'seo_title_pl': 'Transfer Kraków – lotnisko Pyrzowice od {price} | Bus do 6 osób',
                      'seo_description_pl': 'Transfer z Krakowa na lotnisko Katowice-Pyrzowice spod domu lub hotelu: '
                                            'stała cena od {price} za cały bus do 6 osób, wyjazd o każdej porze, bez '
                                            'dopłaty nocnej.',
                      'seo_title_en': 'Krakow to Katowice Airport Transfer from {price} | Private Van',
                      'seo_description_en': 'Private transfer from Krakow to Katowice Airport (KTW): pickup at your '
                                            'hotel or home, fixed price from {price} for the whole van, up to 6 '
                                            'passengers, 24/7.',
                      'seo_title_de': 'Transfer Krakau – Flughafen Kattowitz ab {price} | Van bis 6 Pers.',
                      'seo_description_de': 'Privattransfer von Krakau zum Flughafen Katowice-Pyrzowice: Abholung am '
                                            'Hotel oder zu Hause, Festpreis ab {price} für den ganzen Van bis 6 '
                                            'Personen, 24/7.'},
 'pyrzowice-zakopane': {'name_pl': 'Lotnisko Katowice-Pyrzowice – Zakopane',
                        'name_en': 'Katowice Airport – Zakopane',
                        'name_de': 'Flughafen Katowice-Pyrzowice – Zakopane',
                        'h1_pl': 'Transfer z lotniska Katowice-Pyrzowice do Zakopanego',
                        'h1_en': 'Katowice Airport to Zakopane: Private Transfer',
                        'h1_de': 'Transfer vom Flughafen Katowice-Pyrzowice nach Zakopane',
                        'seo_title_pl': 'Transfer Pyrzowice – Zakopane od {price} | Bus do 6 osób',
                        'seo_description_pl': 'Transfer z lotniska Katowice-Pyrzowice do Zakopanego: odbiór z '
                                              'tablicą w hali przylotów, dowóz pod pensjonat, stała cena od {price} '
                                              'za cały bus do 6 osób, 24/7.',
                        'seo_title_en': 'Katowice Airport to Zakopane Transfer from {price} | Private Van',
                        'seo_description_en': 'Private transfer from Katowice Airport (KTW) to Zakopane: meet and '
                                              'greet in arrivals, drop-off at your hotel, fixed price from {price} '
                                              'for the whole van, up to 6.',
                        'seo_title_de': 'Transfer Flughafen Kattowitz – Zakopane ab {price} | Van bis 6 Pers.',
                        'seo_description_de': 'Privattransfer vom Flughafen Katowice-Pyrzowice nach Zakopane: '
                                              'Empfang mit Namensschild, Fahrt bis zur Unterkunft, Festpreis ab '
                                              '{price} für den ganzen Van, 24/7.'},
 'zakopane-pyrzowice': {'name_pl': 'Zakopane – lotnisko Katowice-Pyrzowice',
                        'name_en': 'Zakopane – Katowice Airport',
                        'name_de': 'Zakopane – Flughafen Katowice-Pyrzowice',
                        'h1_pl': 'Transfer z Zakopanego na lotnisko Katowice-Pyrzowice',
                        'h1_en': 'Zakopane to Katowice Airport: Private Transfer',
                        'h1_de': 'Transfer von Zakopane zum Flughafen Katowice-Pyrzowice',
                        'seo_title_pl': 'Transfer Zakopane – lotnisko Pyrzowice od {price} | Bus do 6 osób',
                        'seo_description_pl': 'Transfer z Zakopanego na lotnisko Katowice-Pyrzowice: odbiór spod '
                                              'pensjonatu, stała cena od {price} za cały bus do 6 osób, narty i '
                                              'bagaż w cenie, 24/7.',
                        'seo_title_en': 'Zakopane to Katowice Airport Transfer from {price} | Private Van',
                        'seo_description_en': 'Private transfer from Zakopane to Katowice Airport (KTW): pickup at '
                                              'your hotel or guesthouse, fixed price from {price} for the whole van, '
                                              'up to 6 people with skis.',
                        'seo_title_de': 'Transfer Zakopane – Flughafen Kattowitz ab {price} | Van bis 6 Pers.',
                        'seo_description_de': 'Privattransfer von Zakopane zum Flughafen Katowice-Pyrzowice: '
                                              'Abholung an der Unterkunft, Festpreis ab {price} für den ganzen Van '
                                              'bis 6 Personen, Ski inklusive, 24/7.'},
 'pyrzowice-warszawa': {'name_pl': 'Lotnisko Katowice-Pyrzowice – Warszawa',
                        'name_en': 'Katowice Airport – Warsaw',
                        'name_de': 'Flughafen Katowice-Pyrzowice – Warschau',
                        'h1_pl': 'Transfer z lotniska Katowice-Pyrzowice do Warszawy',
                        'h1_en': 'Katowice Airport to Warsaw: Private Transfer',
                        'h1_de': 'Transfer vom Flughafen Katowice-Pyrzowice nach Warschau',
                        'seo_title_pl': 'Transfer Pyrzowice – Warszawa od {price} | Bus do 6 osób',
                        'seo_description_pl': 'Transfer z lotniska Katowice-Pyrzowice do Warszawy pod drzwi: odbiór '
                                              'z tablicą, stała cena od {price} za cały bus do 6 osób, bagaż w '
                                              'cenie, 24/7.',
                        'seo_title_en': 'Katowice Airport to Warsaw Transfer from {price} | Private Van',
                        'seo_description_en': 'Private transfer from Katowice Airport (KTW) to Warsaw, door to door: '
                                              'meet and greet, fixed price from {price} for the whole van, up to 6 '
                                              'passengers, 24/7.',
                        'seo_title_de': 'Transfer Flughafen Kattowitz – Warschau ab {price} | Van bis 6 Pers.',
                        'seo_description_de': 'Privattransfer vom Flughafen Katowice-Pyrzowice nach Warschau von Tür '
                                              'zu Tür: Empfang mit Namensschild, Festpreis ab {price} für den ganzen '
                                              'Van bis 6 Personen, 24/7.'},
 'warszawa-pyrzowice': {'name_pl': 'Warszawa – lotnisko Katowice-Pyrzowice',
                        'name_en': 'Warsaw – Katowice Airport',
                        'name_de': 'Warschau – Flughafen Katowice-Pyrzowice',
                        'h1_pl': 'Transfer z Warszawy na lotnisko Katowice-Pyrzowice',
                        'h1_en': 'Warsaw to Katowice Airport: Private Transfer',
                        'h1_de': 'Transfer von Warschau zum Flughafen Katowice-Pyrzowice',
                        'seo_title_pl': 'Transfer Warszawa – lotnisko Pyrzowice od {price} | Bus do 6 osób',
                        'seo_description_pl': 'Transfer z Warszawy na lotnisko Katowice-Pyrzowice spod drzwi: stała '
                                              'cena od {price} za cały bus do 6 osób, bagaż w cenie, wyjazd o każdej '
                                              'porze, 24/7.',
                        'seo_title_en': 'Warsaw to Katowice Airport Transfer from {price} | Private Van',
                        'seo_description_en': 'Private transfer from Warsaw to Katowice Airport (KTW), door to door: '
                                              'fixed price from {price} for the whole van, up to 6 passengers with '
                                              'luggage, any time of day.',
                        'seo_title_de': 'Transfer Warschau – Flughafen Kattowitz ab {price} | Van bis 6 Pers.',
                        'seo_description_de': 'Privattransfer von Warschau zum Flughafen Katowice-Pyrzowice von Tür '
                                              'zu Tür: Festpreis ab {price} für den ganzen Van bis 6 Personen mit '
                                              'Gepäck, zu jeder Uhrzeit.'},
 'pyrzowice-wroclaw': {'name_pl': 'Lotnisko Katowice-Pyrzowice – Wrocław',
                       'name_en': 'Katowice Airport – Wroclaw',
                       'name_de': 'Flughafen Katowice-Pyrzowice – Breslau',
                       'h1_pl': 'Transfer z lotniska Katowice-Pyrzowice do Wrocławia',
                       'h1_en': 'Katowice Airport to Wroclaw: Private Transfer',
                       'h1_de': 'Transfer vom Flughafen Katowice-Pyrzowice nach Breslau',
                       'seo_title_pl': 'Transfer Pyrzowice – Wrocław od {price} | Bus do 6 osób',
                       'seo_description_pl': 'Transfer z lotniska Katowice-Pyrzowice do Wrocławia pod drzwi: odbiór '
                                             'z tablicą, stała cena od {price} za cały bus do 6 osób, bagaż w cenie, '
                                             '24/7.',
                       'seo_title_en': 'Katowice Airport to Wroclaw Transfer from {price} | Private Van',
                       'seo_description_en': 'Private transfer from Katowice Airport (KTW) to Wroclaw, door to door: '
                                             'meet and greet, fixed price from {price} for the whole van, up to 6 '
                                             'passengers, 24/7.',
                       'seo_title_de': 'Transfer Flughafen Kattowitz – Breslau ab {price} | Van bis 6 Pers.',
                       'seo_description_de': 'Privattransfer vom Flughafen Katowice-Pyrzowice nach Breslau von Tür '
                                             'zu Tür: Empfang mit Namensschild, Festpreis ab {price} für den ganzen '
                                             'Van bis 6 Personen, 24/7.'},
 'wroclaw-pyrzowice': {'name_pl': 'Wrocław – lotnisko Katowice-Pyrzowice',
                       'name_en': 'Wroclaw – Katowice Airport',
                       'name_de': 'Breslau – Flughafen Katowice-Pyrzowice',
                       'h1_pl': 'Transfer z Wrocławia na lotnisko Katowice-Pyrzowice',
                       'h1_en': 'Wroclaw to Katowice Airport: Private Transfer',
                       'h1_de': 'Transfer von Breslau zum Flughafen Katowice-Pyrzowice',
                       'seo_title_pl': 'Transfer Wrocław – lotnisko Pyrzowice od {price} | Bus do 6 osób',
                       'seo_description_pl': 'Transfer z Wrocławia na lotnisko Katowice-Pyrzowice spod drzwi: stała '
                                             'cena od {price} za cały bus do 6 osób, bagaż w cenie, bez przesiadek, '
                                             '24/7.',
                       'seo_title_en': 'Wroclaw to Katowice Airport Transfer from {price} | Private Van',
                       'seo_description_en': 'Private transfer from Wroclaw to Katowice Airport (KTW), door to door: '
                                             'fixed price from {price} for the whole van, up to 6 passengers with '
                                             'luggage, 24/7.',
                       'seo_title_de': 'Transfer Breslau – Flughafen Kattowitz ab {price} | Van bis 6 Pers.',
                       'seo_description_de': 'Privattransfer von Breslau zum Flughafen Katowice-Pyrzowice von Tür zu '
                                             'Tür: Festpreis ab {price} für den ganzen Van bis 6 Personen mit '
                                             'Gepäck, ohne Umstieg, 24/7.'},
 'pyrzowice-rzeszow': {'name_pl': 'Lotnisko Katowice-Pyrzowice – Rzeszów',
                       'name_en': 'Katowice Airport – Rzeszow',
                       'name_de': 'Flughafen Katowice-Pyrzowice – Rzeszów',
                       'h1_pl': 'Transfer z lotniska Katowice-Pyrzowice do Rzeszowa',
                       'h1_en': 'Katowice Airport to Rzeszow: Private Transfer',
                       'h1_de': 'Transfer vom Flughafen Katowice-Pyrzowice nach Rzeszów',
                       'seo_title_pl': 'Transfer Pyrzowice – Rzeszów od {price} | Bus do 6 osób',
                       'seo_description_pl': 'Transfer z lotniska Katowice-Pyrzowice do Rzeszowa pod drzwi: odbiór z '
                                             'tablicą, stała cena od {price} za cały bus do 6 osób, bagaż w cenie, '
                                             '24/7.',
                       'seo_title_en': 'Katowice Airport to Rzeszow Transfer from {price} | Private Van',
                       'seo_description_en': 'Private transfer from Katowice Airport (KTW) to Rzeszow, door to door: '
                                             'meet and greet, fixed price from {price} for the whole van, up to 6 '
                                             'passengers, 24/7.',
                       'seo_title_de': 'Transfer Flughafen Kattowitz – Rzeszów ab {price} | Van bis 6 Pers.',
                       'seo_description_de': 'Privattransfer vom Flughafen Katowice-Pyrzowice nach Rzeszów von Tür '
                                             'zu Tür: Empfang mit Namensschild, Festpreis ab {price} für den ganzen '
                                             'Van bis 6 Personen, 24/7.'},
 'rzeszow-pyrzowice': {'name_pl': 'Rzeszów – lotnisko Katowice-Pyrzowice',
                       'name_en': 'Rzeszow – Katowice Airport',
                       'name_de': 'Rzeszów – Flughafen Katowice-Pyrzowice',
                       'h1_pl': 'Transfer z Rzeszowa na lotnisko Katowice-Pyrzowice',
                       'h1_en': 'Rzeszow to Katowice Airport: Private Transfer',
                       'h1_de': 'Transfer von Rzeszów zum Flughafen Katowice-Pyrzowice',
                       'seo_title_pl': 'Transfer Rzeszów – lotnisko Pyrzowice od {price} | Bus do 6 osób',
                       'seo_description_pl': 'Transfer z Rzeszowa i Podkarpacia na lotnisko Katowice-Pyrzowice spod '
                                             'drzwi: stała cena od {price} za cały bus do 6 osób, bagaż w cenie, '
                                             '24/7.',
                       'seo_title_en': 'Rzeszow to Katowice Airport Transfer from {price} | Private Van',
                       'seo_description_en': 'Private transfer from Rzeszow to Katowice Airport (KTW), door to door: '
                                             'fixed price from {price} for the whole van, up to 6 passengers with '
                                             'luggage, 24/7.',
                       'seo_title_de': 'Transfer Rzeszów – Flughafen Kattowitz ab {price} | Van bis 6 Pers.',
                       'seo_description_de': 'Privattransfer von Rzeszów zum Flughafen Katowice-Pyrzowice von Tür zu '
                                             'Tür: Festpreis ab {price} für den ganzen Van bis 6 Personen mit '
                                             'Gepäck, 24/7.'}}

ORIGIN_TEXTS = {'z-krakowa': {'name_pl': 'Z Krakowa',
               'from_heading_pl': 'Z lotniska Kraków-Balice',
               'to_heading_pl': 'Z Krakowa na lotnisko',
               'name_en': 'From Krakow',
               'from_heading_en': 'From Krakow Airport',
               'to_heading_en': 'From Krakow to the airport',
               'name_de': 'Ab Krakau',
               'from_heading_de': 'Vom Flughafen Krakau-Balice',
               'to_heading_de': 'Von Krakau zum Flughafen',
               'seo_title_pl': 'Transfery z Krakowa i z lotniska Balice: na lotnisko i z lotniska | Transfer247',
               'seo_description_pl': 'Wszystkie kursy z Krakowa: z lotniska Balice do Zakopanego, Katowic, Warszawy, '
                                     'Wrocławia i Rzeszowa oraz z Krakowa na lotniska Balice i Pyrzowice. Bus do 6 '
                                     'osób.',
               'h1_pl': 'Transfery z Krakowa: z lotniska Balice i na lotnisko',
               'lead_pl': 'Wszystkie nasze kursy, które zaczynają się w Krakowie albo na lotnisku Kraków-Balice '
                          '(KRK). Cena za cały Volkswagen Multivan do 6 osób, ustalona z góry.',
               'seo_title_en': 'Transfers from Krakow & Krakow Airport (KRK) | Transfer247',
               'seo_description_en': 'All rides from Krakow: from Krakow Airport to Zakopane, Katowice, Warsaw, '
                                     'Wroclaw and Rzeszow, and from Krakow to Krakow and Katowice airports. Van for '
                                     'up to 6.',
               'h1_en': 'Transfers from Krakow and Krakow Airport',
               'lead_en': 'All our rides that start in Krakow or at Krakow John Paul II Airport in Balice (KRK). One '
                          'fixed price for the whole Volkswagen Multivan, up to 6 passengers.',
               'seo_title_de': 'Transfers ab Krakau und Flughafen Krakau-Balice | Transfer247',
               'seo_description_de': 'Alle Fahrten ab Krakau: vom Flughafen Krakau nach Zakopane, Kattowitz, '
                                     'Warschau, Breslau und Rzeszów sowie von Krakau zu den Flughäfen Krakau und '
                                     'Kattowitz. Bis 6 Personen.',
               'h1_de': 'Transfers ab Krakau und vom Flughafen Krakau-Balice',
               'lead_de': 'Alle unsere Fahrten, die in Krakau oder am Flughafen Krakau Johannes Paul II. in Balice '
                          '(KRK) beginnen. Ein Festpreis für den ganzen Volkswagen Multivan, bis 6 Personen.'},
 'z-katowic': {'name_pl': 'Z Katowic',
               'from_heading_pl': 'Z lotniska Katowice-Pyrzowice',
               'to_heading_pl': 'Z Katowic na lotnisko',
               'name_en': 'From Katowice',
               'from_heading_en': 'From Katowice Airport',
               'to_heading_en': 'From Katowice to the airport',
               'name_de': 'Ab Kattowitz',
               'from_heading_de': 'Vom Flughafen Katowice-Pyrzowice',
               'to_heading_de': 'Von Kattowitz zum Flughafen',
               'seo_title_pl': 'Transfery z Katowic i z lotniska Pyrzowice | Transfer247',
               'seo_description_pl': 'Transfer z lotniska Katowice-Pyrzowice do Krakowa, Zakopanego, Warszawy, '
                                     'Wrocławia i Rzeszowa oraz z Katowic na lotnisko Balice. Bus do 6 osób, 24/7.',
               'h1_pl': 'Transfery z Katowic i z lotniska Katowice-Pyrzowice',
               'lead_pl': 'Wszystkie kursy, które zaczynają się w Katowicach albo na lotnisku Katowice-Pyrzowice '
                          '(KTW). Cena za cały Volkswagen Multivan do 6 osób, ustalona z góry.',
               'seo_title_en': 'Transfers from Katowice & Katowice Airport (KTW) | Transfer247',
               'seo_description_en': 'Private transfers from Katowice Airport to Krakow, Zakopane, Warsaw, Wroclaw '
                                     'and Rzeszow, and from Katowice to Krakow Airport. Van for up to 6, 24/7.',
               'h1_en': 'Transfers from Katowice and Katowice Airport',
               'lead_en': 'Rides that start in Katowice or at Katowice-Pyrzowice Airport (KTW). One fixed price for '
                          'the whole Volkswagen Multivan, up to 6 passengers.',
               'seo_title_de': 'Transfers ab Kattowitz und Flughafen Katowice-Pyrzowice | Transfer247',
               'seo_description_de': 'Privattransfer vom Flughafen Kattowitz nach Krakau, Zakopane, Warschau, '
                                     'Breslau und Rzeszów sowie von Kattowitz zum Flughafen Krakau. Van bis 6 '
                                     'Personen, 24/7.',
               'h1_de': 'Transfers ab Kattowitz und vom Flughafen Katowice-Pyrzowice',
               'lead_de': 'Fahrten, die in Kattowitz oder am Flughafen Katowice-Pyrzowice (KTW) beginnen. Ein '
                          'Festpreis für den ganzen Volkswagen Multivan, bis 6 Personen.'},
 'z-zakopanego': {'name_pl': 'Z Zakopanego',
                  'from_heading_pl': '',
                  'to_heading_pl': 'Z Zakopanego na lotnisko',
                  'name_en': 'From Zakopane',
                  'from_heading_en': '',
                  'to_heading_en': 'From Zakopane to the airport',
                  'name_de': 'Ab Zakopane',
                  'from_heading_de': '',
                  'to_heading_de': 'Von Zakopane zum Flughafen',
                  'seo_title_pl': 'Transfer z Zakopanego na lotnisko Balice lub Pyrzowice | Transfer247',
                  'seo_description_pl': 'Transfer z Zakopanego na lotnisko Kraków-Balice lub Katowice-Pyrzowice: '
                                        'odbiór spod pensjonatu, narty w cenie, stała cena za bus do 6 osób, 24/7.',
                  'h1_pl': 'Transfery z Zakopanego na lotnisko',
                  'lead_pl': 'Wracasz z gór? Zawieziemy Was spod pensjonatu na lotnisko w Krakowie albo w '
                             'Katowicach. Cena za cały bus do 6 osób.',
                  'seo_title_en': 'Zakopane to Krakow or Katowice Airport Transfers | Transfer247',
                  'seo_description_en': 'Private transfer from Zakopane to Krakow Airport (KRK) or Katowice Airport '
                                        '(KTW): pickup at your guesthouse, skis included, fixed price per van for up '
                                        'to 6, 24/7.',
                  'h1_en': 'Transfers from Zakopane to the Airport',
                  'lead_en': 'Leaving the mountains? We drive you from your guesthouse to Krakow or Katowice '
                             'Airport. One price for the whole van, up to 6 passengers.',
                  'seo_title_de': 'Transfer von Zakopane zum Flughafen Krakau oder Kattowitz | Transfer247',
                  'seo_description_de': 'Privattransfer von Zakopane zum Flughafen Krakau-Balice oder '
                                        'Katowice-Pyrzowice: Abholung an der Unterkunft, Ski inklusive, Festpreis '
                                        'pro Van bis 6 Personen, 24/7.',
                  'h1_de': 'Transfers von Zakopane zum Flughafen',
                  'lead_de': 'Sie verlassen die Berge? Wir fahren Sie von Ihrer Unterkunft zum Flughafen Krakau oder '
                             'Kattowitz. Ein Preis für den ganzen Van, bis 6 Personen.'},
 'z-rzeszowa': {'name_pl': 'Z Rzeszowa',
                'from_heading_pl': '',
                'to_heading_pl': 'Z Rzeszowa na lotnisko',
                'name_en': 'From Rzeszow',
                'from_heading_en': '',
                'to_heading_en': 'From Rzeszow to the airport',
                'name_de': 'Ab Rzeszów',
                'from_heading_de': '',
                'to_heading_de': 'Von Rzeszów zum Flughafen',
                'seo_title_pl': 'Transfer z Rzeszowa na lotnisko Balice lub Pyrzowice | Transfer247',
                'seo_description_pl': 'Transfer z Rzeszowa i Podkarpacia na lotnisko Kraków-Balice lub '
                                      'Katowice-Pyrzowice spod drzwi. Stała cena za bus do 6 osób z bagażem, 24/7.',
                'h1_pl': 'Transfery z Rzeszowa na lotnisko',
                'lead_pl': 'Lot z Krakowa albo z Katowic, a start w Rzeszowie? Odbieramy spod domu i zawozimy pod '
                           'terminal. Cena za cały bus do 6 osób.',
                'seo_title_en': 'Rzeszow to Krakow or Katowice Airport Transfers | Transfer247',
                'seo_description_en': 'Private transfer from Rzeszow to Krakow Airport (KRK) or Katowice Airport '
                                      '(KTW), door to door. Fixed price for the whole van, up to 6 passengers, 24/7.',
                'h1_en': 'Transfers from Rzeszow to the Airport',
                'lead_en': 'Flying from Krakow or Katowice but starting in Rzeszow? We pick you up at home and drive '
                           'you to the terminal. One price for the whole van, up to 6 passengers.',
                'seo_title_de': 'Transfer von Rzeszów zum Flughafen Krakau oder Kattowitz | Transfer247',
                'seo_description_de': 'Privattransfer von Rzeszów zum Flughafen Krakau-Balice oder '
                                      'Katowice-Pyrzowice von Tür zu Tür. Festpreis für den ganzen Van bis 6 '
                                      'Personen, 24/7.',
                'h1_de': 'Transfers von Rzeszów zum Flughafen',
                'lead_de': 'Sie fliegen ab Krakau oder Kattowitz und starten in Rzeszów? Wir holen Sie zu Hause ab '
                           'und fahren zum Terminal. Ein Preis für den ganzen Van, bis 6 Personen.'},
 'z-warszawy': {'name_pl': 'Z Warszawy',
                'from_heading_pl': '',
                'to_heading_pl': 'Z Warszawy na lotnisko',
                'name_en': 'From Warsaw',
                'from_heading_en': '',
                'to_heading_en': 'From Warsaw to the airport',
                'name_de': 'Ab Warschau',
                'from_heading_de': '',
                'to_heading_de': 'Von Warschau zum Flughafen',
                'seo_title_pl': 'Transfer z Warszawy na lotnisko Balice lub Pyrzowice | Transfer247',
                'seo_description_pl': 'Transfer z Warszawy na lotnisko Kraków-Balice lub Katowice-Pyrzowice spod '
                                      'drzwi. Stała cena za bus do 6 osób z bagażem, wyjazd o każdej porze, 24/7.',
                'h1_pl': 'Transfery z Warszawy na lotniska w Krakowie i Katowicach',
                'lead_pl': 'Lot z Krakowa albo z Katowic bywa tańszy lub bezpośredni. Odbieramy spod drzwi w '
                           'Warszawie i zawozimy pod terminal. Cena za cały bus do 6 osób.',
                'seo_title_en': 'Warsaw to Krakow or Katowice Airport Transfers | Transfer247',
                'seo_description_en': 'Private transfer from Warsaw to Krakow Airport (KRK) or Katowice Airport '
                                      '(KTW), door to door. Fixed price for the whole van, up to 6 passengers, any '
                                      'time of day.',
                'h1_en': 'Transfers from Warsaw to Krakow and Katowice Airports',
                'lead_en': 'A flight from Krakow or Katowice can be cheaper or direct. We pick you up at your door '
                           'in Warsaw and drive you to the terminal. One price for the whole van, up to 6.',
                'seo_title_de': 'Transfer von Warschau zum Flughafen Krakau oder Kattowitz | Transfer247',
                'seo_description_de': 'Privattransfer von Warschau zum Flughafen Krakau-Balice oder '
                                      'Katowice-Pyrzowice von Tür zu Tür. Festpreis für den ganzen Van bis 6 '
                                      'Personen, zu jeder Uhrzeit.',
                'h1_de': 'Transfers von Warschau zu den Flughäfen Krakau und Kattowitz',
                'lead_de': 'Ein Flug ab Krakau oder Kattowitz ist manchmal günstiger oder direkt. Wir holen Sie in '
                           'Warschau an der Tür ab und fahren zum Terminal. Ein Preis für den ganzen Van, bis 6 '
                           'Personen.'},
 'z-wroclawia': {'name_pl': 'Z Wrocławia',
                 'from_heading_pl': '',
                 'to_heading_pl': 'Z Wrocławia na lotnisko',
                 'name_en': 'From Wroclaw',
                 'from_heading_en': '',
                 'to_heading_en': 'From Wroclaw to the airport',
                 'name_de': 'Ab Breslau',
                 'from_heading_de': '',
                 'to_heading_de': 'Von Breslau zum Flughafen',
                 'seo_title_pl': 'Transfer z Wrocławia na lotnisko Balice lub Pyrzowice | Transfer247',
                 'seo_description_pl': 'Transfer z Wrocławia na lotnisko Kraków-Balice lub Katowice-Pyrzowice spod '
                                       'drzwi. Stała cena za bus do 6 osób z bagażem, bez przesiadek, 24/7.',
                 'h1_pl': 'Transfery z Wrocławia na lotniska w Krakowie i Katowicach',
                 'lead_pl': 'Lot z Pyrzowic albo z Balic, a start we Wrocławiu? Odbieramy spod drzwi i zawozimy '
                            'autostradą A4 pod terminal. Cena za cały bus do 6 osób.',
                 'seo_title_en': 'Wroclaw to Krakow or Katowice Airport Transfers | Transfer247',
                 'seo_description_en': 'Private transfer from Wroclaw to Krakow Airport (KRK) or Katowice Airport '
                                       '(KTW), door to door. Fixed price for the whole van, up to 6 passengers, '
                                       '24/7.',
                 'h1_en': 'Transfers from Wroclaw to Krakow and Katowice Airports',
                 'lead_en': 'Flying from Katowice or Krakow but starting in Wroclaw? We pick you up at your door and '
                            'drive you along the A4 to the terminal. One price for the whole van, up to 6.',
                 'seo_title_de': 'Transfer von Breslau zum Flughafen Krakau oder Kattowitz | Transfer247',
                 'seo_description_de': 'Privattransfer von Breslau zum Flughafen Krakau-Balice oder '
                                       'Katowice-Pyrzowice von Tür zu Tür. Festpreis für den ganzen Van bis 6 '
                                       'Personen, 24/7.',
                 'h1_de': 'Transfers von Breslau zu den Flughäfen Krakau und Kattowitz',
                 'lead_de': 'Sie fliegen ab Kattowitz oder Krakau und starten in Breslau? Wir holen Sie an der Tür '
                            'ab und fahren über die A4 zum Terminal. Ein Preis für den ganzen Van, bis 6 Personen.'}}
