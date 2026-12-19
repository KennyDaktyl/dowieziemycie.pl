from django.urls import path

from .service_api import (
    GoodsTransportPricingView,
    ServicePageDetailView,
    ServicePageListView,
    TransportInquiryCreateView,
)

from .views import (
    BlogPostDetailView,
    BlogPostListView,
    ContactInfoView,
    ContentPageDetailView,
    EventDriverPricingView,
    EventOfferDetailView,
    EventOfferListView,
    ExampleFareListView,
    FixedRouteDetailView,
    FixedRouteListView,
    HomeContentView,
    LocalRouteDetailView,
    LocalRouteListView,
    RouteOriginDetailView,
    RouteOriginListView,
    SiteShowcasePhotoListView,
    TourDetailView,
    TourListView,
)

urlpatterns = [
    path("home-content/", HomeContentView.as_view(), name="home-content"),
    path("contact-info/", ContactInfoView.as_view(), name="contact-info"),
    path("showcase-photos/", SiteShowcasePhotoListView.as_view(), name="showcase-photo-list"),
    path("tours/", TourListView.as_view(), name="tour-list"),
    path("tours/<slug:slug>/", TourDetailView.as_view(), name="tour-detail"),
    path("routes/", LocalRouteListView.as_view(), name="route-list"),
    path("routes/<slug:slug>/", LocalRouteDetailView.as_view(), name="route-detail"),
    path("fixed-routes/", FixedRouteListView.as_view(), name="fixed-route-list"),
    path("fixed-routes/<slug:slug>/", FixedRouteDetailView.as_view(), name="fixed-route-detail"),
    path("route-origins/", RouteOriginListView.as_view(), name="route-origin-list"),
    path("route-origins/<slug:slug>/", RouteOriginDetailView.as_view(), name="route-origin-detail"),
    path("blog/", BlogPostListView.as_view(), name="blog-list"),
    path("blog/<slug:slug>/", BlogPostDetailView.as_view(), name="blog-detail"),
    path("example-fares/", ExampleFareListView.as_view(), name="example-fare-list"),
    path("content-pages/<slug:slug>/", ContentPageDetailView.as_view(), name="content-page-detail"),
    path("event-driver-pricing/", EventDriverPricingView.as_view(), name="event-driver-pricing"),
    path("events/", EventOfferListView.as_view(), name="event-offer-list"),
    path("events/<slug:slug>/", EventOfferDetailView.as_view(), name="event-offer-detail"),
    path("service-pages/", ServicePageListView.as_view(), name="service-page-list"),
    path("service-pages/<slug:slug>/", ServicePageDetailView.as_view(), name="service-page-detail"),
    path("goods-transport-pricing/", GoodsTransportPricingView.as_view(), name="goods-transport-pricing"),
    path("transport-inquiries/", TransportInquiryCreateView.as_view(), name="transport-inquiry-create"),
]
