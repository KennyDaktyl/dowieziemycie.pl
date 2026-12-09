"""Two content fixes found while building /llms-full.txt:

- The Kraków – Energylandia tour linked its one-way alternative as
  /transfery/krakow-energylandia, which is a 404; the one-way transfer lives
  at /transfery/dworzec-energylandia.
- The wedding guests offer said the van seats 7 passengers; the vehicle
  (Admin -> Flota -> Pojazdy) has 6 passenger seats.

Exact-phrase replacements: text that was already edited in Admin is left
alone. Data migrations fire no signals: run `manage.py revalidate_frontends
tours events` after deploying.
"""

from django.db import migrations

TOUR_LINK = ("(/transfery/krakow-energylandia)", "(/transfery/dworzec-energylandia)")

WEDDING_SEATS = [
    ("Bus ma 7 miejsc dla pasażerów", "Bus ma 6 miejsc dla pasażerów"),
    ("Jednorazowo do 7 pasażerów.", "Jednorazowo do 6 pasażerów."),
    ("The van seats 7 passengers", "The van seats 6 passengers"),
    ("Up to 7 passengers per trip.", "Up to 6 passengers per trip."),
]


def _replace(obj, fields, pairs):
    changed = False
    for field in fields:
        text = getattr(obj, field, None)
        if not text:
            continue
        new = text
        for old, replacement in pairs:
            new = new.replace(old, replacement)
        if new != text:
            setattr(obj, field, new)
            changed = True
    if changed:
        obj.save(update_fields=list(fields))


def forwards(apps, schema_editor):
    Tour = apps.get_model("content", "Tour")
    EventOffer = apps.get_model("content", "EventOffer")
    for tour in Tour.objects.filter(slug="krakow-energylandia"):
        _replace(tour, ["body_pl", "body_en", "body_de"], [TOUR_LINK])
    for offer in EventOffer.objects.filter(slug="transport-gosci-weselnych-kierowca-na-wesele"):
        _replace(offer, ["body_pl", "body_en"], WEDDING_SEATS)


class Migration(migrations.Migration):
    dependencies = [("content", "0079_seed_zamiast_taxi_czernichow")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
