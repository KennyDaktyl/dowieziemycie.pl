import logging

import stripe
from django.conf import settings
from rest_framework import generics, serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .manual_payment_links import mark_manual_link_paid, resolve_manual_payment_link
from .models import Booking, Coupon, DaysOff, LocalFarePolicy, ManualPaymentLink, Payment, PricingTier
from .notifications import notify_customer_of_payment_received, notify_dispatcher_of_customer_cancellation
from .payment_links import PaymentLinkError, expire_open_checkout_sessions, resolve_payment_link
from .payments import (
    PaymentError,
    create_payment_intent,
    deposit_in_currency,
    remainder_in_currency,
    total_in_currency,
)
from .pricing import estimate_price
from .routing import get_route_details
from .serializers import (
    BookingCreateSerializer,
    BookingSerializer,
    CatalogBookingCreateSerializer,
    DaysOffSerializer,
    LocalFarePolicySerializer,
    PricingTierSerializer,
    RouteEstimateRequestSerializer,
)
from .services import (
    BookingPaymentError,
    mark_deposit_paid,
    mark_full_payment,
    mark_remainder_paid,
    resolve_payable_amount,
)

logger = logging.getLogger("apps.bookings.views")


class PricingTierListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = PricingTierSerializer
    queryset = PricingTier.objects.filter(is_active=True)


class LocalFarePolicyView(APIView):
    """GET /api/local-fare-policy/ — the live local-fare rule, for the
    /cennik copy to quote real numbers instead of a hardcoded value."""

    permission_classes = [AllowAny]

    def get(self, request):
        policy = LocalFarePolicy.objects.filter(is_active=True).first()
        if not policy:
            return Response(None)
        return Response(LocalFarePolicySerializer(policy).data)


class DaysOffView(generics.ListAPIView):
    """GET /api/days-off/ — active periods without work that aren't over yet;
    the booking form shows them as a banner and refuses those dates."""

    permission_classes = [AllowAny]
    serializer_class = DaysOffSerializer
    pagination_class = None

    def get_queryset(self):
        return DaysOff.current_for_site(self.request.site_code)


class ValidateCouponView(APIView):
    """GET /api/coupons/validate/?code=XXX — lets the booking form preview a
    discount (e.g. "-10%") against the current estimate before the customer
    actually submits, without exposing anything beyond what's needed to
    compute that (no used_count/max_uses)."""

    permission_classes = [AllowAny]

    def get(self, request):
        code = request.query_params.get("code", "").strip()
        if not code:
            return Response({"valid": False})
        try:
            coupon = Coupon.objects.get(code__iexact=code)
        except Coupon.DoesNotExist:
            return Response({"valid": False})
        if not coupon.is_valid():
            return Response({"valid": False})
        return Response({"valid": True, "discount_type": coupon.discount_type, "value": coupon.value})


class RouteEstimateView(APIView):
    """GET /api/route-estimate/?pickup_lat=&pickup_lng=&dropoff_lat=&dropoff_lng=&scheduled_at=

    Live preview for the booking form: real route distance + the price the
    booking would get right now, without creating anything.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        serializer = RouteEstimateRequestSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        route = get_route_details(
            data["pickup_lat"], data["pickup_lng"], data["dropoff_lat"], data["dropoff_lng"],
        )
        estimate = estimate_price(
            data["pickup_lat"], data["pickup_lng"],
            data["dropoff_lat"], data["dropoff_lng"],
            data["scheduled_at"],
            distance_km=route.distance_km,
        )
        return Response({
            "distance_km": estimate.distance_km,
            "duration_min": route.duration_min,
            "geometry": route.geometry,
            "is_reserved": estimate.is_reserved,
            "price": estimate.price,
            "pricing_mode": estimate.pricing_mode,
        })


class BookingCreateView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BookingCreateSerializer


class CatalogBookingCreateView(generics.CreateAPIView):
    """POST /api/bookings/catalog/ — booking a transfer247.pl fixed route or
    tour (see CatalogBookingCreateSerializer)."""

    permission_classes = [IsAuthenticated]
    serializer_class = CatalogBookingCreateSerializer


class BookingMineListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BookingSerializer

    def get_queryset(self):
        # Most-recently-made booking first — the model's own default
        # ordering is by scheduled_at, which buries a brand new booking
        # under an older one whose ride happens to be scheduled further out.
        return Booking.objects.filter(customer=self.request.user).order_by("-created_at")


class BookingDriverPositionView(APIView):
    """GET /api/bookings/<id>/driver-position/ — the customer's own booking
    list card wants a live distance/ETA to the driver without opening the
    full tracker page's WebSocket for every card. Cheap REST poll instead;
    the tracker page itself still uses the WebSocket for the real-time map."""

    permission_classes = [IsAuthenticated]

    def get(self, request, booking_id):
        booking = (
            Booking.objects.select_related("assigned_driver")
            .filter(id=booking_id, customer=request.user)
            .first()
        )
        if not booking:
            return Response({"detail": "Nie znaleziono rezerwacji."}, status=status.HTTP_404_NOT_FOUND)

        driver = booking.assigned_driver
        if not driver or driver.current_lat is None or driver.current_lng is None:
            return Response({"lat": None, "lng": None})
        return Response({"lat": driver.current_lat, "lng": driver.current_lng})


class CancelMyBookingView(APIView):
    """POST /api/bookings/<id>/cancel/ — the customer cancels their own
    booking. Always free, no cutoff — any non-terminal status can be
    cancelled. Frees the assigned driver if they were already mid-flow on
    this specific booking, and tells the dispatcher, since otherwise they
    wouldn't find out a driver they might be about to send isn't needed."""

    permission_classes = [IsAuthenticated]

    def post(self, request, booking_id):
        booking = Booking.objects.filter(id=booking_id, customer=request.user).first()
        if not booking:
            return Response({"detail": "Nie znaleziono rezerwacji."}, status=status.HTTP_404_NOT_FOUND)
        if booking.status in (Booking.Status.ZAKONCZONA, Booking.Status.ANULOWANA):
            return Response(
                {"detail": "Ten kurs jest już zakończony albo anulowany."}, status=status.HTTP_409_CONFLICT,
            )

        from apps.fleet.models import Driver

        driver = booking.assigned_driver
        booking.status = Booking.Status.ANULOWANA
        booking.save(update_fields=["status"])
        if driver and driver.status in (Driver.Status.JADACY_PO_KLIENTA, Driver.Status.W_KURSIE):
            driver.status = Driver.Status.DOSTEPNY
            driver.save(update_fields=["status"])

        expire_open_checkout_sessions(booking)  # the SMS link must not stay payable
        notify_dispatcher_of_customer_cancellation(booking)
        return Response(BookingSerializer(booking).data)


class CreatePaymentIntentRequestSerializer(serializers.Serializer):
    kind = serializers.ChoiceField(choices=["deposit", "full", "remainder"], default="deposit")
    # "eur" only ever comes from transfer247.pl's catalog bookings, where
    # the vehicle price row has a real price_eur set — dowieziemycie.pl's
    # map-priced bookings never show a EUR price to begin with, so the
    # frontend there never sends this.
    currency = serializers.ChoiceField(choices=["pln", "eur"], default="pln")


class CreatePaymentIntentView(APIView):
    """POST /api/bookings/<id>/create-payment-intent/ {kind?, currency?} —
    starts a Stripe PaymentIntent for this booking. `kind` picks what's
    being paid: "deposit" (default) or "full" — both only while still
    POTWIERDZONA — or "remainder", payable any time after the deposit has
    landed. See apps.bookings.services.resolve_payable_amount for exactly
    what's allowed when, and validate_payable for the re-checked payment-
    window/conflict rules — we never charge a card for a booking that's
    already expired or lost its slot.

    `currency` lets a customer viewing EUR prices (transfer247.pl, en/de
    locale) actually pay in EUR instead of a PLN amount silently pulled
    from a page that showed them euros — resolve_payable_amount always
    returns the PLN figure (booking.price/deposit_amount stay the single
    PLN source of truth used everywhere else: admin, driver app, SMS), so
    the EUR amount comes from the booking's EUR deposit (Booking.
    deposit_amount_eur, or the default rule when empty — see payments.
    deposit_in_currency), its EUR ride price and their difference. Rejected
    outright if the booking has no price_eur snapshot (any dowieziemycie.pl
    booking, or a transfer247.pl custom quote)."""

    permission_classes = [IsAuthenticated]

    def post(self, request, booking_id):
        booking = Booking.objects.filter(id=booking_id, customer=request.user).first()
        if not booking:
            return Response({"detail": "Nie znaleziono rezerwacji."}, status=status.HTTP_404_NOT_FOUND)

        request_serializer = CreatePaymentIntentRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        validated = request_serializer.validated_data

        try:
            amount, payment_kind = resolve_payable_amount(booking, validated["kind"])
        except BookingPaymentError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)

        currency = "pln"
        if validated["currency"] == "eur":
            if not booking.price or not booking.price_eur:
                return Response(
                    {"detail": "Płatność w EUR jest niedostępna dla tej rezerwacji."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            # Same figures the SMS link charges: the EUR deposit field (or the
            # default rule), the EUR ride price, or the difference.
            if payment_kind == Payment.Kind.DEPOSIT:
                amount = deposit_in_currency(booking, "eur")
            elif payment_kind == Payment.Kind.FULL:
                amount = total_in_currency(booking, "eur")
            else:
                amount = remainder_in_currency(booking, "eur")
            currency = "eur"

        try:
            result = create_payment_intent(booking, payment_kind, amount, currency=currency)
        except PaymentError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        return Response(result)


def _intent_metadata(intent, key):
    """One metadata value off a Stripe event object. stripe-python's
    StripeObject is not a dict (no .get()), only supports [] — hence the
    KeyError handling rather than a chained .get."""
    try:
        return intent["metadata"][key]
    except (KeyError, TypeError):
        return None


def _intent_field(obj, key):
    try:
        return obj[key]
    except (KeyError, TypeError):
        return None


class StripeWebhookView(APIView):
    """POST /api/payments/stripe-webhook/ — public (Stripe signs the payload
    instead of us authenticating the caller). Raw body is required for
    signature verification, so this reads request.body directly rather than
    the DRF-parsed request.data."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")
        try:
            event = stripe.Webhook.construct_event(
                request.body, sig_header, settings.STRIPE_WEBHOOK_SECRET,
            )
        except (ValueError, stripe.SignatureVerificationError) as exc:
            # Temporary diagnostic logging — never logs the secret or the
            # signature itself, only what's needed to tell a body-mangling
            # issue apart from a wrong/stale secret.
            logger.warning(
                "Stripe webhook rejected: %s | body_len=%s body_prefix=%r sig_header_present=%s "
                "configured_secret_prefix=%r content_type=%r",
                exc, len(request.body), request.body[:80],
                bool(sig_header), settings.STRIPE_WEBHOOK_SECRET[:12],
                request.META.get("CONTENT_TYPE"),
            )
            return Response({"detail": "Nieprawidłowy webhook."}, status=status.HTTP_400_BAD_REQUEST)

        intent = event["data"]["object"]
        payment_intent_id = intent["id"]

        # A dispatcher-made payment link (no booking behind it) — settled on
        # its own row, never through Payment/Booking.
        manual_id = _intent_metadata(intent, "manual_payment_link_id")
        if event["type"].startswith("payment_intent.") and str(manual_id or "").isdigit():
            if event["type"] == "payment_intent.succeeded":
                mark_manual_link_paid(
                    int(manual_id), payment_intent_id=payment_intent_id,
                    amount_minor=_intent_field(intent, "amount_received"),
                )
            else:
                # A failed attempt leaves the link payable — the customer can retry.
                logger.info("Stripe %s dla ręcznego linku %s", event["type"], manual_id)
            return Response({"received": True})

        if event["type"] == "checkout.session.completed":
            # Fallback only (the endpoint subscribes to payment_intent.* today).
            reference = _intent_field(intent, "client_reference_id") or ""
            if reference.startswith("manual-") and reference[7:].isdigit() \
                    and _intent_field(intent, "payment_status") == "paid":
                mark_manual_link_paid(
                    int(reference[7:]), payment_intent_id=_intent_field(intent, "payment_intent"),
                    amount_minor=_intent_field(intent, "amount_total"),
                )
            return Response({"received": True})

        if event["type"] == "payment_intent.succeeded":
            payment = Payment.objects.filter(stripe_payment_intent_id=payment_intent_id).first()
            if payment is None:
                # A payment made through an SMS link (Stripe Checkout): the
                # PaymentIntent didn't exist when we logged the attempt, so
                # match it by the payment_id we put in its metadata.
                payment_id = _intent_metadata(intent, "payment_id")
                payment = Payment.objects.filter(id=payment_id, stripe_payment_intent_id__isnull=True).first() \
                    if str(payment_id or "").isdigit() else None
                if payment:
                    payment.stripe_payment_intent_id = payment_intent_id
                    payment.save(update_fields=["stripe_payment_intent_id"])
            if payment and payment.status != Payment.Status.SUCCEEDED:
                payment.status = Payment.Status.SUCCEEDED
                payment.save(update_fields=["status"])
                if payment.kind == Payment.Kind.DEPOSIT:
                    booking = mark_deposit_paid(payment.booking_id)
                elif payment.kind == Payment.Kind.FULL:
                    booking = mark_full_payment(payment.booking_id)
                else:
                    booking = mark_remainder_paid(payment.booking_id)
                if payment.stripe_checkout_session_id:
                    notify_customer_of_payment_received(booking, payment)
        elif event["type"] == "payment_intent.payment_failed":
            Payment.objects.filter(
                stripe_payment_intent_id=payment_intent_id,
            ).exclude(status=Payment.Status.SUCCEEDED).update(status=Payment.Status.FAILED)
        else:
            logger.info("Nieobsłużony typ eventu Stripe: %s", event["type"])

        return Response({"received": True})


class PaymentLinkView(APIView):
    """GET /api/pay/<token>/ — resolves the short link from the payment SMS
    (https://<brand>/pay/<token>, served by each frontend) into a Stripe
    Checkout URL for whatever the booking owes right now. The token is the
    only credential (64 random bits, one booking, payments only), so no
    login — that's the point. Errors carry `code` + the booking's language
    so the frontend can show a proper message instead of a bare 4xx."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, token):
        booking = Booking.objects.select_related("customer").filter(pay_token=token).first()
        if not booking:
            manual = ManualPaymentLink.objects.filter(token=token).first()
            if manual:
                return self._manual(manual)
            return Response(
                {"detail": "Nie znaleziono płatności.", "code": "unavailable", "language": "pl"},
                status=status.HTTP_404_NOT_FOUND,
            )
        try:
            result = resolve_payment_link(booking)
        except PaymentLinkError as exc:
            return Response(
                {"detail": exc.detail, "code": exc.code, "language": booking.language},
                status=status.HTTP_409_CONFLICT,
            )
        except PaymentError as exc:
            return Response(
                {"detail": str(exc), "code": "error", "language": booking.language},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response({**result, "amount": str(result["amount"]), "language": booking.language})

    @staticmethod
    def _manual(link):
        """A dispatcher-made link (ManualPaymentLink) — same response shape;
        its own codes (paid / link_expired / link_unavailable / processing)
        because the booking wording ("this ride is paid") doesn't fit."""
        try:
            result = resolve_manual_payment_link(link)
        except PaymentLinkError as exc:
            return Response(
                {"detail": exc.detail, "code": exc.code, "language": link.language},
                status=status.HTTP_409_CONFLICT,
            )
        except PaymentError as exc:
            return Response(
                {"detail": str(exc), "code": "error", "language": link.language},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response({**result, "amount": str(result["amount"]), "language": link.language})
