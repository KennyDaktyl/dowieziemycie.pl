"""Payment links the dispatcher creates by hand in the driver app ("Płatności"
tab) — for a customer who rang to pay a deposit without booking on the site.

They share the short link with bookings: https://<brand>/pay/<token>
(PaymentLinkView tries Booking.pay_token first, then ManualPaymentLink.token),
so neither frontend needs a new route. As with booking links, the Stripe
Checkout Session is created lazily, when the customer clicks: Stripe caps a
session at 24 h, our own `expires_at` (1 / 12 / 24 h from creation) is what
really limits the link.

Paid is settled by the Stripe webhook (payment_intent.succeeded with
`manual_payment_link_id` in the metadata), with two fallbacks for a webhook
that is late or lost: the customer coming back to /pay/<token> after paying
(success_url), and the dispatcher opening the link's details in the app."""

import logging
from datetime import timedelta
from decimal import Decimal

import stripe
from django.db import transaction
from django.utils import timezone

from config.sites import SITE_URLS

from .models import ManualPaymentLink
from .payment_links import (
    STRIPE_MAX_LIFETIME,
    STRIPE_MIN_LIFETIME,
    PaymentLinkError,
    new_pay_token,
    stripe_ready,
)
from .payments import PaymentError

logger = logging.getLogger("apps.bookings.manual_payment_links")

# Product names the app offers as one-tap chips, per customer language (the
# name is what the customer reads on the Stripe page and in the e-mails).
PRODUCT_PRESETS = {
    "pl": ["Zaliczka za transfer", "Zaliczka za przejazd", "Opłata za przejazd", "Dopłata za przejazd"],
    "en": ["Transfer deposit", "Ride deposit", "Ride payment", "Ride balance payment"],
    "de": ["Anzahlung für den Transfer", "Anzahlung für die Fahrt", "Fahrpreis", "Restzahlung für die Fahrt"],
}


def manual_link_url(link: ManualPaymentLink) -> str:
    return f"{SITE_URLS[link.site]}/pay/{link.token}"


def create_manual_link(*, created_by, valid_hours: int, **fields) -> ManualPaymentLink:
    if valid_hours not in ManualPaymentLink.VALID_HOURS:
        raise ValueError(f"Niedozwolona ważność linku: {valid_hours} h")
    return ManualPaymentLink.objects.create(
        token=new_pay_token(),
        expires_at=timezone.now() + timedelta(hours=valid_hours),
        created_by=created_by,
        **fields,
    )


def checkout_expiry(link: ManualPaymentLink) -> int:
    """Unix time the Checkout Session ends: the link's own end, but within
    Stripe's 30 min – 24 h window. A link with under 31 min left gets a
    session that may outlive it by those few minutes — accepted."""
    now = timezone.now()
    expiry = min(link.expires_at, now + STRIPE_MAX_LIFETIME)
    return int(max(expiry, now + STRIPE_MIN_LIFETIME).timestamp())


def _check_payable(link: ManualPaymentLink) -> None:
    status = link.effective_status
    if status == ManualPaymentLink.Status.PAID:
        raise PaymentLinkError("paid", "Ta płatność została już opłacona.")
    if status == ManualPaymentLink.Status.CANCELLED:
        raise PaymentLinkError("link_unavailable", "Ten link do płatności został anulowany.")
    if status == ManualPaymentLink.Status.EXPIRED:
        raise PaymentLinkError("link_expired", "Ten link do płatności wygasł.")


def _settle_from_session(link: ManualPaymentLink, session) -> bool:
    """A Checkout Session reported `complete`: True when it is paid (and the
    link is now marked PAID), False while the money is still on its way."""
    if getattr(session, "payment_status", None) != "paid":
        return False
    intent_id = session.payment_intent if isinstance(session.payment_intent, str) else \
        getattr(session.payment_intent, "id", None)
    mark_manual_link_paid(link.id, payment_intent_id=intent_id, amount_minor=session.amount_total)
    return True


def resolve_manual_payment_link(link: ManualPaymentLink) -> dict:
    """The Stripe Checkout URL that pays this link right now (reusing the
    open session if there is one), or a PaymentLinkError saying why not."""
    _check_payable(link)
    stripe_ready()

    if link.stripe_checkout_session_id:
        try:
            session = stripe.checkout.Session.retrieve(link.stripe_checkout_session_id)
        except stripe.StripeError:
            session = None
        if session is not None:
            if session.status == "open" and session.url:
                return {"url": session.url, "kind": "MANUAL", "amount": link.amount, "currency": link.currency}
            if session.status == "complete":
                # Paid, but the webhook hasn't arrived yet (or got lost).
                if _settle_from_session(link, session):
                    raise PaymentLinkError("paid", "Ta płatność została już opłacona.")
                raise PaymentLinkError("processing", "Płatność jest przetwarzana.")
            # "expired" -> a fresh session below.

    url = manual_link_url(link)
    try:
        session = stripe.checkout.Session.create(
            mode="payment",
            locale=link.language,
            line_items=[{
                "quantity": 1,
                "price_data": {
                    "currency": link.currency,
                    "unit_amount": int((link.amount * 100).to_integral_value()),
                    "product_data": {
                        "name": link.product_name,
                        **({"description": link.description[:500]} if link.description else {}),
                    },
                },
            }],
            # BLIK is a PLN-only Polish rail — same rule as the booking links.
            payment_method_types=["card", "blik"] if link.currency == "pln" else ["card"],
            payment_intent_data={
                "description": f"{link.reference} · {link.product_name}"[:1000],
                "metadata": {
                    "manual_payment_link_id": link.id, "site": link.site,
                    "currency": link.currency, "kind": "MANUAL",
                },
            },
            client_reference_id=f"manual-{link.id}",
            customer_email=link.customer_email,
            expires_at=checkout_expiry(link),
            success_url=url,
            cancel_url=url,
        )
    except stripe.StripeError as exc:
        logger.exception("Stripe odrzucił sesję dla ręcznego linku %s", link.id)
        raise PaymentError("Nie udało się utworzyć płatności. Spróbuj ponownie za chwilę.") from exc

    link.stripe_checkout_session_id = session.id
    link.save(update_fields=["stripe_checkout_session_id", "updated_at"])
    return {"url": session.url, "kind": "MANUAL", "amount": link.amount, "currency": link.currency}


def mark_manual_link_paid(link_id, *, payment_intent_id=None, amount_minor=None) -> ManualPaymentLink | None:
    """Idempotent: the first call marks the link PAID and notifies the
    customer and the dispatcher; repeats (re-delivered webhook, the success
    page, the app's refresh) change nothing. Money that arrives on a link
    already expired or cancelled (a session that outlived it) is still
    recorded — it was paid."""
    with transaction.atomic():
        link = ManualPaymentLink.objects.select_for_update().filter(id=link_id).first()
        if link is None:
            logger.warning("Wpłata dla nieistniejącego ręcznego linku %s", link_id)
            return None
        if link.status == ManualPaymentLink.Status.PAID:
            return link
        link.status = ManualPaymentLink.Status.PAID
        link.paid_at = timezone.now()
        link.paid_amount = (Decimal(amount_minor) / 100).quantize(Decimal("0.01")) if amount_minor is not None \
            else link.amount
        if payment_intent_id:
            link.stripe_payment_intent_id = payment_intent_id
        link.save(update_fields=[
            "status", "paid_at", "paid_amount", "stripe_payment_intent_id", "updated_at",
        ])

    from .notifications import notify_dispatchers_of_manual_payment, send_manual_payment_confirmation

    send_manual_payment_confirmation(link)
    notify_dispatchers_of_manual_payment(link)
    return link


def sync_from_stripe(link: ManualPaymentLink) -> ManualPaymentLink:
    """For a PENDING link with a session: ask Stripe whether it was paid
    (the safety net when a webhook never arrived). Best effort."""
    if link.status != ManualPaymentLink.Status.PENDING or not link.stripe_checkout_session_id:
        return link
    try:
        stripe_ready()
        session = stripe.checkout.Session.retrieve(link.stripe_checkout_session_id)
    except (stripe.StripeError, PaymentError):
        return link
    if session.status == "complete" and _settle_from_session(link, session):
        link.refresh_from_db()
    return link


def _expire_session(session_id: str) -> None:
    if not session_id:
        return
    try:
        stripe_ready()
        stripe.checkout.Session.expire(session_id)
    except (stripe.StripeError, PaymentError):
        pass  # already expired/completed, or Stripe not configured


def cancel_manual_link(link: ManualPaymentLink) -> ManualPaymentLink:
    if link.status == ManualPaymentLink.Status.PAID:
        raise PaymentLinkError("paid", "Ten link jest już opłacony — nie można go anulować.")
    link.status = ManualPaymentLink.Status.CANCELLED
    link.save(update_fields=["status", "updated_at"])
    _expire_session(link.stripe_checkout_session_id)
    return link


def expire_manual_links() -> int:
    """Writes EXPIRED for PENDING links past their end and closes their
    Checkout Sessions. Run from the expire_unpaid_bookings cron."""
    overdue = list(ManualPaymentLink.objects.filter(
        status=ManualPaymentLink.Status.PENDING, expires_at__lte=timezone.now(),
    ))
    for link in overdue:
        updated = ManualPaymentLink.objects.filter(id=link.id, status=ManualPaymentLink.Status.PENDING).update(
            status=ManualPaymentLink.Status.EXPIRED, updated_at=timezone.now(),
        )
        if updated:
            _expire_session(link.stripe_checkout_session_id)
    return len(overdue)
