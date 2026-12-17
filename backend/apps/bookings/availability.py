"""Time-slot conflict checking for the confirm-before-pay workflow.

A NOWA (unconfirmed) booking doesn't occupy a time slot — it might get
rejected on price, or its payment window might lapse — so several
customers can hold overlapping unconfirmed requests for the same slot at
once. Only a booking that has actually been confirmed by the dispatcher
(POTWIERDZONA or later) counts as committed and blocks that window for
everyone else. This function is the single check used both when a booking
is first created and again, authoritatively, at payment time (see
apps.bookings.views.PayBookingView) — a second booking can be confirmed for
an overlapping slot while the first is still sitting unpaid, so payment has
to re-check reality at the moment of truth, not just trust the state from
when the booking was created.
"""

from datetime import datetime, time, timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import Booking, BookingSettings, DaysOff

# Only these statuses represent a driver actually being committed to a
# time slot. NOWA hasn't been confirmed yet; ANULOWANA/ZAKONCZONA are over.
COMMITTED_STATUSES = [
    Booking.Status.POTWIERDZONA,
    Booking.Status.OPLACONA,
    Booking.Status.KIEROWCA_W_DRODZE,
    Booking.Status.W_TRAKCIE,
]


# A tour longer than this takes the driver's whole day.
FULL_DAY_TOUR_MINUTES = 6 * 60


def busy_window(scheduled_at, duration_minutes: int | None, is_tour: bool, buffer: timedelta):
    """(start, end) of the time a booking takes from the driver: the ride plus
    a buffer on both sides, or at least the whole calendar day (local time)
    for a tour longer than 6 hours."""
    start = scheduled_at - buffer
    end = scheduled_at + timedelta(minutes=duration_minutes or 0) + buffer
    if is_tour and (duration_minutes or 0) > FULL_DAY_TOUR_MINUTES:
        day = timezone.localtime(scheduled_at).date()
        start = min(start, timezone.make_aware(datetime.combine(day, time.min)))
        end = max(end, timezone.make_aware(datetime.combine(day + timedelta(days=1), time.min)))
    return start, end


def has_conflicting_booking(
    scheduled_at, site: str, exclude_booking_id: int | None = None, duration_minutes: int | None = None,
    is_tour: bool = False,
) -> bool:
    """A booking occupies [scheduled_at - buffer, scheduled_at + duration + buffer]
    — duration_minutes lets a long booking (a multi-hour tour, say) actually
    block that whole window instead of just a flat buffer around its start
    time, which would let someone else book the driver for the middle of a
    trip they haven't returned from yet. Falls back to buffer-only (duration
    treated as 0) when duration_minutes is unknown — the old behavior,
    unchanged, for bookings that don't carry a known duration (dowieziemycie.pl's
    map-based flow doesn't compute one today). A tour longer than 6 hours
    blocks its whole day (busy_window).

    Blocks the slot once the number of overlapping committed bookings reaches
    the size of the driver pool, not on the first overlap — a single driver
    (today's real fleet) still blocks on the very first overlap, same as
    before, but this scales correctly if a second driver/vehicle is ever
    added. Counted across every site's bookings, not just this one's:
    apps.fleet.Driver has no site of its own (see OpenBookingsListView /
    AllBookingsListView) — the same driver pool serves both brands, so a
    driver committed to a transfer247.pl ride at 14:00 is just as
    unavailable for a dowieziemycie.pl ride at 14:30."""
    from apps.fleet.models import Driver

    buffer_minutes = BookingSettings.for_site(site).driver_buffer_minutes
    buffer = timedelta(minutes=buffer_minutes)
    new_start, new_end = busy_window(scheduled_at, duration_minutes, is_tour, buffer)

    qs = Booking.objects.filter(status__in=COMMITTED_STATUSES)
    if exclude_booking_id is not None:
        qs = qs.exclude(id=exclude_booking_id)

    overlapping = 0
    for existing in qs.only("scheduled_at", "duration_minutes", "tour_id"):
        existing_start, existing_end = busy_window(
            existing.scheduled_at, existing.duration_minutes, existing.tour_id is not None, buffer,
        )
        if new_start < existing_end and existing_start < new_end:
            overlapping += 1

    driver_count = max(Driver.objects.count(), 1)
    return overlapping >= driver_count


DAYS_OFF_ERRORS = {
    "pl": "W tym terminie nie pracujemy. Wybierz prosimy inną datę.",
    "en": "We are closed on this date. Please choose another day.",
    "de": "An diesem Tag arbeiten wir nicht. Bitte wählen Sie ein anderes Datum.",
}


def assert_not_day_off(scheduled_at, site: str, language: str = "pl") -> None:
    """Rejects a ride on a day covered by an active DaysOff period."""
    day = timezone.localtime(scheduled_at).date()
    if DaysOff.current_for_site(site).filter(date_from__lte=day, date_to__gte=day).exists():
        raise serializers.ValidationError(DAYS_OFF_ERRORS.get(language, DAYS_OFF_ERRORS["pl"]))


def assert_bookings_open(site: str) -> None:
    """Used by both booking-creation serializers — the only thing that
    should ever block all new bookings is the admin's explicit
    BookingSettings.bookings_paused switch (see AvailabilityView for the
    same rule on the read side). A driver's live status is not a valid
    reason: a booking can be made weeks before whichever driver ends up
    assigned is actually on shift."""
    if BookingSettings.for_site(site).bookings_paused:
        raise serializers.ValidationError(
            "Obecnie nie przyjmujemy nowych rezerwacji — spróbuj ponownie później albo zadzwoń do nas."
        )
