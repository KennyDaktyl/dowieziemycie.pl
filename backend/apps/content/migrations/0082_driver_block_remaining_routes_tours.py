from django.db import migrations

# Only blank values are filled. Rides: three times the ride; tours: the length
# shown on the page (over 6 h blocks the whole day, see bookings.availability).
BLOCKS = {
    "FixedRoute": {"katowice-krakow": 270, "dworzec-energylandia": 180},
    "Tour": {
        "auschwitz-birkenau-transfer247": 360,
        "wieliczka-transfer247": 240,
        "krakow-energylandia": 480,
        "krakow-splyw-dunajcem": 600,
    },
}


def _set(apps, forwards):
    for model, rows in BLOCKS.items():
        objects = apps.get_model("content", model).objects
        for slug, minutes in rows.items():
            old, new = (None, minutes) if forwards else (minutes, None)
            where = {"duration_minutes__isnull": True} if old is None else {"duration_minutes": old}
            objects.filter(site="transfer247", slug=slug, **where).update(duration_minutes=new)


def forwards(apps, schema_editor):
    _set(apps, True)


def backwards(apps, schema_editor):
    _set(apps, False)


class Migration(migrations.Migration):
    dependencies = [("content", "0081_longer_driver_block_zakopane_katowice")]
    operations = [migrations.RunPython(forwards, backwards)]
