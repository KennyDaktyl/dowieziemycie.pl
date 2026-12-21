from datetime import timedelta
from unittest.mock import patch

from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import Customer
from apps.fleet.models import Driver, Vehicle

VALID_BOOKING = {
    "pickup_address": "Rybna",
    "pickup_lat": 50.05,
    "pickup_lng": 19.65,
    "dropoff_address": "Kraków",
    "dropoff_lat": 50.06,
    "dropoff_lng": 19.94,
}


class BookingAvailabilityGateTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.customer = Customer.objects.create(phone="+48500222333")
        token = str(RefreshToken.for_user(self.customer).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def _post_booking(self):
        body = {**VALID_BOOKING, "scheduled_at": (timezone.now() + timedelta(hours=3)).isoformat()}
        return self.client.post("/api/bookings/", body, format="json")

    def test_captures_customer_name_and_email(self):
        body = {
            **VALID_BOOKING,
            "scheduled_at": (timezone.now() + timedelta(hours=3)).isoformat(),
            "customer_name": "Anna Nowak",
            "customer_email": "anna@example.com",
        }
        res = self.client.post("/api/bookings/", body, format="json")
        self.assertEqual(res.status_code, 201)
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.name, "Anna Nowak")
        self.assertEqual(self.customer.email, "anna@example.com")

    def test_referral_source_is_saved_and_shown_in_dispatcher_email(self):
        from django.core import mail

        from .models import Booking, BookingSettings

        settings_row = BookingSettings.for_site("dowieziemycie")
        settings_row.dispatcher_email = "dyspozytor@example.com"
        settings_row.save(update_fields=["dispatcher_email"])
        body = {
            **VALID_BOOKING,
            "scheduled_at": (timezone.now() + timedelta(hours=3)).isoformat(),
            "referral_source": "google_ads",
        }
        res = self.client.post("/api/bookings/", body, format="json")
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(Booking.objects.get(id=res.data["id"]).referral_source, "google_ads")
        self.assertIn("Skąd o nas wie: Reklama Google.", mail.outbox[-1].body)

    def test_referral_source_is_optional_and_validated(self):
        res = self._post_booking()
        self.assertEqual(res.status_code, 201)
        body = {
            **VALID_BOOKING,
            "scheduled_at": (timezone.now() + timedelta(days=2)).isoformat(),
            "referral_source": "tiktok",
        }
        res = self.client.post("/api/bookings/", body, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("referral_source", res.data)

    def test_long_geocoder_address_is_shortened_not_rejected(self):
        # Same Nominatim over-length label that 400'd transfer247.pl's catalog
        # flow — the geo-priced flow shares the 200-char column.
        long_label = "Międzynarodowy Port Lotniczy Katowice im. Wojciecha Korfantego w Pyrzowicach, " + (
            "Autostrada Bursztynowa, Kolonia Niwy, Ożarowice, gmina Ożarowice, powiat tarnogórski, "
            "Górnośląsko-Zagłębiowska Metropolia, województwo śląskie, 42-625, Polska"
        )
        self.assertGreater(len(long_label), 200)
        body = {
            **VALID_BOOKING,
            "scheduled_at": (timezone.now() + timedelta(hours=3)).isoformat(),
            "pickup_address": long_label,
        }
        res = self.client.post("/api/bookings/", body, format="json")
        self.assertEqual(res.status_code, 201, res.data)
        self.assertLessEqual(len(res.data["pickup_address"]), 200)

    def test_allows_booking_with_no_drivers_at_all(self):
        # A booking can be made weeks before whichever driver ends up
        # assigned is even on shift — driver status was never the right
        # signal for whether new bookings should be accepted.
        res = self._post_booking()
        self.assertEqual(res.status_code, 201)

    def test_rejects_more_passengers_than_active_fleet_seats(self):
        Vehicle.objects.update(is_active=False)
        Vehicle.objects.create(name="Toyota Auris Hybrid", plate="KR12345", seats=4, is_active=True)
        body = {
            **VALID_BOOKING,
            "scheduled_at": (timezone.now() + timedelta(hours=3)).isoformat(),
            "passenger_count": 5,
        }
        res = self.client.post("/api/bookings/", body, format="json")
        self.assertEqual(res.status_code, 400)

    def test_allows_booking_when_all_drivers_offline(self):
        Driver.objects.create(
            user=User.objects.create_user(username="vacationdriver"),
            name="On vacation", status=Driver.Status.OFFLINE,
        )
        res = self._post_booking()
        self.assertEqual(res.status_code, 201)

    def test_allows_booking_when_a_driver_is_on(self):
        Driver.objects.create(
            user=User.objects.create_user(username="ondutydriver"),
            name="On duty", status=Driver.Status.DOSTEPNY,
        )
        res = self._post_booking()
        self.assertEqual(res.status_code, 201)

    def test_rejects_booking_when_bookings_paused_for_the_site(self):
        from .models import BookingSettings

        settings_row = BookingSettings.for_site("dowieziemycie")
        settings_row.bookings_paused = True
        settings_row.save(update_fields=["bookings_paused"])

        res = self._post_booking()
        self.assertEqual(res.status_code, 400)

    def test_booking_is_stamped_with_site_from_x_site_header(self):
        Driver.objects.create(
            user=User.objects.create_user(username="ondutydriver2"),
            name="On duty", status=Driver.Status.DOSTEPNY,
        )
        body = {**VALID_BOOKING, "scheduled_at": (timezone.now() + timedelta(hours=3)).isoformat()}
        res = self.client.post("/api/bookings/", body, format="json", HTTP_X_SITE="transfer247")
        self.assertEqual(res.status_code, 201)

        from .models import Booking

        self.assertEqual(Booking.objects.get(id=res.data["id"]).site, "transfer247")

    def test_booking_defaults_to_dowieziemycie_without_x_site_header(self):
        Driver.objects.create(
            user=User.objects.create_user(username="ondutydriver3"),
            name="On duty", status=Driver.Status.DOSTEPNY,
        )
        res = self._post_booking()
        self.assertEqual(res.status_code, 201)

        from .models import Booking

        self.assertEqual(Booking.objects.get(id=res.data["id"]).site, "dowieziemycie")


class TimeSlotConflictTests(TestCase):
    """A NOWA booking doesn't occupy a time slot — only a committed one
    (POTWIERDZONA or later) does. See apps.bookings.availability."""

    def setUp(self):
        from .models import Booking

        self.client = APIClient()
        Driver.objects.create(
            user=User.objects.create_user(username="onduty"), name="On duty", status=Driver.Status.DOSTEPNY,
        )
        self.customer = Customer.objects.create(phone="+48500222333")
        token = str(RefreshToken.for_user(self.customer).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.Booking = Booking

    def _post_booking(self, scheduled_at):
        body = {**VALID_BOOKING, "scheduled_at": scheduled_at.isoformat()}
        return self.client.post("/api/bookings/", body, format="json")

    def test_rejects_new_booking_within_buffer_of_a_confirmed_one(self):
        anchor = timezone.now() + timedelta(hours=5)
        other_customer = Customer.objects.create(phone="+48500999888")
        self.Booking.objects.create(
            customer=other_customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=anchor, status=self.Booking.Status.POTWIERDZONA,
        )
        res = self._post_booking(anchor + timedelta(minutes=15))
        self.assertEqual(res.status_code, 400)

    def test_tour_over_six_hours_blocks_its_whole_day_both_ways(self):
        from datetime import datetime

        from apps.content.models import Tour

        from .availability import has_conflicting_booking

        def at(day, hour):
            return timezone.make_aware(datetime(2027, 7, day, hour))

        def blocked(when, **kwargs):
            return has_conflicting_booking(when, site="transfer247", **kwargs)

        tour = Tour.objects.create(slug="long-day", site="transfer247", title_pl="x", title_en="x")
        booking = self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y", site="transfer247", tour=tour,
            scheduled_at=at(10, 10), duration_minutes=480, status=self.Booking.Status.POTWIERDZONA,
        )
        self.assertTrue(blocked(at(10, 3)))
        self.assertTrue(blocked(at(10, 22)))
        self.assertFalse(blocked(at(9, 20)))
        self.assertFalse(blocked(at(11, 5)))
        # exactly 6 hours is not "over": only the tour itself and the buffer
        self.Booking.objects.filter(pk=booking.pk).update(duration_minutes=360)
        self.assertFalse(blocked(at(10, 3)))
        self.assertTrue(blocked(at(10, 15)))
        self.assertFalse(blocked(at(10, 19)))
        # a long ride (not a tour) never takes the whole day, a new long tour does
        self.Booking.objects.filter(pk=booking.pk).update(tour=None, duration_minutes=60, scheduled_at=at(10, 20))
        self.assertFalse(blocked(at(10, 8), duration_minutes=510))
        self.assertTrue(blocked(at(10, 8), duration_minutes=480, is_tour=True))

    def test_allows_new_booking_outside_the_buffer(self):
        anchor = timezone.now() + timedelta(hours=5)
        other_customer = Customer.objects.create(phone="+48500999888")
        self.Booking.objects.create(
            customer=other_customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=anchor, status=self.Booking.Status.POTWIERDZONA,
        )
        res = self._post_booking(anchor + timedelta(hours=3))
        self.assertEqual(res.status_code, 201)

    def test_an_unconfirmed_nowa_booking_does_not_block_the_slot(self):
        anchor = timezone.now() + timedelta(hours=5)
        other_customer = Customer.objects.create(phone="+48500999888")
        self.Booking.objects.create(
            customer=other_customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=anchor, status=self.Booking.Status.NOWA,
        )
        res = self._post_booking(anchor + timedelta(minutes=15))
        self.assertEqual(res.status_code, 201)


class DurationAwareConflictTests(TestCase):
    """A long booking (e.g. a multi-hour tour) must block its whole busy
    window, not just a flat buffer around its start time — otherwise
    someone could book the same driver for the middle of a trip they
    haven't returned from yet. See apps.bookings.availability."""

    def setUp(self):
        from .models import Booking

        self.customer = Customer.objects.create(phone="+48500222333")
        self.Booking = Booking

    def test_a_long_existing_booking_blocks_a_new_one_well_after_its_start_time(self):
        from .availability import has_conflicting_booking

        anchor = timezone.now() + timedelta(hours=5)
        self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=anchor, status=self.Booking.Status.POTWIERDZONA, duration_minutes=360,  # 6h tour
        )
        # 4 hours after the tour started — well past the old flat 60-minute
        # buffer, but still inside the tour's actual 6-hour busy window.
        self.assertTrue(
            has_conflicting_booking(anchor + timedelta(hours=4), site="dowieziemycie", duration_minutes=None)
        )

    def test_a_short_existing_booking_does_not_block_hours_later(self):
        from .availability import has_conflicting_booking

        anchor = timezone.now() + timedelta(hours=5)
        self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=anchor, status=self.Booking.Status.POTWIERDZONA, duration_minutes=25,  # airport transfer
        )
        self.assertFalse(
            has_conflicting_booking(anchor + timedelta(hours=4), site="dowieziemycie", duration_minutes=None)
        )

    def test_a_new_long_booking_is_rejected_if_it_would_overlap_a_later_one(self):
        from .availability import has_conflicting_booking

        anchor = timezone.now() + timedelta(hours=5)
        self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=anchor + timedelta(hours=3), status=self.Booking.Status.POTWIERDZONA,
        )
        # A 4-hour tour starting now would still be running when the other
        # booking (3h from now) is due.
        self.assertTrue(has_conflicting_booking(anchor, site="dowieziemycie", duration_minutes=240))

    def test_a_second_driver_absorbs_an_overlap_the_first_alone_could_not(self):
        from .availability import has_conflicting_booking

        Driver.objects.create(user=User.objects.create_user(username="fleetdrivera"), name="Driver A")
        Driver.objects.create(user=User.objects.create_user(username="fleetdriverb"), name="Driver B")

        anchor = timezone.now() + timedelta(hours=5)
        self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=anchor, status=self.Booking.Status.POTWIERDZONA,
        )
        # One booking already overlaps this slot, but there are two drivers
        # in the fleet — the second one can still take it.
        self.assertFalse(has_conflicting_booking(anchor, site="dowieziemycie", duration_minutes=None))

        # A second overlapping booking now exhausts both drivers' capacity.
        self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=anchor, status=self.Booking.Status.OPLACONA,
        )
        self.assertTrue(has_conflicting_booking(anchor, site="dowieziemycie", duration_minutes=None))

    def test_conflict_check_counts_committed_bookings_across_both_sites(self):
        from .availability import has_conflicting_booking

        Driver.objects.create(user=User.objects.create_user(username="fleetdriverc"), name="Driver C")

        anchor = timezone.now() + timedelta(hours=5)
        self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=anchor, status=self.Booking.Status.POTWIERDZONA, site="transfer247",
        )
        # Single shared driver pool (apps.fleet.Driver has no site of its
        # own) — a commitment on transfer247.pl blocks the same slot on
        # dowieziemycie.pl too, since it'd be the same one driver either way.
        self.assertTrue(has_conflicting_booking(anchor, site="dowieziemycie", duration_minutes=None))


class ConfirmAndPayWorkflowTests(TestCase):
    def setUp(self):
        from .models import Booking

        self.client = APIClient()
        Driver.objects.create(
            user=User.objects.create_user(username="onduty"), name="On duty", status=Driver.Status.DOSTEPNY,
        )
        self.customer = Customer.objects.create(phone="+48500222333")
        token = str(RefreshToken.for_user(self.customer).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.Booking = Booking

    def _create_booking(self):
        body = {**VALID_BOOKING, "scheduled_at": (timezone.now() + timedelta(hours=5)).isoformat()}
        res = self.client.post("/api/bookings/", body, format="json")
        self.assertEqual(res.status_code, 201)
        return self.Booking.objects.get(id=res.data["id"])

    def test_confirm_sets_deadline_and_deposit(self):
        from .services import confirm_booking

        booking = self._create_booking()
        confirm_booking(booking, price=123)
        booking.refresh_from_db()
        self.assertEqual(booking.status, self.Booking.Status.POTWIERDZONA)
        self.assertEqual(booking.price, 123)
        self.assertIsNotNone(booking.payment_deadline)
        # default rule: 100 zł / 25 EUR, never more than 50% of the price, whole units
        self.assertEqual(booking.deposit_amount, 62)  # 50% of 123 = 61.5 -> 62
        self.assertEqual(booking.deposit_amount_eur, 14)  # no EUR price: 123 / 4.30 = 28.60 -> 50% = 14.30 -> 14

    @override_settings(STRIPE_SECRET_KEY="sk_test_fake", STRIPE_PUBLISHABLE_KEY="pk_test_fake")
    def test_create_payment_intent_succeeds(self):
        from types import SimpleNamespace

        from .models import Payment
        from .services import confirm_booking

        booking = self._create_booking()
        confirm_booking(booking, price=123)

        fake_intent = SimpleNamespace(id="pi_fake123", client_secret="pi_fake123_secret")
        with patch("apps.bookings.payments.stripe.PaymentIntent.create", return_value=fake_intent):
            res = self.client.post(f"/api/bookings/{booking.id}/create-payment-intent/")

        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["client_secret"], "pi_fake123_secret")
        self.assertEqual(res.data["publishable_key"], "pk_test_fake")
        payment = Payment.objects.get(booking=booking)
        self.assertEqual(payment.stripe_payment_intent_id, "pi_fake123")
        self.assertEqual(payment.status, Payment.Status.PENDING)
        booking.refresh_from_db()
        self.assertEqual(booking.status, self.Booking.Status.POTWIERDZONA)  # webhook flips this, not this call

    @override_settings(STRIPE_SECRET_KEY="sk_test_fake", STRIPE_PUBLISHABLE_KEY="pk_test_fake")
    def test_create_payment_intent_kind_full_charges_the_whole_price(self):
        from types import SimpleNamespace

        from .models import Payment
        from .services import confirm_booking

        booking = self._create_booking()
        confirm_booking(booking, price=349, deposit_amount=50)

        fake_intent = SimpleNamespace(id="pi_full123", client_secret="pi_full123_secret")
        with patch("apps.bookings.payments.stripe.PaymentIntent.create", return_value=fake_intent) as mock_create:
            res = self.client.post(f"/api/bookings/{booking.id}/create-payment-intent/", {"kind": "full"})

        self.assertEqual(res.status_code, 200)
        self.assertEqual(mock_create.call_args.kwargs["amount"], 34900)  # 349.00 zł in grosze
        payment = Payment.objects.get(booking=booking)
        self.assertEqual(payment.kind, Payment.Kind.FULL)
        self.assertEqual(payment.amount, 349)

    def test_create_payment_intent_kind_remainder_requires_a_deposit_first(self):
        from .services import confirm_booking

        booking = self._create_booking()
        confirm_booking(booking, price=349, deposit_amount=50)
        # Still POTWIERDZONA — no deposit paid yet, nothing to "top up".
        res = self.client.post(f"/api/bookings/{booking.id}/create-payment-intent/", {"kind": "remainder"})
        self.assertEqual(res.status_code, 409)

    @override_settings(STRIPE_SECRET_KEY="sk_test_fake", STRIPE_PUBLISHABLE_KEY="pk_test_fake")
    def test_create_payment_intent_kind_remainder_charges_the_outstanding_balance(self):
        from types import SimpleNamespace

        from .models import Payment
        from .services import confirm_booking, mark_deposit_paid

        booking = self._create_booking()
        confirm_booking(booking, price=349, deposit_amount=50)
        mark_deposit_paid(booking.id)  # simulates the webhook after the deposit lands

        fake_intent = SimpleNamespace(id="pi_rem123", client_secret="pi_rem123_secret")
        with patch("apps.bookings.payments.stripe.PaymentIntent.create", return_value=fake_intent):
            res = self.client.post(f"/api/bookings/{booking.id}/create-payment-intent/", {"kind": "remainder"})

        self.assertEqual(res.status_code, 200)
        payment = Payment.objects.get(booking=booking, kind=Payment.Kind.REMAINDER)
        self.assertEqual(payment.amount, 299)  # 349 - 50

    @override_settings(STRIPE_SECRET_KEY="", STRIPE_PUBLISHABLE_KEY="")
    def test_create_payment_intent_returns_503_when_stripe_not_configured(self):
        from .services import confirm_booking

        booking = self._create_booking()
        confirm_booking(booking)

        res = self.client.post(f"/api/bookings/{booking.id}/create-payment-intent/")
        self.assertEqual(res.status_code, 503)

    @override_settings(STRIPE_SECRET_KEY="sk_test_fake", STRIPE_PUBLISHABLE_KEY="pk_test_fake")
    def test_create_payment_intent_in_eur_uses_the_eur_deposit_default_rule(self):
        from types import SimpleNamespace

        from .models import Payment
        from .services import confirm_booking

        booking = self._create_booking()
        booking.price_eur = 20  # matches the real balice-krakow ratio (89 PLN / 20 EUR)
        booking.save(update_fields=["price_eur"])
        confirm_booking(booking, price=89, deposit_amount=50)

        fake_intent = SimpleNamespace(id="pi_eur123", client_secret="pi_eur123_secret")
        with patch("apps.bookings.payments.stripe.PaymentIntent.create", return_value=fake_intent) as mock_create:
            res = self.client.post(
                f"/api/bookings/{booking.id}/create-payment-intent/", {"kind": "deposit", "currency": "eur"},
            )

        self.assertEqual(res.status_code, 200)
        self.assertEqual(mock_create.call_args.kwargs["currency"], "eur")
        # no EUR deposit set -> default rule: min(25 EUR, 50% of the 20 EUR price) = 10 EUR
        self.assertEqual(mock_create.call_args.kwargs["amount"], 1000)
        self.assertNotIn("blik", mock_create.call_args.kwargs["payment_method_types"])
        payment = Payment.objects.get(booking=booking)
        self.assertEqual(payment.currency, Payment.Currency.EUR)
        self.assertEqual(str(payment.amount), "10.00")

    @override_settings(STRIPE_SECRET_KEY="sk_test_fake", STRIPE_PUBLISHABLE_KEY="pk_test_fake")
    def test_create_payment_intent_in_eur_rejected_without_a_price_eur_snapshot(self):
        from .services import confirm_booking

        booking = self._create_booking()  # map-priced booking — price_eur is never set
        confirm_booking(booking, price=89, deposit_amount=50)

        res = self.client.post(
            f"/api/bookings/{booking.id}/create-payment-intent/", {"kind": "deposit", "currency": "eur"},
        )
        self.assertEqual(res.status_code, 400)

    def test_create_payment_intent_rejects_after_deadline_without_canceling(self):
        """validate_payable() only rejects — it no longer auto-cancels on an
        expired deadline. That's expire_unpaid_bookings's job (a periodic
        sweep), not something the payment attempt itself should trigger."""
        from .services import confirm_booking

        booking = self._create_booking()
        confirm_booking(booking)
        booking.payment_deadline = timezone.now() - timedelta(minutes=1)
        booking.save(update_fields=["payment_deadline"])

        res = self.client.post(f"/api/bookings/{booking.id}/create-payment-intent/")
        self.assertEqual(res.status_code, 409)
        booking.refresh_from_db()
        self.assertEqual(booking.status, self.Booking.Status.POTWIERDZONA)

    def test_mark_deposit_paid_transitions_to_oplacona_and_is_idempotent(self):
        from .services import confirm_booking, mark_deposit_paid

        booking = self._create_booking()
        confirm_booking(booking)

        mark_deposit_paid(booking.id)
        booking.refresh_from_db()
        self.assertEqual(booking.status, self.Booking.Status.OPLACONA)
        first_paid_at = booking.paid_at
        self.assertIsNotNone(first_paid_at)

        # Stripe can redeliver the same event — must not error or re-stamp paid_at.
        mark_deposit_paid(booking.id)
        booking.refresh_from_db()
        self.assertEqual(booking.status, self.Booking.Status.OPLACONA)
        self.assertEqual(booking.paid_at, first_paid_at)

    def test_confirm_rejects_a_second_booking_already_confirmed_for_the_same_slot(self):
        """confirm_booking() itself is the first line of defense — a second
        booking for an overlapping slot can't be confirmed once one is
        already locked in."""
        from .services import BookingConfirmError, confirm_booking

        booking_a = self._create_booking()
        confirm_booking(booking_a)

        other_customer = Customer.objects.create(phone="+48500999888")
        booking_b = self.Booking.objects.create(
            customer=other_customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=booking_a.scheduled_at, status=self.Booking.Status.NOWA,
        )
        with self.assertRaises(BookingConfirmError):
            confirm_booking(booking_b)

    def test_create_payment_intent_rejects_when_slot_was_taken_by_another_confirmed_booking_meanwhile(self):
        """Defense in depth at the payment layer: even if two bookings
        somehow both ended up POTWIERDZONA for an overlapping slot (data
        fix, manual override, a bug elsewhere), starting a payment for the
        second one must still catch the conflict rather than trust the
        status alone — and must reject *before* any card gets charged."""
        from .services import confirm_booking

        booking_a = self._create_booking()
        confirm_booking(booking_a)

        other_customer = Customer.objects.create(phone="+48500999888")
        booking_b = self.Booking.objects.create(
            customer=other_customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=booking_a.scheduled_at, status=self.Booking.Status.POTWIERDZONA,
            payment_deadline=timezone.now() + timedelta(minutes=60),
        )

        other_token = str(RefreshToken.for_user(other_customer).access_token)
        other_client = APIClient()
        other_client.credentials(HTTP_AUTHORIZATION=f"Bearer {other_token}")
        res = other_client.post(f"/api/bookings/{booking_b.id}/create-payment-intent/")
        self.assertEqual(res.status_code, 409)
        booking_b.refresh_from_db()
        self.assertEqual(booking_b.status, self.Booking.Status.POTWIERDZONA)

    def test_create_payment_intent_requires_confirmation_first(self):
        booking = self._create_booking()
        res = self.client.post(f"/api/bookings/{booking.id}/create-payment-intent/")
        self.assertEqual(res.status_code, 409)


class CancelMyBookingTests(TestCase):
    def setUp(self):
        from .models import Booking

        self.client = APIClient()
        self.customer = Customer.objects.create(phone="+48500222333")
        token = str(RefreshToken.for_user(self.customer).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.Booking = Booking

    def test_customer_can_cancel_own_booking_for_free(self):
        booking = self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now() + timedelta(hours=5), status=self.Booking.Status.POTWIERDZONA,
        )
        res = self.client.post(f"/api/bookings/{booking.id}/cancel/")
        self.assertEqual(res.status_code, 200)
        booking.refresh_from_db()
        self.assertEqual(booking.status, self.Booking.Status.ANULOWANA)

    def test_cancel_frees_an_assigned_driver(self):
        driver = Driver.objects.create(
            user=User.objects.create_user(username="cancel-driver"), name="D",
            status=Driver.Status.JADACY_PO_KLIENTA,
        )
        booking = self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now() + timedelta(hours=5), status=self.Booking.Status.KIEROWCA_W_DRODZE,
            assigned_driver=driver,
        )
        res = self.client.post(f"/api/bookings/{booking.id}/cancel/")
        self.assertEqual(res.status_code, 200)
        driver.refresh_from_db()
        self.assertEqual(driver.status, Driver.Status.DOSTEPNY)

    def test_cannot_cancel_someone_elses_booking(self):
        other = Customer.objects.create(phone="+48500333444")
        booking = self.Booking.objects.create(
            customer=other, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now() + timedelta(hours=5), status=self.Booking.Status.POTWIERDZONA,
        )
        res = self.client.post(f"/api/bookings/{booking.id}/cancel/")
        self.assertEqual(res.status_code, 404)

    def test_cannot_cancel_already_finished_booking(self):
        booking = self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now(), status=self.Booking.Status.ZAKONCZONA,
        )
        res = self.client.post(f"/api/bookings/{booking.id}/cancel/")
        self.assertEqual(res.status_code, 409)


class BookingDriverPositionTests(TestCase):
    def setUp(self):
        from .models import Booking

        self.client = APIClient()
        self.customer = Customer.objects.create(phone="+48500222333")
        token = str(RefreshToken.for_user(self.customer).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.Booking = Booking

    def test_returns_driver_position_when_available(self):
        driver = Driver.objects.create(
            user=User.objects.create_user(username="pos-driver"), name="D",
            current_lat="50.061400", current_lng="19.936600",
        )
        booking = self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now() + timedelta(hours=5), status=self.Booking.Status.KIEROWCA_W_DRODZE,
            assigned_driver=driver,
        )
        res = self.client.get(f"/api/bookings/{booking.id}/driver-position/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(str(res.data["lat"]), "50.061400")
        self.assertEqual(str(res.data["lng"]), "19.936600")

    def test_returns_nulls_when_no_driver_assigned(self):
        booking = self.Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now() + timedelta(hours=5), status=self.Booking.Status.OPLACONA,
        )
        res = self.client.get(f"/api/bookings/{booking.id}/driver-position/")
        self.assertEqual(res.status_code, 200)
        self.assertIsNone(res.data["lat"])

    def test_cannot_see_someone_elses_booking_driver_position(self):
        other = Customer.objects.create(phone="+48500333444")
        booking = self.Booking.objects.create(
            customer=other, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now() + timedelta(hours=5), status=self.Booking.Status.KIEROWCA_W_DRODZE,
        )
        res = self.client.get(f"/api/bookings/{booking.id}/driver-position/")
        self.assertEqual(res.status_code, 404)


class StripeWebhookTests(TestCase):
    def setUp(self):
        from .models import Booking, Payment

        self.client = APIClient()
        self.customer = Customer.objects.create(phone="+48500222333")
        self.booking = Booking.objects.create(
            customer=self.customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now() + timedelta(hours=5),
            status=Booking.Status.POTWIERDZONA, deposit_amount=50,
            payment_deadline=timezone.now() + timedelta(minutes=60),
        )
        self.payment = Payment.objects.create(
            booking=self.booking, kind=Payment.Kind.DEPOSIT, amount=50,
            stripe_payment_intent_id="pi_fake123",
        )
        self.Booking = Booking
        self.Payment = Payment

    def _fake_event(self, event_type):
        return {"type": event_type, "data": {"object": {"id": "pi_fake123"}}}

    def test_rejects_invalid_signature(self):
        import stripe

        with patch(
            "apps.bookings.views.stripe.Webhook.construct_event",
            side_effect=stripe.SignatureVerificationError("bad sig", "sig_header"),
        ):
            res = self.client.post(
                "/api/payments/stripe-webhook/", data=b"{}", content_type="application/json",
                HTTP_STRIPE_SIGNATURE="bad",
            )
        self.assertEqual(res.status_code, 400)

    def test_succeeded_event_marks_payment_and_booking_paid(self):
        with patch(
            "apps.bookings.views.stripe.Webhook.construct_event",
            return_value=self._fake_event("payment_intent.succeeded"),
        ):
            res = self.client.post(
                "/api/payments/stripe-webhook/", data=b"{}", content_type="application/json",
                HTTP_STRIPE_SIGNATURE="valid",
            )
        self.assertEqual(res.status_code, 200)
        self.payment.refresh_from_db()
        self.booking.refresh_from_db()
        self.assertEqual(self.payment.status, self.Payment.Status.SUCCEEDED)
        self.assertEqual(self.booking.status, self.Booking.Status.OPLACONA)

    def test_succeeded_event_for_full_payment_marks_booking_fully_paid(self):
        self.booking.price = 349
        self.booking.save(update_fields=["price"])
        full_payment = self.Payment.objects.create(
            booking=self.booking, kind=self.Payment.Kind.FULL, amount=349,
            stripe_payment_intent_id="pi_full456",
        )
        with patch(
            "apps.bookings.views.stripe.Webhook.construct_event",
            return_value={"type": "payment_intent.succeeded", "data": {"object": {"id": "pi_full456"}}},
        ):
            res = self.client.post(
                "/api/payments/stripe-webhook/", data=b"{}", content_type="application/json",
                HTTP_STRIPE_SIGNATURE="valid",
            )
        self.assertEqual(res.status_code, 200)
        full_payment.refresh_from_db()
        self.booking.refresh_from_db()
        self.assertEqual(full_payment.status, self.Payment.Status.SUCCEEDED)
        self.assertEqual(self.booking.status, self.Booking.Status.OPLACONA)
        self.assertIsNotNone(self.booking.paid_at)
        self.assertIsNotNone(self.booking.remainder_paid_at)

    def test_succeeded_event_for_remainder_payment_settles_the_balance_without_changing_status(self):
        self.booking.status = self.Booking.Status.W_TRAKCIE
        self.booking.price = 349
        self.booking.paid_at = timezone.now()
        self.booking.save(update_fields=["status", "price", "paid_at"])
        remainder_payment = self.Payment.objects.create(
            booking=self.booking, kind=self.Payment.Kind.REMAINDER, amount=299,
            stripe_payment_intent_id="pi_rem456",
        )
        with patch(
            "apps.bookings.views.stripe.Webhook.construct_event",
            return_value={"type": "payment_intent.succeeded", "data": {"object": {"id": "pi_rem456"}}},
        ):
            res = self.client.post(
                "/api/payments/stripe-webhook/", data=b"{}", content_type="application/json",
                HTTP_STRIPE_SIGNATURE="valid",
            )
        self.assertEqual(res.status_code, 200)
        remainder_payment.refresh_from_db()
        self.booking.refresh_from_db()
        self.assertEqual(remainder_payment.status, self.Payment.Status.SUCCEEDED)
        self.assertEqual(self.booking.status, self.Booking.Status.W_TRAKCIE)  # unchanged
        self.assertIsNotNone(self.booking.remainder_paid_at)

    def test_succeeded_event_is_idempotent_on_redelivery(self):
        with patch(
            "apps.bookings.views.stripe.Webhook.construct_event",
            return_value=self._fake_event("payment_intent.succeeded"),
        ):
            self.client.post(
                "/api/payments/stripe-webhook/", data=b"{}", content_type="application/json",
                HTTP_STRIPE_SIGNATURE="valid",
            )
            self.booking.refresh_from_db()
            first_paid_at = self.booking.paid_at

            res = self.client.post(
                "/api/payments/stripe-webhook/", data=b"{}", content_type="application/json",
                HTTP_STRIPE_SIGNATURE="valid",
            )
        self.assertEqual(res.status_code, 200)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.paid_at, first_paid_at)

    def test_failed_event_marks_payment_failed_without_touching_booking(self):
        with patch(
            "apps.bookings.views.stripe.Webhook.construct_event",
            return_value=self._fake_event("payment_intent.payment_failed"),
        ):
            res = self.client.post(
                "/api/payments/stripe-webhook/", data=b"{}", content_type="application/json",
                HTTP_STRIPE_SIGNATURE="valid",
            )
        self.assertEqual(res.status_code, 200)
        self.payment.refresh_from_db()
        self.booking.refresh_from_db()
        self.assertEqual(self.payment.status, self.Payment.Status.FAILED)
        self.assertEqual(self.booking.status, self.Booking.Status.POTWIERDZONA)


class ExpireUnpaidBookingsCommandTests(TestCase):
    def test_cancels_overdue_confirmed_bookings_only(self):
        from django.core.management import call_command

        from .models import Booking

        customer = Customer.objects.create(phone="+48500222333")
        overdue = Booking.objects.create(
            customer=customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now() + timedelta(hours=5),
            status=Booking.Status.POTWIERDZONA,
            payment_deadline=timezone.now() - timedelta(minutes=1),
        )
        not_yet_due = Booking.objects.create(
            customer=customer, pickup_address="X", dropoff_address="Y",
            scheduled_at=timezone.now() + timedelta(hours=6),
            status=Booking.Status.POTWIERDZONA,
            payment_deadline=timezone.now() + timedelta(minutes=30),
        )

        call_command("expire_unpaid_bookings")

        overdue.refresh_from_db()
        not_yet_due.refresh_from_db()
        self.assertEqual(overdue.status, Booking.Status.ANULOWANA)
        self.assertEqual(not_yet_due.status, Booking.Status.POTWIERDZONA)


class CatalogBookingCreateViewTests(TestCase):
    def setUp(self):
        from apps.content.models import FixedRoute, FixedRouteVehiclePrice, Tour, TourVehiclePrice
        from apps.fleet.models import Vehicle

        self.client = APIClient()
        self.customer = Customer.objects.create(phone="+48500222333")
        token = str(RefreshToken.for_user(self.customer).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        self.vehicle = Vehicle.objects.create(name="Toyota Auris Hybrid", plate="KR12345", seats=4)
        self.other_vehicle = Vehicle.objects.create(name="Mercedes V", plate="KR67890")

        self.route = FixedRoute.objects.create(
            site="transfer247", slug="test-balice-krakow", name_pl="Balice → Kraków", name_en="Balice → Kraków",
            duration_minutes=45,
        )
        FixedRouteVehiclePrice.objects.create(
            route=self.route, vehicle=self.vehicle, price="180.00", price_eur="40.00",
        )

        self.tour = Tour.objects.create(
            site="transfer247", slug="test-wieliczka", title_pl="Wieliczka", title_en="Wieliczka",
        )
        TourVehiclePrice.objects.create(tour=self.tour, vehicle=self.vehicle, price="350.00")

    def _post(self, **overrides):
        body = {
            "vehicle_id": self.vehicle.id,
            "scheduled_at": (timezone.now() + timedelta(days=3)).isoformat(),
            "passenger_count": 2,
            "pickup_details": "Hotel Wawel, ul. Poselska 22",
            "dropoff_details": "Lotnisko Balice, Terminal 1",
            **overrides,
        }
        return self.client.post("/api/bookings/catalog/", body, format="json", HTTP_X_SITE="transfer247")

    def test_books_a_fixed_route_with_price_from_the_catalog(self):
        res = self._post(fixed_route_slug=self.route.slug, child_seat_ages=[2, 7], bike_count=3)
        self.assertEqual(res.status_code, 201)
        self.assertEqual(str(res.data["price"]), "180.00")
        self.assertEqual(res.data["dropoff_address"], "Lotnisko Balice, Terminal 1")
        self.assertEqual(res.data["child_seat_ages"], [2, 7])
        self.assertEqual(res.data["bike_count"], 3)

        from .models import Booking

        booking = Booking.objects.get(id=res.data["id"])
        self.assertEqual(booking.fixed_route_id, self.route.id)
        self.assertEqual(booking.vehicle_id, self.vehicle.id)
        self.assertEqual(booking.pickup_address, "Hotel Wawel, ul. Poselska 22")
        self.assertEqual(booking.duration_minutes, 45)  # snapshotted from self.route
        self.assertEqual(str(booking.price_eur), "40.00")  # snapshotted from FixedRouteVehiclePrice
        self.assertEqual(booking.child_seat_ages, [2, 7])
        self.assertEqual(booking.bike_count, 3)

    # Verbatim Nominatim display_name for the top hit on "Międzynarodowy Port
    # Lotniczy Katowice" — 236 chars. Production returned 400 (81-byte
    # pickup_details max_length body) for every booking that picked it.
    KATOWICE_AIRPORT_LABEL = (
        "Międzynarodowy Port Lotniczy Katowice im. Wojciecha Korfantego w Pyrzowicach, Autostrada Bursztynowa, "
        "Kolonia Niwy, Ożarowice, gmina Ożarowice, powiat tarnogórski, Górnośląsko-Zagłębiowska Metropolia, "
        "województwo śląskie, 42-625, Polska"
    )

    def test_long_geocoder_address_is_shortened_not_rejected(self):
        self.assertGreater(len(self.KATOWICE_AIRPORT_LABEL), 200)
        res = self._post(fixed_route_slug=self.route.slug, pickup_details=self.KATOWICE_AIRPORT_LABEL)
        self.assertEqual(res.status_code, 201, res.data)
        from .models import Booking

        stored = Booking.objects.get(id=res.data["id"]).pickup_address
        self.assertLessEqual(len(stored), 200)
        self.assertTrue(self.KATOWICE_AIRPORT_LABEL.startswith(stored))
        self.assertTrue(stored.startswith("Międzynarodowy Port Lotniczy Katowice"))

    def test_rejects_more_passengers_than_the_vehicle_seats(self):
        res = self._post(fixed_route_slug=self.route.slug, passenger_count=5)  # self.vehicle only has 4 seats
        self.assertEqual(res.status_code, 400)

    def test_rejects_more_child_seats_than_passengers(self):
        res = self._post(fixed_route_slug=self.route.slug, passenger_count=1, child_seat_ages=[2, 7])
        self.assertEqual(res.status_code, 400)

    def test_rejects_more_than_four_bikes(self):
        res = self._post(fixed_route_slug=self.route.slug, bike_count=5)
        self.assertEqual(res.status_code, 400)

    def test_books_a_tour_with_price_from_the_catalog(self):
        res = self._post(tour_slug=self.tour.slug)
        self.assertEqual(res.status_code, 201)
        self.assertEqual(str(res.data["price"]), "350.00")

    def test_rejects_when_neither_route_nor_tour_given(self):
        res = self._post()
        self.assertEqual(res.status_code, 400)

    def test_rejects_when_both_route_and_tour_given(self):
        res = self._post(fixed_route_slug=self.route.slug, tour_slug=self.tour.slug)
        self.assertEqual(res.status_code, 400)

    def test_rejects_vehicle_not_offered_for_that_route(self):
        res = self._post(fixed_route_slug=self.route.slug, vehicle_id=self.other_vehicle.id)
        self.assertEqual(res.status_code, 400)

    def test_captures_customer_name_and_email(self):
        res = self._post(
            fixed_route_slug=self.route.slug, customer_name="Jan Kowalski", customer_email="jan@example.com",
        )
        self.assertEqual(res.status_code, 201)
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.name, "Jan Kowalski")
        self.assertEqual(self.customer.email, "jan@example.com")

    def test_rejects_when_bookings_paused(self):
        from .models import BookingSettings

        settings_row = BookingSettings.for_site("transfer247")
        settings_row.bookings_paused = True
        settings_row.save(update_fields=["bookings_paused"])

        res = self._post(fixed_route_slug=self.route.slug)
        self.assertEqual(res.status_code, 400)


class SiteAwareEmailTests(TestCase):
    """notify_customer_of_confirmation sends both SMS and email whenever the
    customer has an email on file, and picks the From address for the
    booking's own brand — see settings._email_account /
    apps.bookings.notifications._send_email."""

    def setUp(self):
        from .models import Booking

        self.customer = Customer.objects.create(phone="+48500222333", email="klient@example.com")
        self.Booking = Booking

    def _make_booking(self, site):
        return self.Booking.objects.create(
            customer=self.customer,
            site=site,
            pickup_address="Rybna",
            dropoff_address="Kraków",
            scheduled_at=timezone.now() + timedelta(hours=5),
            price=150,
            deposit_amount=50,
        )

    @override_settings(
        EMAIL_ACCOUNTS={
            "dowieziemycie": {"from_email": "kontakt@dowieziemycie.pl"},
            "transfer247": {"from_email": "kontakt@transfer247.pl"},
        },
    )
    def test_confirmation_email_uses_the_bookings_own_brand_mailbox(self):
        from django.core import mail

        from .notifications import notify_customer_of_confirmation

        notify_customer_of_confirmation(self._make_booking("dowieziemycie"))
        notify_customer_of_confirmation(self._make_booking("transfer247"))

        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(mail.outbox[0].from_email, "kontakt@dowieziemycie.pl")
        self.assertEqual(mail.outbox[1].from_email, "kontakt@transfer247.pl")
        self.assertEqual(mail.outbox[0].to, ["klient@example.com"])

    def test_confirmation_skips_email_when_customer_has_none(self):
        from django.core import mail

        from .notifications import notify_customer_of_confirmation

        self.customer.email = ""
        self.customer.save(update_fields=["email"])
        notify_customer_of_confirmation(self._make_booking("dowieziemycie"))

        self.assertEqual(len(mail.outbox), 0)

    def test_confirmation_sends_sms_and_email_together_when_email_is_set(self):
        from django.core import mail

        from .notifications import notify_customer_of_confirmation

        with patch("apps.bookings.notifications._send_sms") as mock_sms:
            notify_customer_of_confirmation(self._make_booking("dowieziemycie"))

        mock_sms.assert_called_once()
        self.assertEqual(len(mail.outbox), 1)


class CustomerNotificationLanguageTests(TestCase):
    """Every SMS/e-mail addressed to the customer is in the language they
    browsed the site in (Booking.language) — pl/en/de — and never falls
    back to Polish by accident. Dispatcher/driver messages stay Polish."""

    POLISH_MARKERS = ("rezerwacja", "Kierowca", "Kurs", "Cena", "zaliczka", "anulowany", "zł", "Zapłać")

    def setUp(self):
        from .models import Booking

        self.customer = Customer.objects.create(phone="+48500222333", email="klient@example.com")
        self.Booking = Booking

    def _make(self, language, *, price_eur=None, site="transfer247"):
        return self.Booking.objects.create(
            customer=self.customer, site=site, language=language,
            payment_currency="pln" if language == "pl" else "eur",
            pickup_address="Hotel Wawel, Krakow", dropoff_address="Lotnisko Balice",
            scheduled_at=timezone.now() + timedelta(hours=5),
            price=180, deposit_amount=60, price_eur=price_eur,
            tracking_code="4321", tracking_code_valid_from=timezone.now(),
        )

    def _sms_and_mail(self, fn, booking, *args):
        from django.core import mail

        mail.outbox.clear()
        with patch("apps.bookings.notifications._send_sms") as mock_sms:
            fn(booking, *args)
        sms = mock_sms.call_args.args[1] if mock_sms.called else ""
        email = mail.outbox[0] if mail.outbox else None
        return sms, email

    def _assert_not_polish(self, *texts):
        for value in texts:
            for marker in self.POLISH_MARKERS:
                self.assertNotIn(marker, value, f"Polish leaked into: {value!r}")

    def test_default_language_is_polish(self):
        booking = self.Booking.objects.create(
            customer=self.customer, pickup_address="A", dropoff_address="B",
            scheduled_at=timezone.now() + timedelta(hours=5),
        )
        self.assertEqual(booking.language, "pl")

    def test_confirmation_in_english_and_german(self):
        from .notifications import notify_customer_of_confirmation

        sms, email = self._sms_and_mail(notify_customer_of_confirmation, self._make("en", price_eur=40))
        self.assertIn("is confirmed", sms)
        # scaled by the booking's own price_eur/price ratio
        self.assertIn("DEPOSIT due now: 20 EUR (not the full ride price", sms)
        self.assertIn("ride price: 40 EUR", sms)
        self.assertEqual(email.subject, "transfer247: booking confirmed — pay the deposit")
        self.assertIn("Pay the deposit", email.alternatives[0][0])
        self.assertIn('lang="en"', email.alternatives[0][0])
        self.assertIn("Stress-free airport transfers", email.alternatives[0][0])
        self._assert_not_polish(sms, email.subject, email.body)

        sms, email = self._sms_and_mail(notify_customer_of_confirmation, self._make("de", price_eur=40))
        self.assertIn("wurde bestaetigt", sms)
        self.assertIn("Fahrpreis: 40 EUR", sms)  # German decimal comma
        self.assertTrue(sms.isascii(), sms)
        self.assertEqual(email.subject, "transfer247: Buchung bestätigt — bitte Anzahlung leisten")
        self.assertIn('lang="de"', email.alternatives[0][0])
        self._assert_not_polish(sms, email.subject, email.body)

    def test_amounts_fall_back_to_pln_without_a_eur_snapshot(self):
        from .notifications import notify_customer_of_confirmation

        sms, _ = self._sms_and_mail(notify_customer_of_confirmation, self._make("en"))
        # no price_eur snapshot -> the site's PLN-per-EUR rate (default 4.30)
        self.assertIn("DEPOSIT due now: 21 EUR (not the full ride price", sms)
        self.assertIn("ride price: 41.86 EUR", sms)
        sms, _ = self._sms_and_mail(notify_customer_of_confirmation, self._make("pl", site="dowieziemycie"))
        self.assertIn("ZALICZKA do zaplaty teraz: 60 zl", sms)
        self.assertIn("cena kursu: 180 zl", sms)

    def test_every_customer_message_exists_and_is_translated_in_every_language(self):
        from . import notifications as n

        old = timezone.now() - timedelta(hours=1)
        driver = type("D", (), {"name": "Jan"})()
        calls = [
            (n.notify_customer_of_confirmation, ()),
            (n.notify_customer_of_price_change, ()),
            (n.notify_customer_driver_en_route, (driver,)),
            (n.notify_customer_ride_started, ()),
            (n.notify_customer_ride_finished, ()),
            (n.notify_customer_of_reschedule, (old,)),
            (n.notify_customer_of_cancellation, ()),
        ]
        for language in ("en", "de"):
            booking = self._make(language, price_eur=40)
            for fn, args in calls:
                with self.subTest(fn=fn.__name__, language=language):
                    sms, email = self._sms_and_mail(fn, booking, *args)
                    self.assertTrue(sms)
                    self.assertTrue(sms.isascii(), f"non-ASCII in {language} SMS: {sms!r}")
                    self._assert_not_polish(sms)
                    if email:
                        self._assert_not_polish(email.subject, email.body)

    def test_unknown_language_falls_back_to_polish(self):
        from .notifications import notify_customer_of_confirmation

        booking = self._make("pl")
        booking.language = "fr"
        sms, _ = self._sms_and_mail(notify_customer_of_confirmation, booking)
        self.assertIn("potwierdzona", sms)
        self.assertIn("zaliczke", sms)

    def test_language_is_stored_from_the_catalog_booking_request(self):
        from rest_framework.test import APIClient
        from rest_framework_simplejwt.tokens import RefreshToken

        from apps.fleet.models import Vehicle
        from apps.content.models import FixedRoute, FixedRouteVehiclePrice

        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(self.customer).access_token}")
        vehicle = Vehicle.objects.create(name="Auris", plate="XX1", seats=4)
        route = FixedRoute.objects.create(site="transfer247", slug="lang-route", name_pl="R", name_en="R")
        FixedRouteVehiclePrice.objects.create(route=route, vehicle=vehicle, price="100.00", price_eur="25.00")
        body = {
            "fixed_route_slug": "lang-route", "vehicle_id": vehicle.id, "passenger_count": 1,
            "scheduled_at": (timezone.now() + timedelta(days=3)).isoformat(),
            "pickup_details": "A", "dropoff_details": "B",
        }
        res = client.post("/api/bookings/catalog/", {**body, "language": "de"}, format="json", HTTP_X_SITE="transfer247")
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(self.Booking.objects.get(id=res.data["id"]).language, "de")

        body["scheduled_at"] = (timezone.now() + timedelta(days=6)).isoformat()
        res = client.post("/api/bookings/catalog/", body, format="json", HTTP_X_SITE="transfer247")
        self.assertEqual(self.Booking.objects.get(id=res.data["id"]).language, "pl")  # omitted -> Polish

        res = client.post("/api/bookings/catalog/", {**body, "language": "xx"}, format="json", HTTP_X_SITE="transfer247")
        self.assertEqual(res.status_code, 400)  # not a language we offer

    def test_price_change_applies_to_new_bookings_only(self):
        """A new price list (manage.py update_prices_2026_12) must not touch
        what an existing booking costs; the next booking pays the new price."""
        from rest_framework.test import APIClient
        from rest_framework_simplejwt.tokens import RefreshToken

        from apps.fleet.models import Vehicle
        from apps.content.models import FixedRoute, FixedRouteVehiclePrice

        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(self.customer).access_token}")
        vehicle = Vehicle.objects.create(name="Multivan", plate="XX2", seats=6)
        route = FixedRoute.objects.create(site="transfer247", slug="price-route", name_pl="R", name_en="R")
        row = FixedRouteVehiclePrice.objects.create(route=route, vehicle=vehicle, price="599.00", price_eur="139.00")
        body = {
            "fixed_route_slug": "price-route", "vehicle_id": vehicle.id, "passenger_count": 1,
            "scheduled_at": (timezone.now() + timedelta(days=3)).isoformat(),
            "pickup_details": "A", "dropoff_details": "B", "language": "en",
        }
        res = client.post("/api/bookings/catalog/", body, format="json", HTTP_X_SITE="transfer247")
        self.assertEqual(res.status_code, 201, res.data)
        old_id = res.data["id"]

        row.price, row.price_eur = 699, 163
        row.save()

        old = self.Booking.objects.get(id=old_id)
        self.assertEqual((old.price, old.price_eur), (599, 139))
        body["scheduled_at"] = (timezone.now() + timedelta(days=6)).isoformat()
        res = client.post("/api/bookings/catalog/", body, format="json", HTTP_X_SITE="transfer247")
        self.assertEqual(res.status_code, 201, res.data)
        new = self.Booking.objects.get(id=res.data["id"])
        self.assertEqual((new.price, new.price_eur), (699, 163))


@override_settings(STRIPE_SECRET_KEY="sk_test_dummy", STRIPE_PUBLISHABLE_KEY="pk_test_dummy")
class PaymentLinkTests(TestCase):
    """The SMS payment link: /pay/<token> -> Stripe Checkout Session for
    whatever the booking owes right now (deposit, then remainder), in the
    booking's payment_currency. Stripe itself is mocked."""

    def setUp(self):
        from rest_framework.test import APIClient

        from .models import Booking

        self.Booking = Booking
        self.client = APIClient()
        self.customer = Customer.objects.create(phone="+48500222333", email="klient@example.com")

    def _booking(self, *, language="pl", currency=None, status="POTWIERDZONA", price_eur=None, **extra):
        return self.Booking.objects.create(
            customer=self.customer, site="transfer247", language=language,
            payment_currency=currency or ("pln" if language == "pl" else "eur"),
            pickup_address="Hotel Wawel", dropoff_address="Lotnisko Balice",
            scheduled_at=timezone.now() + timedelta(days=2), status=status,
            price=180, deposit_amount=60, price_eur=price_eur,
            payment_deadline=timezone.now() + timedelta(minutes=50), **extra,
        )

    def _session(self, sid="cs_test_1", url="https://checkout.stripe.com/c/pay/cs_test_1", status="open"):
        from unittest.mock import MagicMock

        session = MagicMock()
        session.id, session.url, session.status = sid, url, status
        return session

    def _open(self, booking):
        from .payment_links import ensure_pay_token

        return self.client.get(f"/api/pay/{ensure_pay_token(booking)}/")

    # --- what gets created ------------------------------------------------
    def test_deposit_link_creates_a_checkout_session_in_the_bookings_currency(self):
        import stripe

        booking = self._booking(language="de", price_eur=40)
        with patch.object(stripe.checkout.Session, "create", return_value=self._session()) as create:
            res = self._open(booking)

        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["url"], "https://checkout.stripe.com/c/pay/cs_test_1")
        self.assertEqual((res.data["kind"], res.data["currency"], res.data["amount"]), ("DEPOSIT", "eur", "20.00"))
        kwargs = create.call_args.kwargs
        item = kwargs["line_items"][0]["price_data"]
        self.assertEqual((item["currency"], item["unit_amount"]), ("eur", 2000))
        self.assertEqual(item["product_data"]["name"], "Anzahlung für Ihre Fahrt")
        self.assertEqual(kwargs["locale"], "de")
        self.assertEqual(kwargs["payment_method_types"], ["card"])  # no BLIK in EUR
        self.assertEqual(kwargs["payment_intent_data"]["metadata"]["kind"], "DEPOSIT")
        self.assertTrue(kwargs["success_url"].startswith("https://transfer247.pl/de/panel"))
        # the session lives exactly as long as the payment window (within Stripe's 30min..24h limits)
        expected = int(booking.payment_deadline.timestamp())
        self.assertAlmostEqual(kwargs["expires_at"], expected, delta=2)
        payment = booking.payments.get()
        self.assertEqual((payment.kind, payment.currency, str(payment.amount)), ("DEPOSIT", "eur", "20.00"))
        self.assertEqual(payment.stripe_checkout_session_id, "cs_test_1")

    def test_polish_customer_pays_in_pln_with_blik_available(self):
        import stripe

        booking = self._booking(language="pl")
        with patch.object(stripe.checkout.Session, "create", return_value=self._session()) as create:
            res = self._open(booking)
        self.assertEqual((res.data["currency"], res.data["amount"]), ("pln", "60.00"))
        self.assertEqual(create.call_args.kwargs["payment_method_types"], ["card", "blik"])

    def test_expiry_is_never_shorter_than_stripes_30_minute_minimum(self):
        import stripe

        booking = self._booking()
        booking.payment_deadline = timezone.now() + timedelta(minutes=5)
        booking.save(update_fields=["payment_deadline"])
        with patch.object(stripe.checkout.Session, "create", return_value=self._session()) as create:
            self._open(booking)
        self.assertGreaterEqual(create.call_args.kwargs["expires_at"] - int(timezone.now().timestamp()), 30 * 60)

    def test_an_open_session_is_reused_instead_of_creating_a_second_payable_one(self):
        import stripe

        booking = self._booking()
        with patch.object(stripe.checkout.Session, "create", return_value=self._session()) as create, \
                patch.object(stripe.checkout.Session, "retrieve", return_value=self._session()):
            self._open(booking)
            res = self._open(booking)
        self.assertEqual(create.call_count, 1)
        self.assertEqual(res.data["url"], "https://checkout.stripe.com/c/pay/cs_test_1")
        self.assertEqual(booking.payments.count(), 1)

    def test_a_changed_amount_closes_the_older_open_session(self):
        """The dispatcher fills in the EUR deposit after a link was already
        opened at the default amount — only the new amount may stay payable."""
        import stripe

        booking = self._booking(language="de", price_eur=40)
        with patch.object(stripe.checkout.Session, "create", return_value=self._session("cs_old")):
            self._open(booking)
        booking.deposit_amount_eur = 12
        booking.save(update_fields=["deposit_amount_eur"])

        with patch.object(stripe.checkout.Session, "create", return_value=self._session("cs_new", "https://x/new")), \
                patch.object(stripe.checkout.Session, "retrieve", return_value=self._session("cs_old")), \
                patch.object(stripe.checkout.Session, "expire") as expire:
            res = self._open(booking)

        self.assertEqual((res.data["url"], res.data["amount"]), ("https://x/new", "12.00"))
        expire.assert_called_once_with("cs_old")
        statuses = dict(booking.payments.values_list("stripe_checkout_session_id", "status"))
        self.assertEqual(statuses, {"cs_old": "FAILED", "cs_new": "PENDING"})

    # --- what is refused ---------------------------------------------------
    def test_after_the_payment_window_the_link_is_expired(self):
        booking = self._booking()
        booking.payment_deadline = timezone.now() - timedelta(minutes=1)
        booking.save(update_fields=["payment_deadline"])
        res = self._open(booking)
        self.assertEqual((res.status_code, res.data["code"]), (409, "expired"))

    def test_cancelled_and_new_bookings_are_not_payable(self):
        for status in ("ANULOWANA", "NOWA"):
            res = self._open(self._booking(status=status))
            self.assertEqual((res.status_code, res.data["code"]), (409, "unavailable"), status)

    def test_unknown_token_is_404(self):
        self.assertEqual(self.client.get("/api/pay/doesnotexist/").status_code, 404)

    def test_fully_paid_booking_says_already_paid(self):
        booking = self._booking(status="OPLACONA", remainder_paid_at=timezone.now())
        res = self._open(booking)
        self.assertEqual((res.status_code, res.data["code"]), (409, "already_paid"))

    # --- remainder ---------------------------------------------------------
    def test_after_the_deposit_the_same_link_pays_the_remainder(self):
        import stripe

        booking = self._booking(status="OPLACONA", paid_at=timezone.now())
        with patch.object(stripe.checkout.Session, "create", return_value=self._session("cs_r")) as create:
            res = self._open(booking)
        self.assertEqual((res.data["kind"], res.data["amount"], res.data["currency"]), ("REMAINDER", "120.00", "pln"))
        self.assertEqual(create.call_args.kwargs["line_items"][0]["price_data"]["unit_amount"], 12000)
        self.assertEqual(create.call_args.kwargs["line_items"][0]["price_data"]["product_data"]["name"], "Dopłata za przejazd")

    # --- webhook -----------------------------------------------------------
    def _webhook(self, payment, intent_id="pi_link_1"):
        # A real StripeObject, not a dict: stripe-python's event objects have
        # no .get(), which a plain-dict fake would silently hide.
        import stripe

        event = stripe.Event.construct_from({
            "id": "evt_test", "object": "event", "type": "payment_intent.succeeded",
            "data": {"object": {
                "id": intent_id, "object": "payment_intent", "metadata": {"payment_id": str(payment.id)},
            }},
        }, "sk_test_dummy")
        with patch("apps.bookings.views.stripe.Webhook.construct_event", return_value=event):
            return self.client.post(
                "/api/payments/stripe-webhook/", b"{}", content_type="application/json", HTTP_STRIPE_SIGNATURE="x",
            )

    def test_paying_through_the_link_marks_the_deposit_paid_and_texts_the_customer_once(self):
        import stripe

        booking = self._booking(language="en", price_eur=40)
        with patch.object(stripe.checkout.Session, "create", return_value=self._session()):
            self._open(booking)
        payment = booking.payments.get()

        with patch("apps.bookings.notifications._send_sms") as sms, patch("apps.fleet.push.notify_drivers_of_new_booking"):
            self.assertEqual(self._webhook(payment).status_code, 200)
            self._webhook(payment)  # Stripe redelivers — must be a no-op

        booking.refresh_from_db()
        payment.refresh_from_db()
        self.assertEqual(booking.status, "OPLACONA")
        self.assertIsNotNone(booking.paid_at)
        self.assertEqual((payment.status, payment.stripe_payment_intent_id), ("SUCCEEDED", "pi_link_1"))
        sms.assert_called_once()
        self.assertIn("received your 20 EUR deposit", sms.call_args.args[1])

    def test_paying_the_remainder_through_the_link_settles_the_booking(self):
        import stripe

        booking = self._booking(status="OPLACONA", paid_at=timezone.now())
        with patch.object(stripe.checkout.Session, "create", return_value=self._session()):
            self._open(booking)
        with patch("apps.bookings.notifications._send_sms") as sms:
            self._webhook(booking.payments.get())
        booking.refresh_from_db()
        self.assertIsNotNone(booking.remainder_paid_at)
        self.assertEqual(booking.status, "OPLACONA")  # the ride's own lifecycle is untouched
        self.assertIn("w calosci", sms.call_args.args[1])

    # --- SMS ---------------------------------------------------------------
    def test_confirming_a_booking_texts_the_link_in_the_customers_language(self):
        from .services import confirm_booking

        booking = self._booking(language="en", status="NOWA", price_eur=40)
        with patch("apps.bookings.notifications._send_sms", return_value=True) as sms:
            confirm_booking(booking)
        message = sms.call_args.args[1]
        booking.refresh_from_db()
        self.assertIn("pay the", message)
        # confirm_booking applies the default rule: min(25 EUR, 50% of the 40 EUR price) = 20 EUR
        self.assertIn("DEPOSIT due now: 20 EUR (not the full ride price", message)
        self.assertIn(f"https://transfer247.pl/pay/{booking.pay_token}", message)
        self.assertIsNotNone(booking.payment_link_sent_at)
        self.assertLessEqual(len(message), 320)  # two SMS segments at most

    def test_sms_link_resend_picks_deposit_then_remainder(self):
        from .notifications import send_payment_link_sms

        booking = self._booking(language="de", price_eur=40)
        with patch("apps.accounts.sms.get_sms_backend") as backend:
            sent = backend.return_value.send_message
            self.assertEqual(send_payment_link_sms(booking), "DEPOSIT")
            self.assertIn("Erinnerung", sent.call_args.args[1])
            booking.status, booking.paid_at = "OPLACONA", timezone.now()
            booking.save(update_fields=["status", "paid_at"])
            self.assertEqual(send_payment_link_sms(booking), "REMAINDER")
            self.assertIn("Restbetrag von 20 EUR", sent.call_args.args[1])
            self.assertTrue(sent.call_args.args[1].isascii())

    # --- lifecycle ---------------------------------------------------------
    def test_expiring_an_unpaid_booking_closes_its_open_checkout_session(self):
        import stripe

        from .services import expire_unpaid_booking

        booking = self._booking()
        with patch.object(stripe.checkout.Session, "create", return_value=self._session()):
            self._open(booking)
        with patch.object(stripe.checkout.Session, "expire") as expire:
            expire_unpaid_booking(booking.id)
        expire.assert_called_once_with("cs_test_1")
        booking.refresh_from_db()
        self.assertEqual(booking.status, "ANULOWANA")

    # --- currency & times --------------------------------------------------
    def test_currency_follows_the_language_at_booking_time(self):
        from .payments import currency_for_language

        self.assertEqual([currency_for_language(x) for x in ("pl", "en", "de")], ["pln", "eur", "eur"])

    def test_messages_show_local_time_not_utc(self):
        from datetime import datetime, timezone as tz

        from .notifications import _when

        self.assertEqual(_when(datetime(2026, 9, 25, 10, 0, tzinfo=tz.utc)), "25.09 12:00")  # Europe/Warsaw, summer

    def test_admin_shows_the_link_and_sends_it(self):
        from django.contrib.auth.models import User

        User.objects.create_superuser("payadmin", "a@b.pl", "pw")
        self.client.login(username="payadmin", password="pw")
        booking = self._booking(language="en", price_eur=40)
        res = self.client.get(f"/admin/bookings/booking/{booking.id}/change/")
        self.assertEqual(res.status_code, 200)
        html = res.content.decode()
        self.assertIn("Zaliczka: 20 EUR", html)
        self.assertIn("https://transfer247.pl/pay/", html)

        with patch("apps.accounts.sms.get_sms_backend") as backend:
            res = self.client.post(
                "/admin/bookings/booking/",
                {"action": "send_deposit_or_remainder_link", "_selected_action": [booking.id]},
            )
        self.assertEqual(res.status_code, 302)
        backend.return_value.send_message.assert_called_once()


class ExtendPaymentDeadlineTests(TestCase):
    """The dispatcher can give a slow customer more time — and reviving a
    booking the cron already cancelled must stick (before: the old deadline
    stayed in the past, so it was cancelled again 5 minutes later)."""

    def setUp(self):
        from .models import Booking

        self.Booking = Booking
        self.customer = Customer.objects.create(phone="+48500222333")

    def _booking(self, **extra):
        defaults = dict(
            customer=self.customer, site="transfer247", pickup_address="A", dropoff_address="B",
            scheduled_at=timezone.now() + timedelta(days=2), status="POTWIERDZONA", price=180, deposit_amount=60,
            payment_deadline=timezone.now() - timedelta(minutes=10),
        )
        return self.Booking.objects.create(**{**defaults, **extra})

    def test_extends_from_now_by_the_sites_window_or_a_given_number_of_minutes(self):
        from .services import extend_payment_deadline

        booking = extend_payment_deadline(self._booking())  # site default: 60 min
        self.assertAlmostEqual(
            (booking.payment_deadline - timezone.now()).total_seconds(), 3600, delta=5,
        )
        booking = extend_payment_deadline(booking, 24 * 60)
        self.assertAlmostEqual((booking.payment_deadline - timezone.now()).total_seconds(), 86400, delta=5)
        self.assertEqual(booking.status, "POTWIERDZONA")

    def test_a_booking_the_cron_cancelled_is_revived_and_stays_alive(self):
        from django.core.management import call_command

        from .services import extend_payment_deadline

        booking = self._booking()
        call_command("expire_unpaid_bookings", verbosity=0)
        booking.refresh_from_db()
        self.assertEqual(booking.status, "ANULOWANA")

        extend_payment_deadline(booking, 120)
        call_command("expire_unpaid_bookings", verbosity=0)  # the next cron run
        booking.refresh_from_db()
        self.assertEqual(booking.status, "POTWIERDZONA")

    def test_cannot_revive_when_the_slot_was_taken_meanwhile(self):
        from .services import BookingConfirmError, extend_payment_deadline

        booking = self._booking(status="ANULOWANA")
        self._booking(scheduled_at=booking.scheduled_at, status="OPLACONA", payment_deadline=None)
        with self.assertRaises(BookingConfirmError):
            extend_payment_deadline(booking)
        booking.refresh_from_db()
        self.assertEqual(booking.status, "ANULOWANA")

    def test_refuses_paid_never_confirmed_and_running_bookings(self):
        from .services import BookingConfirmError, extend_payment_deadline

        for booking in (
            self._booking(status="ANULOWANA", paid_at=timezone.now()),
            self._booking(status="ANULOWANA", deposit_amount=None, scheduled_at=timezone.now() + timedelta(days=5)),
            self._booking(status="OPLACONA", scheduled_at=timezone.now() + timedelta(days=6)),
        ):
            with self.assertRaises(BookingConfirmError):
                extend_payment_deadline(booking)

    def _save_via_admin(self, booking, changed):
        from unittest.mock import MagicMock

        from django.contrib import admin as dj_admin
        from django.test import RequestFactory

        from .admin import BookingAdmin

        model_admin = BookingAdmin(self.Booking, dj_admin.site)
        form = MagicMock(changed_data=changed)
        request = RequestFactory().post("/")
        request.session, request._messages = {}, MagicMock()
        model_admin.save_model(request, booking, form, change=True)
        booking.refresh_from_db()
        return request._messages.add.call_args_list

    def test_hand_setting_the_status_back_starts_a_fresh_window_instead_of_a_stale_one(self):
        booking = self._booking(status="POTWIERDZONA")  # deadline 10 min in the past
        messages = self._save_via_admin(booking, ["status"])
        self.assertGreater(booking.payment_deadline, timezone.now())
        self.assertTrue(messages)  # the dispatcher is told what was set

    def test_an_explicitly_edited_deadline_is_respected_even_in_the_past(self):
        booking = self._booking(status="POTWIERDZONA")
        stale = booking.payment_deadline
        self._save_via_admin(booking, ["status", "payment_deadline"])
        self.assertEqual(booking.payment_deadline, stale)

    def test_deadline_field_is_editable_in_the_admin_form(self):
        from django.contrib import admin as dj_admin

        from .admin import BookingAdmin

        self.assertNotIn("payment_deadline", BookingAdmin(self.Booking, dj_admin.site).readonly_fields)

    def test_generate_link_action_shows_the_link_and_its_validity_from_the_deadline_field(self):
        from django.contrib import admin as dj_admin
        from django.test import RequestFactory
        from unittest.mock import MagicMock

        from .admin import BookingAdmin

        booking = self._booking(payment_deadline=timezone.now() + timedelta(hours=5), language="en", payment_currency="eur")
        model_admin = BookingAdmin(self.Booking, dj_admin.site)
        request = RequestFactory().post("/")
        request.session, request._messages = {}, MagicMock()
        with patch("apps.bookings.notifications._send_sms") as sms:
            model_admin.generate_payment_link(request, self.Booking.objects.filter(id=booking.id))
        sms.assert_not_called()  # generating never texts the customer
        shown = str(request._messages.add.call_args.args[1])
        self.assertIn("https://transfer247.pl/pay/", shown)
        self.assertIn("ważny do", shown)

    def test_generate_link_action_explains_how_to_fix_an_expired_deadline(self):
        from django.contrib import admin as dj_admin
        from django.test import RequestFactory
        from unittest.mock import MagicMock

        from .admin import BookingAdmin

        booking = self._booking()  # deadline in the past
        model_admin = BookingAdmin(self.Booking, dj_admin.site)
        request = RequestFactory().post("/")
        request.session, request._messages = {}, MagicMock()
        model_admin.generate_payment_link(request, self.Booking.objects.filter(id=booking.id))
        self.assertIn("Czas na zapłatę zaliczki", str(request._messages.add.call_args.args[1]))


class SmsLinkRejectedFallbackTests(TestCase):
    """SMSAPI refuses SMS containing a link until the domain is allow-listed
    (error 94). Confirmation must not silently drop the customer's SMS."""

    def setUp(self):
        from .models import Booking

        self.customer = Customer.objects.create(phone="+48500222333")
        self.booking = Booking.objects.create(
            customer=self.customer, site="transfer247", language="en", payment_currency="eur", price=180,
            price_eur=40, pickup_address="A", dropoff_address="B", scheduled_at=timezone.now() + timedelta(days=2),
        )

    def test_confirmation_falls_back_to_a_linkless_sms_when_the_gateway_refuses_the_link(self):
        from .services import confirm_booking

        class Gateway:
            sent = []

            def send_message(self, phone, message, site=None):
                if "http" in message:
                    raise RuntimeError("SMSAPI.pl error 94: Not allowed to send messages with link")
                self.sent.append(message)

        with patch("apps.accounts.sms.get_sms_backend", return_value=Gateway()):
            confirm_booking(self.booking)

        self.assertEqual(len(Gateway.sent), 1)
        self.assertIn("is confirmed", Gateway.sent[0])
        self.assertIn("log in on the transfer247 website", Gateway.sent[0])
        self.assertNotIn("http", Gateway.sent[0])
        self.booking.refresh_from_db()
        self.assertIsNone(self.booking.payment_link_sent_at)  # the link SMS did not go out

    def test_admin_resend_reports_the_gateways_reason(self):
        from .notifications import send_payment_link_sms

        self.booking.status, self.booking.deposit_amount = "POTWIERDZONA", 60
        self.booking.payment_deadline = timezone.now() + timedelta(minutes=30)
        self.booking.save()

        class Gateway:
            def send_message(self, phone, message, site=None):
                raise RuntimeError("SMSAPI.pl error 94: Not allowed to send messages with link")

        with patch("apps.accounts.sms.get_sms_backend", return_value=Gateway()):
            with self.assertRaisesRegex(RuntimeError, "error 94"):
                send_payment_link_sms(self.booking)


class EverySmsIsAsciiTests(TestCase):
    """No SMS template — in any language, with customer data full of
    diacritics substituted in — may carry a non-ASCII character."""

    def test_all_sms_templates_render_to_ascii(self):
        from .notification_texts import TEXTS, text

        sample = {
            "site": "transfer247", "code": "123456", "minutes": 60, "when": "25.09 12:00", "old": "25.09 10:00",
            "new": "25.09 12:00", "price": "180 zł", "deposit": "60 zł", "remaining": "120 zł", "amount": "60 zł",
            "link": "https://transfer247.pl/pay/abc", "driver": "Łukasz Żółć", "pickup": "ul. Żółkiewskiego, Kraków",
            "dropoff": "Größe-Straße, München", "code_": "", "active_from": "25.09 11:00", "deadline": "25.09 13:00",
            "product": "Zaliczka za transfer", "until": "25.09 12:00",
        }
        checked = 0
        for language, catalog in TEXTS.items():
            for key in catalog:
                if "sms" not in key and key != "price_changed_remaining":
                    continue
                rendered = text(language, key, **sample)
                self.assertTrue(rendered.isascii(), f"{language}.{key}: {rendered!r}")
                self.assertNotIn("?", rendered, f"{language}.{key} lost a character: {rendered!r}")
                checked += 1
        self.assertGreater(checked, 30)

    def test_reminder_that_was_garbled_in_production(self):
        from .notification_texts import text

        message = text(
            "pl", "deposit_link_sms", site="transfer247", when="25.09 12:00", deposit="60 zł",
            deadline="25.09 13:00", link="https://transfer247.pl/pay/abc",
        )
        self.assertEqual(
            message,
            "transfer247: Przypomnienie - do zaplaty ZALICZKA 60 zl (nie cala cena kursu), aby kurs na 25.09 12:00 "
            "byl wazny. Zaplac do 25.09 13:00: https://transfer247.pl/pay/abc",
        )


class DepositSmsIsNotMistakenForTheFullPriceTests(TestCase):
    """A customer read "ride price: 139 EUR" in the SMS as the amount to pay,
    then found 11.90 EUR on the payment page. Every deposit message must say
    it is the deposit, and not the whole price, in the customer's language."""

    def test_confirmation_and_reminder_name_the_deposit_and_say_it_is_not_the_full_price(self):
        from .notification_texts import text

        values = dict(
            site="transfer247", when="25.09 12:00", deposit="11.90 EUR", price="139.00 EUR", minutes=60,
            link="https://transfer247.pl/pay/x", deadline="25.09 13:00",
        )
        expectations = {
            "pl": ("ZALICZKA", "nie cala cena kursu"),
            "en": ("DEPOSIT", "not the full ride price"),
            "de": ("ANZAHLUNG", "nicht der volle Fahrpreis"),
        }
        for language, (word, disclaimer) in expectations.items():
            for key in ("confirmed_sms", "confirmed_sms_nolink", "deposit_link_sms"):
                message = text(language, key, **values)
                self.assertIn(word, message, f"{language}.{key}")
                self.assertIn(disclaimer, message, f"{language}.{key}")
                # the deposit is stated first; the full price is only ever "information"
                marked = text(language, key, **{**values, "deposit": "AAA", "price": "BBB"})
                if "BBB" in marked:
                    self.assertLess(marked.index("AAA"), marked.index("BBB"), f"{language}.{key}")


class DepositInBothCurrenciesTests(TestCase):
    """Deposit per currency: PLN for Polish customers, EUR for everyone else.
    Set on the booking; when empty the default rule applies — 100 zł / 25 EUR,
    never more than 50% of the ride price, rounded (half up) to whole units."""

    def setUp(self):
        from .models import Booking

        self.Booking = Booking
        self.customer = Customer.objects.create(phone="+48500222333")

    def _booking(self, **extra):
        defaults = dict(
            customer=self.customer, site="transfer247", pickup_address="A", dropoff_address="B",
            scheduled_at=timezone.now() + timedelta(days=2),
        )
        return self.Booking.objects.create(**{**defaults, **extra})

    def test_default_rule_examples_from_the_owner(self):
        from .payments import default_deposit

        cheap = self._booking(price=149, price_eur=35)
        self.assertEqual(default_deposit(cheap, "pln"), 75)  # 50% of 149 = 74.5 -> 75
        self.assertEqual(default_deposit(cheap, "eur"), 18)  # 50% of 35  = 17.5 -> 18

    def test_default_is_capped_by_the_site_default_for_expensive_rides(self):
        from .payments import default_deposit

        big = self._booking(price=583, price_eur=139)
        self.assertEqual(default_deposit(big, "pln"), 100)
        self.assertEqual(default_deposit(big, "eur"), 25)

    def test_eur_default_without_a_eur_price_uses_the_exchange_rate(self):
        from .payments import default_deposit, total_in_currency

        booking = self._booking(price=149)  # no price_eur; rate 4.30 -> 34.65 EUR
        self.assertEqual(total_in_currency(booking, "eur"), Decimal("34.65"))
        self.assertEqual(default_deposit(booking, "eur"), 17)  # 17.33 -> 17

    def test_the_percent_and_caps_are_editable_in_the_settings(self):
        from .models import BookingSettings
        from .payments import default_deposit

        BookingSettings.objects.filter(site="transfer247").delete()
        BookingSettings.objects.create(site="transfer247", deposit_amount=200, deposit_amount_eur=60, deposit_max_percent=30)
        booking = self._booking(price=500, price_eur=120)
        self.assertEqual(default_deposit(booking, "pln"), 150)  # 30% of 500
        self.assertEqual(default_deposit(booking, "eur"), 36)  # 30% of 120

    def test_no_price_yet_falls_back_to_the_plain_caps(self):
        from .payments import default_deposit

        booking = self._booking(price=None)
        self.assertEqual((default_deposit(booking, "pln"), default_deposit(booking, "eur")), (100, 25))

    def test_a_value_set_on_the_booking_wins_and_is_kept_on_confirmation(self):
        from .services import confirm_booking

        booking = self._booking(price=300, price_eur=70, deposit_amount=120, deposit_amount_eur=33)
        confirm_booking(booking)
        booking.refresh_from_db()
        self.assertEqual((booking.deposit_amount, booking.deposit_amount_eur), (120, 33))

    def test_confirmation_fills_only_the_empty_currency(self):
        from .services import confirm_booking

        booking = self._booking(price=149, price_eur=35, deposit_amount=90)  # PLN chosen by hand, EUR empty
        confirm_booking(booking)
        booking.refresh_from_db()
        self.assertEqual((booking.deposit_amount, booking.deposit_amount_eur), (90, 18))

    def test_the_link_charges_pln_for_polish_and_the_eur_field_for_other_languages(self):
        from .payment_links import amount_due

        polish = self._booking(
            price=300, price_eur=70, deposit_amount=120, deposit_amount_eur=33, status="POTWIERDZONA",
            language="pl", payment_currency="pln", payment_deadline=timezone.now() + timedelta(minutes=30),
        )
        german = self._booking(
            price=300, price_eur=70, deposit_amount=120, deposit_amount_eur=33, status="POTWIERDZONA",
            language="de", payment_currency="eur", payment_deadline=timezone.now() + timedelta(minutes=30),
            scheduled_at=timezone.now() + timedelta(days=9),
        )
        self.assertEqual(amount_due(polish), ("DEPOSIT", Decimal("120.00")))
        self.assertEqual(amount_due(german), ("DEPOSIT", Decimal("33.00")))

    def test_remainder_is_price_minus_deposit_in_the_same_currency(self):
        from .payments import remainder_in_currency

        booking = self._booking(price=300, price_eur=70, deposit_amount=120, deposit_amount_eur=33)
        self.assertEqual(remainder_in_currency(booking, "pln"), Decimal("180.00"))
        self.assertEqual(remainder_in_currency(booking, "eur"), Decimal("37.00"))

    def test_amounts_are_shown_without_needless_decimals(self):
        from .payments import format_amount

        self.assertEqual([format_amount(x) for x in ("75", "75.00", "13.3", "13.33", 18)], ["75", "75", "13.30", "13.33", "18"])

    def test_customer_api_exposes_the_eur_figures(self):
        from rest_framework.test import APIClient
        from rest_framework_simplejwt.tokens import RefreshToken

        booking = self._booking(price=149, price_eur=35, deposit_amount=75, deposit_amount_eur=None, status="POTWIERDZONA")
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(self.customer).access_token}")
        row = client.get("/api/bookings/mine/", HTTP_X_SITE="transfer247").data[0]
        self.assertEqual((str(row["deposit_amount"]), str(row["deposit_amount_eur"])), ("75.00", "18.00"))
        self.assertEqual(str(row["remaining_amount_eur"]), "17.00")  # 35 - 18

    def test_admin_fills_missing_deposits_when_status_is_set_to_confirmed_by_hand(self):
        from unittest.mock import MagicMock

        from django.contrib import admin as dj_admin
        from django.test import RequestFactory

        from .admin import BookingAdmin

        booking = self._booking(price=149, price_eur=35, status="POTWIERDZONA")
        request = RequestFactory().post("/")
        request.session, request._messages = {}, MagicMock()
        BookingAdmin(self.Booking, dj_admin.site).save_model(request, booking, MagicMock(changed_data=["status"]), True)
        booking.refresh_from_db()
        self.assertEqual((booking.deposit_amount, booking.deposit_amount_eur), (75, 18))


class DaysOffTests(TestCase):
    """An admin-entered holiday blocks its own days (inclusive), nothing else."""

    def setUp(self):
        from datetime import date

        from .models import DaysOff

        self.client = APIClient()
        token = str(RefreshToken.for_user(Customer.objects.create(phone="+48500222333")).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.year = timezone.localdate().year + 1
        self.period = DaysOff.objects.create(date_from=date(self.year, 1, 1), date_to=date(self.year, 1, 15))

    def _post(self, month, day, hour, minute=0, **extra):
        from datetime import datetime

        when = timezone.make_aware(datetime(self.year, month, day, hour, minute))
        return self.client.post(
            "/api/bookings/", {**VALID_BOOKING, "scheduled_at": when.isoformat(), **extra}, format="json")

    def _listed(self, site="dowieziemycie"):
        return len(self.client.get("/api/days-off/", HTTP_X_SITE=site).json())

    def test_blocks_first_to_last_day_in_the_customers_language(self):
        self.assertEqual(self._post(1, 1, 0, 5).status_code, 400)
        res = self._post(1, 15, 23, 30, language="en")
        self.assertEqual(res.status_code, 400)
        self.assertIn("We are closed", str(res.data))
        self.assertEqual(self._post(1, 16, 8).status_code, 201)

    def test_catalog_bookings_are_blocked_too(self):
        from datetime import datetime

        from apps.content.models import FixedRoute, FixedRouteVehiclePrice
        from apps.fleet.models import Vehicle

        van = Vehicle.objects.create(name="V", model="M", plate="DO1", seats=6)
        route = FixedRoute.objects.create(slug="do-x", site="transfer247", name_pl="x", name_en="x")
        FixedRouteVehiclePrice.objects.create(route=route, vehicle=van, price=100)
        body = {
            "fixed_route_slug": "do-x", "vehicle_id": van.pk, "passenger_count": 1, "pickup_details": "A",
            "dropoff_details": "B", "customer_name": "T", "language": "de",
        }
        for day, status in ((10, 400), (20, 201)):
            when = timezone.make_aware(datetime(self.year, 1, day, 12)).isoformat()
            res = self.client.post(
                "/api/bookings/catalog/", {**body, "scheduled_at": when}, format="json", HTTP_X_SITE="transfer247")
            self.assertEqual(res.status_code, status, res.data)

    def test_only_active_periods_of_the_site_count(self):
        self.assertEqual((self._listed(), self._listed("transfer247")), (1, 1))
        self.period.site = "transfer247"
        self.period.save()
        self.assertEqual((self._listed(), self._listed("transfer247")), (0, 1))
        self.assertEqual(self._post(1, 5, 12).status_code, 201)
        self.period.is_active = False
        self.period.save()
        self.assertEqual(self._listed("transfer247"), 0)

    def test_finished_period_disappears(self):
        today = timezone.localdate()
        self.period.date_from, self.period.date_to = today - timedelta(days=5), today - timedelta(days=1)
        self.period.save()
        self.assertEqual(self._listed(), 0)

    def test_admin_refuses_reversed_dates_and_lists_existing_rides(self):
        from .models import Booking, DaysOff

        User.objects.create_superuser("boss", password="x")
        browser = self.client_class()
        browser.login(username="boss", password="x")
        url = "/admin/bookings/daysoff/add/"
        res = browser.post(url, {"is_active": "on", "date_from": "2027-01-01", "date_to": "2026-01-15"})
        self.assertContains(res, "sprawdź rok")
        self.assertEqual(self._post(2, 3, 12).status_code, 201)
        res = browser.post(
            url, {"is_active": "on", "date_from": f"{self.year}-02-01", "date_to": f"{self.year}-02-05"}, follow=True)
        self.assertContains(res, f"nr {Booking.objects.get().pk} ")
        self.assertEqual(DaysOff.objects.count(), 2)


class WarsawWallClockTests(TestCase):
    """The booking forms send scheduled_at as Polish wall-clock time without
    an offset ("2026-12-20T10:00:00") — the service runs in Poland, so 10:00
    means 10:00 in Kraków whatever zone the customer's browser is in. The
    backend (TIME_ZONE="Europe/Warsaw", USE_TZ=True) must read it that way."""

    def setUp(self):
        self.client = APIClient()
        self.customer = Customer.objects.create(phone="+48500222333")
        token = str(RefreshToken.for_user(self.customer).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_naive_string_is_read_as_warsaw_time(self):
        from datetime import datetime, timezone as dt_timezone

        from rest_framework import serializers

        value = serializers.DateTimeField().to_internal_value("2026-12-20T10:00:00")
        self.assertEqual(value, datetime(2026, 12, 20, 9, 0, tzinfo=dt_timezone.utc))
        self.assertEqual(timezone.localtime(value).hour, 10)

    def test_posted_naive_time_is_stored_as_warsaw_time(self):
        from datetime import datetime, time
        from zoneinfo import ZoneInfo

        from .models import Booking

        day = timezone.localdate() + timedelta(days=3)
        res = self.client.post(
            "/api/bookings/",
            {**VALID_BOOKING, "scheduled_at": f"{day.isoformat()}T10:00:00"},
            format="json",
        )
        self.assertEqual(res.status_code, 201, res.data)
        booking = Booking.objects.get(id=res.data["id"])
        self.assertEqual(booking.scheduled_at, datetime.combine(day, time(10, 0), tzinfo=ZoneInfo("Europe/Warsaw")))
        self.assertEqual(timezone.localtime(booking.scheduled_at).strftime("%H:%M"), "10:00")

    def test_customer_messages_say_the_time_is_polish_time(self):
        from .models import Booking
        from .notifications import notify_customer_of_confirmation

        for language, suffix in (("pl", "(czas polski)"), ("en", "(Polish time)"), ("de", "(polnische Zeit)")):
            booking = Booking.objects.create(
                customer=self.customer, site="transfer247", language=language,
                pickup_address="A", dropoff_address="B",
                scheduled_at=timezone.now() + timedelta(hours=5), price=180, deposit_amount=60,
            )
            with patch("apps.bookings.notifications._send_sms") as mock_sms:
                notify_customer_of_confirmation(booking)
            self.assertIn(suffix, mock_sms.call_args.args[1])


@override_settings(
    STRIPE_SECRET_KEY="sk_test_dummy",
    EMAIL_ACCOUNTS={
        "dowieziemycie": {"from_email": "kontakt@dowieziemycie.pl"},
        "transfer247": {"from_email": "kontakt@transfer247.pl"},
    },
)
class ManualPaymentLinkTests(TestCase):
    """Dispatcher-made payment links (driver app "Płatności" tab): created
    through the app API, paid through the same /pay/<token> short link as
    bookings, settled by the webhook without touching Payment/Booking.
    Stripe is mocked."""

    URL = "/api/fleet/driver/payment-links/"

    def setUp(self):
        from .models import BookingSettings

        self.client = APIClient()
        self.dispatcher = Driver.objects.create(
            user=User.objects.create_user(username="szef"), name="Szef", is_dispatcher=True,
            expo_push_token="ExponentPushToken[szef]",
        )
        self.plain_driver = Driver.objects.create(user=User.objects.create_user(username="kierowca"), name="Kierowca")
        settings_row = BookingSettings.for_site("transfer247")
        settings_row.dispatcher_phone, settings_row.dispatcher_email = "+48500999888", "szef@transfer247.pl"
        settings_row.save()

    def _auth(self, driver):
        return {"HTTP_AUTHORIZATION": f"Bearer {RefreshToken.for_user(driver).access_token}"}

    def _payload(self, **extra):
        return {
            "site": "transfer247", "language": "en", "product_name": "Transfer deposit",
            "description": "Kraków → Balice, 24.12 10:00", "amount": "25", "customer_name": "John Smith",
            "customer_email": "john@example.com", "valid_hours": 12, "send_email": False, **extra,
        }

    def _create(self, **extra):
        return self.client.post(self.URL, self._payload(**extra), format="json", **self._auth(self.dispatcher))

    def _link(self, **extra):
        from .manual_payment_links import create_manual_link

        fields = {
            "site": "transfer247", "language": "en", "currency": "eur", "product_name": "Transfer deposit",
            "amount": Decimal("25.00"), "customer_name": "John Smith", "customer_email": "john@example.com",
            "valid_hours": 12, **extra,
        }
        return create_manual_link(created_by=self.dispatcher, **fields)

    def _session(self, sid="cs_m_1", url="https://checkout.stripe.com/c/pay/cs_m_1", status="open", **extra):
        from unittest.mock import MagicMock

        session = MagicMock()
        session.id, session.url, session.status = sid, url, status
        for key, value in extra.items():
            setattr(session, key, value)
        return session

    def _webhook(self, metadata, intent_id="pi_manual_1", amount_received=2500, event_type="payment_intent.succeeded"):
        import stripe

        event = stripe.Event.construct_from({
            "id": "evt_m", "object": "event", "type": event_type,
            "data": {"object": {
                "id": intent_id, "object": "payment_intent", "metadata": metadata, "amount_received": amount_received,
            }},
        }, "sk_test_dummy")
        with patch("apps.bookings.views.stripe.Webhook.construct_event", return_value=event), \
                patch("apps.fleet.push.send_push") as push:
            res = self.client.post(
                "/api/payments/stripe-webhook/", b"{}", content_type="application/json", HTTP_STRIPE_SIGNATURE="x",
            )
        return res, push

    # --- creating ----------------------------------------------------------
    def test_dispatcher_creates_a_link_and_a_plain_driver_cannot(self):
        from .models import ManualPaymentLink

        res = self._create()
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(res.data["currency"], "eur")  # follows the English language
        self.assertEqual(res.data["effective_status"], "PENDING")
        self.assertTrue(res.data["url"].startswith("https://transfer247.pl/pay/"))
        link = ManualPaymentLink.objects.get()
        self.assertEqual(link.created_by, self.dispatcher)
        self.assertAlmostEqual(
            (link.expires_at - timezone.now()).total_seconds(), 12 * 3600, delta=60,
        )

        denied = self.client.post(self.URL, self._payload(), format="json", **self._auth(self.plain_driver))
        self.assertEqual(denied.status_code, 403)
        self.assertEqual(self.client.get(self.URL, **self._auth(self.plain_driver)).status_code, 403)

    def test_validation_of_amount_email_validity_and_sms_phone(self):
        self.assertIn("amount", self._create(amount="0.40").data)  # EUR minimum is 0.50
        self.assertIn("amount", self._create(language="pl", amount="1.99").data)  # PLN minimum is 2.00
        self.assertEqual(self._create(language="pl", amount="2.00").status_code, 201)
        self.assertIn("customer_email", self._create(customer_email="nie-email").data)
        self.assertIn("customer_email", self._create(customer_email="").data)
        self.assertIn("valid_hours", self._create(valid_hours=48).data)
        self.assertIn("customer_phone", self._create(send_sms=True).data)

    def test_creating_with_send_email_sends_the_link_from_the_brand_mailbox(self):
        from django.core import mail

        res = self._create(send_email=True)

        self.assertTrue(res.data["email_sent"])
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].from_email, "kontakt@transfer247.pl")
        self.assertEqual(mail.outbox[0].to, ["john@example.com"])
        self.assertIn(res.data["url"], mail.outbox[0].alternatives[0][0])
        self.assertIsNotNone(res.data["link_sent_email_at"])

    def test_a_refused_sms_still_returns_the_link(self):
        with patch("apps.accounts.sms.ConsoleSmsBackend.send_message", side_effect=RuntimeError("94 link")):
            res = self._create(send_sms=True, customer_phone="600 100 200")

        self.assertEqual(res.status_code, 201)
        self.assertFalse(res.data["sms_sent"])
        self.assertIn("94", res.data["sms_error"])
        self.assertEqual(res.data["customer_phone"], "+48600100200")
        self.assertTrue(res.data["url"])

    def test_token_is_unique_across_bookings_and_manual_links(self):
        from .models import Booking
        from .payment_links import new_pay_token

        customer = Customer.objects.create(phone="+48500222333")
        Booking.objects.create(
            customer=customer, pickup_address="A", dropoff_address="B",
            scheduled_at=timezone.now() + timedelta(days=1), pay_token="AAAAAAAAAAA",
        )
        self._link().__class__.objects.update(token="BBBBBBBBBBB")
        with patch("apps.bookings.payment_links.secrets.choice", side_effect=list("AAAAAAAAAAA" "BBBBBBBBBBB" "CCCCCCCCCCC")):
            self.assertEqual(new_pay_token(), "CCCCCCCCCCC")

    # --- /pay/<token> ------------------------------------------------------
    def test_pay_link_creates_a_checkout_session_for_the_manual_link(self):
        import stripe

        link = self._link(description="Kraków → Balice")
        with patch.object(stripe.checkout.Session, "create", return_value=self._session()) as create:
            res = self.client.get(f"/api/pay/{link.token}/")

        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["url"], "https://checkout.stripe.com/c/pay/cs_m_1")
        kwargs = create.call_args.kwargs
        self.assertEqual(kwargs["line_items"][0]["price_data"]["unit_amount"], 2500)
        self.assertEqual(kwargs["line_items"][0]["price_data"]["currency"], "eur")
        self.assertEqual(kwargs["line_items"][0]["price_data"]["product_data"]["name"], "Transfer deposit")
        self.assertEqual(kwargs["payment_method_types"], ["card"])
        self.assertEqual(kwargs["customer_email"], "john@example.com")
        self.assertEqual(kwargs["client_reference_id"], f"manual-{link.id}")
        self.assertEqual(kwargs["payment_intent_data"]["metadata"]["manual_payment_link_id"], link.id)
        self.assertEqual(kwargs["success_url"], f"https://transfer247.pl/pay/{link.token}")
        link.refresh_from_db()
        self.assertEqual(link.stripe_checkout_session_id, "cs_m_1")

    def test_pln_link_offers_blik(self):
        import stripe

        link = self._link(language="pl", currency="pln", amount=Decimal("100"))
        with patch.object(stripe.checkout.Session, "create", return_value=self._session()) as create:
            self.client.get(f"/api/pay/{link.token}/")
        self.assertEqual(create.call_args.kwargs["payment_method_types"], ["card", "blik"])

    def test_pay_link_codes_for_expired_cancelled_and_paid(self):
        from .models import ManualPaymentLink

        expired = self._link()
        ManualPaymentLink.objects.filter(id=expired.id).update(expires_at=timezone.now() - timedelta(minutes=1))
        cancelled = self._link(note="x")
        ManualPaymentLink.objects.filter(id=cancelled.id).update(status="CANCELLED")
        paid = self._link(note="y")
        ManualPaymentLink.objects.filter(id=paid.id).update(status="PAID")

        for link, code in ((expired, "link_expired"), (cancelled, "link_unavailable"), (paid, "paid")):
            res = self.client.get(f"/api/pay/{link.token}/")
            self.assertEqual(res.status_code, 409)
            self.assertEqual(res.data["code"], code)
            self.assertEqual(res.data["language"], "en")

    def test_completed_session_without_webhook_marks_the_link_paid(self):
        import stripe
        from django.core import mail

        link = self._link()
        link.stripe_checkout_session_id = "cs_m_1"
        link.save()
        done = self._session(status="complete", payment_status="paid", payment_intent="pi_x", amount_total=2500)
        with patch.object(stripe.checkout.Session, "retrieve", return_value=done), \
                patch.object(stripe.checkout.Session, "create") as create, \
                patch("apps.fleet.push.send_push"):
            res = self.client.get(f"/api/pay/{link.token}/")

        self.assertEqual(res.data["code"], "paid")
        create.assert_not_called()
        link.refresh_from_db()
        self.assertEqual(link.status, "PAID")
        self.assertEqual(link.stripe_payment_intent_id, "pi_x")
        self.assertEqual(len(mail.outbox), 2)  # customer confirmation + dispatcher

    def test_checkout_session_lifetime_is_clamped_to_stripes_window(self):
        from .manual_payment_links import checkout_expiry

        now = timezone.now().timestamp()
        one_hour = self._link(valid_hours=1)
        self.assertAlmostEqual(checkout_expiry(one_hour), now + 3600, delta=60)
        day = self._link(valid_hours=24)
        self.assertAlmostEqual(checkout_expiry(day), now + 23 * 3600, delta=60)
        almost_over = self._link(valid_hours=1)
        almost_over.expires_at = timezone.now() + timedelta(minutes=5)
        self.assertAlmostEqual(checkout_expiry(almost_over), now + 31 * 60, delta=60)

    # --- webhook -----------------------------------------------------------
    def test_webhook_marks_paid_once_and_emails_the_customer_from_the_brand(self):
        from django.core import mail

        from .models import Booking, Payment

        link = self._link()
        res, push = self._webhook({"manual_payment_link_id": str(link.id), "kind": "MANUAL"}, amount_received=2500)
        self.assertEqual(res.status_code, 200)
        link.refresh_from_db()
        self.assertEqual(link.status, "PAID")
        self.assertEqual(link.paid_amount, Decimal("25.00"))
        self.assertEqual(link.stripe_payment_intent_id, "pi_manual_1")
        self.assertIsNotNone(link.confirmation_sent_at)

        customer_mail = next(m for m in mail.outbox if m.to == ["john@example.com"])
        self.assertEqual(customer_mail.from_email, "kontakt@transfer247.pl")
        self.assertIn("payment confirmation", customer_mail.subject)
        self.assertIn("T247-M-", customer_mail.body)
        self.assertIn("25 EUR", customer_mail.body)
        self.assertIn("+48500999888", customer_mail.body)
        self.assertTrue(any(m.to == ["szef@transfer247.pl"] for m in mail.outbox))
        push.assert_called_once()
        self.assertIn("John Smith", push.call_args.kwargs["body"])

        # Stripe re-delivers the event: nothing happens twice.
        sent = len(mail.outbox)
        self._webhook({"manual_payment_link_id": str(link.id)})
        self.assertEqual(len(mail.outbox), sent)
        self.assertEqual(Payment.objects.count(), 0)
        self.assertEqual(Booking.objects.count(), 0)

    def test_failed_payment_leaves_the_link_payable(self):
        link = self._link()
        self._webhook({"manual_payment_link_id": str(link.id)}, event_type="payment_intent.payment_failed")
        link.refresh_from_db()
        self.assertEqual(link.status, "PENDING")

    # --- app actions -------------------------------------------------------
    def test_list_filters_and_detail_syncs_with_stripe(self):
        import stripe

        from .models import ManualPaymentLink

        pending = self._link()
        old = self._link(note="old")
        ManualPaymentLink.objects.filter(id=old.id).update(expires_at=timezone.now() - timedelta(hours=1))

        res = self.client.get(f"{self.URL}?status=PENDING", **self._auth(self.dispatcher))
        self.assertEqual([row["id"] for row in res.data], [pending.id])
        res = self.client.get(f"{self.URL}?status=EXPIRED", **self._auth(self.dispatcher))
        self.assertEqual([row["effective_status"] for row in res.data], ["EXPIRED"])

        pending.stripe_checkout_session_id = "cs_m_1"
        pending.save()
        done = self._session(status="complete", payment_status="paid", payment_intent="pi_y", amount_total=2500)
        with patch.object(stripe.checkout.Session, "retrieve", return_value=done), patch("apps.fleet.push.send_push"):
            res = self.client.get(f"{self.URL}{pending.id}/", **self._auth(self.dispatcher))
        self.assertEqual(res.data["effective_status"], "PAID")

    def test_cancel_expires_the_session_and_resend_rules(self):
        import stripe

        link = self._link()
        link.stripe_checkout_session_id = "cs_m_1"
        link.save()
        with patch.object(stripe.checkout.Session, "retrieve", return_value=self._session()), \
                patch.object(stripe.checkout.Session, "expire") as expire:
            res = self.client.post(f"{self.URL}{link.id}/cancel/", **self._auth(self.dispatcher))
        self.assertEqual(res.data["effective_status"], "CANCELLED")
        expire.assert_called_once_with("cs_m_1")

        res = self.client.post(
            f"{self.URL}{link.id}/resend/", {"channel": "email"}, format="json", **self._auth(self.dispatcher),
        )
        self.assertEqual(res.status_code, 409)
        res = self.client.post(
            f"{self.URL}{link.id}/resend/", {"channel": "confirmation"}, format="json", **self._auth(self.dispatcher),
        )
        self.assertEqual(res.status_code, 409)

    def test_expire_command_writes_expired(self):
        from django.core.management import call_command

        from .models import ManualPaymentLink

        link = self._link()
        ManualPaymentLink.objects.filter(id=link.id).update(expires_at=timezone.now() - timedelta(minutes=1))
        call_command("expire_unpaid_bookings", stdout=open("/dev/null", "w"))
        link.refresh_from_db()
        self.assertEqual(link.status, "EXPIRED")

    def test_me_returns_presets_for_dispatchers_only(self):
        res = self.client.get("/api/fleet/driver/me/", **self._auth(self.dispatcher))
        self.assertIn("Zaliczka za transfer", res.data["payment_link_presets"]["pl"])
        self.assertEqual(res.data["payment_link_valid_hours"], [1, 12, 24])
        res = self.client.get("/api/fleet/driver/me/", **self._auth(self.plain_driver))
        self.assertNotIn("payment_link_presets", res.data)


class BookingPaymentStateTests(TestCase):
    def test_three_states(self):
        from .models import Booking

        booking = Booking(
            customer=Customer.objects.create(phone="+48500222333"), pickup_address="A", dropoff_address="B",
            scheduled_at=timezone.now(),
        )
        self.assertEqual(booking.payment_state, "UNPAID")
        booking.paid_at = timezone.now()
        self.assertEqual(booking.payment_state, "DEPOSIT_PAID")
        booking.remainder_paid_at = timezone.now()
        self.assertEqual(booking.payment_state, "PAID_IN_FULL")
