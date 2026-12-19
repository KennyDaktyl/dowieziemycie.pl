from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    BlogPost,
    ContactInfo,
    ContentPage,
    EventDriverPricing,
    EventOffer,
    ExampleFare,
    FixedRoute,
    HomeContent,
    LocalRoute,
    RouteOrigin,
    SiteShowcasePhoto,
    Tour,
)
from .serializers import (
    BlogPostSerializer,
    ContactInfoSerializer,
    ContentPageSerializer,
    EventDriverPricingSerializer,
    EventOfferDetailSerializer,
    EventOfferListSerializer,
    ExampleFareSerializer,
    FixedRouteSerializer,
    HomeContentSerializer,
    LocalRouteSerializer,
    RouteOriginSerializer,
    SiteShowcasePhotoSerializer,
    TourSerializer,
)


class HomeContentView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        content = get_object_or_404(HomeContent, site=request.site_code)
        return Response(HomeContentSerializer(content).data)


class ContactInfoView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        info = get_object_or_404(ContactInfo, site=request.site_code)
        return Response(ContactInfoSerializer(info).data)


class EventDriverPricingView(APIView):
    """GET /api/event-driver-pricing/ — hourly driver-rental rates for the
    /imprezy and /cennik pages (wedding/event transport). Always returns a
    row (get_or_create via for_site), so the frontend never has to handle a
    missing-config 404 for a page that should always show real numbers."""

    permission_classes = [AllowAny]

    def get(self, request):
        pricing = EventDriverPricing.for_site(request.site_code)
        if not pricing.is_active:
            return Response(None)
        return Response(EventDriverPricingSerializer(pricing).data)


class SiteShowcasePhotoListView(generics.ListAPIView):
    """GET /api/showcase-photos/ — homepage photos (driver, vehicle, trips,
    aktualności), site-scoped. Pass ?category=DRIVER|VEHICLE|TRIP|NEWS to
    filter to one category."""

    permission_classes = [AllowAny]
    serializer_class = SiteShowcasePhotoSerializer

    def get_queryset(self):
        qs = SiteShowcasePhoto.objects.filter(is_published=True, site=self.request.site_code)
        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category=category.upper())
        return qs


TOUR_PREFETCH = ("photos", "vehicle_prices__vehicle__photos")


class TourListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = TourSerializer

    def get_queryset(self):
        return Tour.objects.filter(is_published=True, site=self.request.site_code).prefetch_related(
            *TOUR_PREFETCH
        )


class TourDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = TourSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return Tour.objects.filter(is_published=True, site=self.request.site_code).prefetch_related(
            *TOUR_PREFETCH
        )


class LocalRouteListView(generics.ListAPIView):
    """GET /api/routes/ — all published routes, for /kierunki. Pass
    ?homepage=1 to get only the ones flagged show_on_homepage, for the
    homepage's own routes section."""

    permission_classes = [AllowAny]
    serializer_class = LocalRouteSerializer

    def get_queryset(self):
        qs = LocalRoute.objects.filter(is_published=True)
        if self.request.query_params.get("homepage"):
            qs = qs.filter(show_on_homepage=True)
        return qs


class LocalRouteDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = LocalRouteSerializer
    queryset = LocalRoute.objects.filter(is_published=True)
    lookup_field = "slug"


class ExampleFareListView(generics.ListAPIView):
    """GET /api/example-fares/?group=zamiast-taxi-czernichow — a landing
    page's example price table. A row without a road distance gets it from
    OSRM once and keeps it, so later requests never wait for routing."""

    permission_classes = [AllowAny]
    serializer_class = ExampleFareSerializer
    pagination_class = None

    def get_queryset(self):
        from decimal import Decimal

        from apps.bookings.routing import get_route_distance_km

        rows = list(
            ExampleFare.objects.filter(is_published=True, group=self.request.query_params.get("group", ""))
        )
        for row in rows:
            if row.distance_km is None:
                km = get_route_distance_km(row.from_lat, row.from_lng, row.to_lat, row.to_lng)
                row.distance_km = Decimal(str(round(km, 1)))
                ExampleFare.objects.filter(pk=row.pk).update(distance_km=row.distance_km)
        return rows


ROUTE_PREFETCH = ("photos", "vehicle_prices__vehicle__photos", "origin", "reverse_route")


class FixedRouteListView(generics.ListAPIView):
    """GET /api/fixed-routes/ — transfer247's point-to-point routes, site-filtered."""

    permission_classes = [AllowAny]
    serializer_class = FixedRouteSerializer

    def get_queryset(self):
        return FixedRoute.objects.filter(is_published=True, site=self.request.site_code).prefetch_related(
            *ROUTE_PREFETCH
        )


class FixedRouteDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = FixedRouteSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return FixedRoute.objects.filter(is_published=True, site=self.request.site_code).prefetch_related(
            *ROUTE_PREFETCH
        )


class RouteOriginListView(generics.ListAPIView):
    """GET /api/route-origins/ — transfer247's route groups by starting
    city, site-filtered, in their display order."""

    permission_classes = [AllowAny]
    serializer_class = RouteOriginSerializer
    pagination_class = None

    def get_queryset(self):
        return RouteOrigin.objects.filter(site=self.request.site_code)


class RouteOriginDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = RouteOriginSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return RouteOrigin.objects.filter(site=self.request.site_code)


class BlogPostListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = BlogPostSerializer

    def get_queryset(self):
        return BlogPost.objects.filter(is_published=True, site=self.request.site_code)


class BlogPostDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = BlogPostSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return BlogPost.objects.filter(is_published=True, site=self.request.site_code)


class ContentPageDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = ContentPageSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return ContentPage.objects.filter(is_published=True, site=self.request.site_code)


class EventOfferListView(generics.ListAPIView):
    """GET /api/events/ — all published event offers, for the /imprezy hub.
    Pass ?homepage=1 for only the ones flagged show_on_homepage, for the
    homepage's own tiles."""

    permission_classes = [AllowAny]
    serializer_class = EventOfferListSerializer

    def get_queryset(self):
        qs = EventOffer.objects.filter(is_published=True, site=self.request.site_code)
        if self.request.query_params.get("homepage"):
            qs = qs.filter(show_on_homepage=True)
        return qs


class EventOfferDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = EventOfferDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return EventOffer.objects.filter(is_published=True, site=self.request.site_code).prefetch_related("photos")
