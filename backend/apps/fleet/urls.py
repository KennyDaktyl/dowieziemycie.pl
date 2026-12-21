from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .driver_views import (
    AcceptBookingView,
    AllBookingsListView,
    CancelBookingView,
    ConfirmBookingView,
    DepositLinkView,
    DriverBookingHistoryView,
    DriverMeView,
    FinishBookingView,
    HeadToCustomerView,
    ManualPaymentLinkCancelView,
    ManualPaymentLinkDetailView,
    ManualPaymentLinkListCreateView,
    ManualPaymentLinkResendView,
    MyScheduleView,
    OpenBookingsListView,
    PendingConfirmationListView,
    RegisterPushTokenView,
    RemainderLinkView,
    StartBookingView,
    UpdateBookingView,
    UpdatePositionView,
)
from .views import AvailabilityView, DriverEtaView, DriverLiveStatusListView, DriverLoginView, VehicleListView

urlpatterns = [
    path("live-status/", DriverLiveStatusListView.as_view(), name="fleet-live-status"),
    path("availability/", AvailabilityView.as_view(), name="fleet-availability"),
    path("vehicles/", VehicleListView.as_view(), name="fleet-vehicles"),
    path("driver-eta/", DriverEtaView.as_view(), name="fleet-driver-eta"),
    path("driver/login/", DriverLoginView.as_view(), name="driver-login"),
    path("driver/me/", DriverMeView.as_view(), name="driver-me"),
    # Subject-agnostic (just re-signs whatever user_id claim the refresh token
    # already has), so the same stock view works for driver tokens too.
    path("driver/token/refresh/", TokenRefreshView.as_view(), name="driver-token-refresh"),
    path("driver/bookings/open/", OpenBookingsListView.as_view(), name="driver-bookings-open"),
    path("driver/bookings/<int:booking_id>/accept/", AcceptBookingView.as_view(), name="driver-booking-accept"),
    path(
        "driver/bookings/<int:booking_id>/head-to-customer/",
        HeadToCustomerView.as_view(),
        name="driver-booking-head-to-customer",
    ),
    path(
        "driver/bookings/pending-confirmation/",
        PendingConfirmationListView.as_view(),
        name="driver-bookings-pending-confirmation",
    ),
    path(
        "driver/bookings/<int:booking_id>/confirm/", ConfirmBookingView.as_view(), name="driver-booking-confirm",
    ),
    path("driver/schedule/", MyScheduleView.as_view(), name="driver-schedule"),
    path("driver/bookings/history/", DriverBookingHistoryView.as_view(), name="driver-bookings-history"),
    path("driver/bookings/all/", AllBookingsListView.as_view(), name="driver-bookings-all"),
    path(
        "driver/bookings/<int:booking_id>/update/", UpdateBookingView.as_view(), name="driver-booking-update",
    ),
    path("driver/bookings/<int:booking_id>/start/", StartBookingView.as_view(), name="driver-booking-start"),
    path("driver/bookings/<int:booking_id>/finish/", FinishBookingView.as_view(), name="driver-booking-finish"),
    path("driver/bookings/<int:booking_id>/cancel/", CancelBookingView.as_view(), name="driver-booking-cancel"),
    path(
        "driver/bookings/<int:booking_id>/deposit-link/", DepositLinkView.as_view(), name="driver-booking-deposit-link",
    ),
    path(
        "driver/bookings/<int:booking_id>/remainder-link/",
        RemainderLinkView.as_view(),
        name="driver-booking-remainder-link",
    ),
    path("driver/payment-links/", ManualPaymentLinkListCreateView.as_view(), name="driver-payment-links"),
    path(
        "driver/payment-links/<int:link_id>/", ManualPaymentLinkDetailView.as_view(), name="driver-payment-link",
    ),
    path(
        "driver/payment-links/<int:link_id>/cancel/",
        ManualPaymentLinkCancelView.as_view(),
        name="driver-payment-link-cancel",
    ),
    path(
        "driver/payment-links/<int:link_id>/resend/",
        ManualPaymentLinkResendView.as_view(),
        name="driver-payment-link-resend",
    ),
    path("driver/push-token/", RegisterPushTokenView.as_view(), name="driver-push-token"),
    path("driver/position/", UpdatePositionView.as_view(), name="driver-position"),
]
