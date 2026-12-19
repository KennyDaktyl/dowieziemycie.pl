from rest_framework import serializers

from apps.fleet.serializers import VehiclePhotoSerializer

from .models import (
    BlogPost,
    BlogPostLink,
    BlogPostPhoto,
    ContactInfo,
    ContentPage,
    EventDriverPricing,
    EventOffer,
    EventOfferPhoto,
    ExampleFare,
    FixedRoute,
    FixedRoutePhoto,
    FixedRouteVehiclePrice,
    HomeContent,
    LocalRoute,
    RouteOrigin,
    SiteShowcasePhoto,
    Tour,
    TourPhoto,
    TourVehiclePrice,
)


class EventDriverPricingSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventDriverPricing
        fields = [
            "day_hourly_rate", "night_hourly_rate", "day_starts_at", "night_starts_at", "price_per_100km",
        ]


class HomeContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeContent
        fields = [
            "eyebrow_pl", "eyebrow_en", "eyebrow_de",
            "headline_pl", "headline_en", "headline_de",
            "headline_highlight_pl", "headline_highlight_en", "headline_highlight_de",
            "lead_pl", "lead_en", "lead_de",
            "footnote_pl", "footnote_en", "footnote_de",
            "about_pl", "about_en", "about_de",
        ]


class ContactInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactInfo
        fields = [
            "phone", "phone_display", "email", "legal_name", "nip",
            "address_street", "address_postal_code", "address_city", "address_country",
        ]


class SiteShowcasePhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteShowcasePhoto
        fields = ["category", "image", "thumbnail", "caption_pl", "caption_en", "caption_de", "order"]


class TourPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TourPhoto
        fields = ["image", "thumbnail", "caption", "order"]


class TourVehiclePriceSerializer(serializers.ModelSerializer):
    """A price line tied to a REAL vehicle from the fleet — however many of
    these a tour has is however many vehicles the admin priced it for, not
    a hardcoded pair of slots. vehicle_id lets the frontend link straight
    to that vehicle's entry on /flota."""

    vehicle_id = serializers.IntegerField(source="vehicle.id", read_only=True)
    vehicle_name = serializers.CharField(source="vehicle.name", read_only=True)
    vehicle_seats = serializers.IntegerField(source="vehicle.seats", read_only=True)
    vehicle_cover_image = serializers.ImageField(source="vehicle.cover_photo", read_only=True, default=None)
    # The vehicle's gallery, for the booking form's photo strip + lightbox.
    vehicle_photos = VehiclePhotoSerializer(source="vehicle.photos", many=True, read_only=True)

    class Meta:
        model = TourVehiclePrice
        fields = [
            "vehicle_id", "vehicle_name", "vehicle_seats", "vehicle_cover_image", "vehicle_photos",
            "price", "price_eur",
        ]


class TourSerializer(serializers.ModelSerializer):
    photos = TourPhotoSerializer(many=True, read_only=True)
    vehicle_prices = TourVehiclePriceSerializer(many=True, read_only=True)
    price_from = serializers.SerializerMethodField()
    price_from_eur = serializers.SerializerMethodField()

    class Meta:
        model = Tour
        fields = [
            "slug", "title_pl", "title_en", "title_de",
            "h1_pl", "h1_en", "h1_de",
            "summary_pl", "summary_en", "summary_de",
            "body_pl", "body_en", "body_de",
            "duration", "vehicle_prices", "price_from", "price_from_eur", "cover_image",
            "seo_title_pl", "seo_title_en", "seo_title_de",
            "seo_description_pl", "seo_description_en", "seo_description_de",
            "photos", "order", "updated_at",
        ]

    def get_price_from(self, obj):
        prices = [vp.price for vp in obj.vehicle_prices.all()]
        return min(prices) if prices else None

    def get_price_from_eur(self, obj):
        prices = [vp.price_eur for vp in obj.vehicle_prices.all() if vp.price_eur is not None]
        return min(prices) if prices else None


class LocalRouteSerializer(serializers.ModelSerializer):
    example_distance_km = serializers.SerializerMethodField()
    example_price = serializers.SerializerMethodField()

    class Meta:
        model = LocalRoute
        fields = [
            "slug", "destination_town", "destination_lat", "destination_lng",
            "title_pl", "title_en", "lead_pl", "lead_en", "body_pl", "body_en",
            "seo_title_pl", "seo_title_en", "seo_description_pl", "seo_description_en",
            "example_distance_km", "example_price", "order",
        ]

    def _estimate(self, obj):
        # Memoized on the instance — get_example_distance_km/get_example_price
        # would otherwise each trigger their own OSRM round-trip per route.
        if not hasattr(obj, "_cached_estimate"):
            from datetime import timedelta

            from django.utils import timezone

            from apps.bookings.pricing import estimate_price

            # Kraków, Rynek Główny — fixed reference pickup point for a
            # representative marketing price. +1 day guarantees the "reserved"
            # (best) rate rather than flip-flopping with on-demand pricing.
            obj._cached_estimate = estimate_price(
                50.0614, 19.9366, obj.destination_lat, obj.destination_lng, timezone.now() + timedelta(days=1)
            )
        return obj._cached_estimate

    def get_example_distance_km(self, obj):
        return self._estimate(obj).distance_km

    def get_example_price(self, obj):
        # An admin-set price_from always wins — it's the whole point of the
        # field (control over what's displayed, decoupled from the live
        # distance-tier estimate below, which stays untouched for real
        # bookings).
        if obj.price_from is not None:
            return obj.price_from
        return self._estimate(obj).price


class ExampleFareSerializer(serializers.ModelSerializer):
    price_reserved = serializers.SerializerMethodField()
    price_on_demand = serializers.SerializerMethodField()

    class Meta:
        model = ExampleFare
        fields = [
            "from_label_pl", "from_label_en", "to_label_pl", "to_label_en",
            "distance_km", "price_reserved", "price_on_demand", "order",
        ]

    def _tier(self, obj):
        # Tier table only — never the local per-km fare, which depends on
        # where a driver happens to be right now and would make the table
        # flip-flop between visits.
        if not hasattr(obj, "_cached_tier"):
            from apps.bookings.models import PricingTier

            obj._cached_tier = PricingTier.find_matching(obj.distance_km)
        return obj._cached_tier

    def get_price_reserved(self, obj):
        tier = self._tier(obj)
        return tier.price_reserved if tier else None

    def get_price_on_demand(self, obj):
        tier = self._tier(obj)
        return tier.price_on_demand if tier else None


class FixedRoutePhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FixedRoutePhoto
        fields = ["image", "thumbnail", "caption", "order"]


class FixedRouteVehiclePriceSerializer(serializers.ModelSerializer):
    vehicle_id = serializers.IntegerField(source="vehicle.id", read_only=True)
    vehicle_name = serializers.CharField(source="vehicle.name", read_only=True)
    vehicle_seats = serializers.IntegerField(source="vehicle.seats", read_only=True)
    vehicle_cover_image = serializers.ImageField(source="vehicle.cover_photo", read_only=True, default=None)
    # The vehicle's gallery, for the booking form's photo strip + lightbox.
    vehicle_photos = VehiclePhotoSerializer(source="vehicle.photos", many=True, read_only=True)

    class Meta:
        model = FixedRouteVehiclePrice
        fields = [
            "vehicle_id", "vehicle_name", "vehicle_seats", "vehicle_cover_image", "vehicle_photos",
            "price", "price_eur",
        ]


class RouteOriginSerializer(serializers.ModelSerializer):
    class Meta:
        model = RouteOrigin
        fields = [
            "slug", "order",
            "name_pl", "name_en", "name_de", "from_heading_pl", "from_heading_en", "from_heading_de", "to_heading_pl", "to_heading_en", "to_heading_de", "h1_pl", "h1_en", "h1_de", "lead_pl", "lead_en", "lead_de", "body_pl", "body_en", "body_de", "seo_title_pl", "seo_title_en", "seo_title_de", "seo_description_pl", "seo_description_en", "seo_description_de",
            "updated_at",
        ]


class FixedRouteSerializer(serializers.ModelSerializer):
    photos = FixedRoutePhotoSerializer(many=True, read_only=True)
    vehicle_prices = FixedRouteVehiclePriceSerializer(many=True, read_only=True)
    price_from = serializers.SerializerMethodField()
    price_from_eur = serializers.SerializerMethodField()
    # {label, lat, lng} or null — the admin-pinned start/end the booking form
    # pre-fills (the customer can still change either).
    default_pickup = serializers.ReadOnlyField()
    default_dropoff = serializers.ReadOnlyField()
    # The group's slug (e.g. "z-krakowa") and the opposite direction's slug,
    # or null.
    origin = serializers.SlugRelatedField(slug_field="slug", read_only=True)
    reverse_slug = serializers.SlugRelatedField(source="reverse_route", slug_field="slug", read_only=True)

    class Meta:
        model = FixedRoute
        fields = [
            "slug", "category", "name_pl", "name_en", "name_de",
            "h1_pl", "h1_en", "h1_de", "duration",
            "vehicle_prices", "price_from", "price_from_eur",
            "body_pl", "body_en", "body_de",
            "seo_title_pl", "seo_title_en", "seo_title_de",
            "seo_description_pl", "seo_description_en", "seo_description_de",
            "photos", "order", "default_pickup", "default_dropoff", "updated_at",
            "origin", "direction", "reverse_slug",
        ]

    def get_price_from(self, obj):
        prices = [vp.price for vp in obj.vehicle_prices.all()]
        return min(prices) if prices else None

    def get_price_from_eur(self, obj):
        prices = [vp.price_eur for vp in obj.vehicle_prices.all() if vp.price_eur is not None]
        return min(prices) if prices else None


class BlogPostPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogPostPhoto
        fields = ["image", "thumbnail", "caption", "order"]


class BlogPostLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogPostLink
        fields = ["label_pl", "label_en", "label_de", "url", "order"]


class BlogPostSerializer(serializers.ModelSerializer):
    photos = BlogPostPhotoSerializer(many=True, read_only=True)
    links = BlogPostLinkSerializer(many=True, read_only=True)

    class Meta:
        model = BlogPost
        fields = [
            "slug", "tag_pl", "tag_en", "tag_de",
            "title_pl", "title_en", "title_de",
            "excerpt_pl", "excerpt_en", "excerpt_de",
            "body_pl", "body_en", "body_de", "cover_image", "youtube_url",
            "seo_title_pl", "seo_title_en", "seo_title_de",
            "seo_description_pl", "seo_description_en", "seo_description_de",
            "published_at", "photos", "links", "updated_at",
        ]


class ContentPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentPage
        fields = [
            "slug", "page_type", "title_pl", "title_en", "body_pl", "body_en",
            "seo_title_pl", "seo_title_en", "seo_description_pl", "seo_description_en",
        ]


class EventOfferPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventOfferPhoto
        fields = ["image", "thumbnail", "caption", "order"]


class EventOfferListSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventOffer
        fields = [
            "slug", "icon", "cover_image", "title_pl", "title_en", "excerpt_pl", "excerpt_en", "price_from",
        ]


class EventOfferDetailSerializer(serializers.ModelSerializer):
    photos = EventOfferPhotoSerializer(many=True, read_only=True)

    class Meta:
        model = EventOffer
        fields = [
            "slug", "icon", "cover_image", "title_pl", "title_en", "h1_pl", "h1_en",
            "excerpt_pl", "excerpt_en", "body_pl", "body_en", "price_from",
            "seo_title_pl", "seo_title_en", "seo_description_pl", "seo_description_en", "photos",
        ]
