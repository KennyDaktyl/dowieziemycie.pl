from django.db import migrations

# slug: (old, new) minutes. New = three times the ride itself (2 h and 1 h 20 min),
# as decided by the owner: the old values were shorter than the ride there and back.
BLOCKS = {"balice-zakopane": (100, 360), "balice-katowice": (60, 240)}


def _set(apps, source, target):
    FixedRoute = apps.get_model("content", "FixedRoute")
    for slug, minutes in BLOCKS.items():
        # Only the known value is replaced, so a change made in Admin stays.
        FixedRoute.objects.filter(
            site="transfer247", slug=slug, duration_minutes=minutes[source],
        ).update(duration_minutes=minutes[target])


def forwards(apps, schema_editor):
    _set(apps, 0, 1)


def backwards(apps, schema_editor):
    _set(apps, 1, 0)


class Migration(migrations.Migration):
    dependencies = [("content", "0080_fix_energylandia_link_and_wedding_seats")]
    operations = [migrations.RunPython(forwards, backwards)]
