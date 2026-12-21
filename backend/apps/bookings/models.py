from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.accounts.models import Customer
from apps.fleet.models import Driver
from config.sites import DEFAULT_LANGUAGE, DEFAULT_SITE, LANGUAGE_CHOICES, SITE_CHOICES


class BookingSettings(models.Model):
    """One row per site (config.sites.SITE_CHOICES) — the knobs the confirm-
    before-pay workflow needs, all admin-editable without a deploy."""

    site = models.CharField(max_length=20, choices=SITE_CHOICES, unique=True, default=DEFAULT_SITE)
    bookings_paused = models.BooleanField(
        default=False,
        help_text=(
            "Wyłącza formularz rezerwacji na stronie (np. na czas urlopu). Niezależne od statusu "
            "kierowców — kurs można zarezerwować z wyprzedzeniem nawet gdy żaden kierowca akurat "
            "nie jest 'Aktywny (wolny)'."
        ),
    )
    deposit_amount = models.DecimalField(
        max_digits=7, decimal_places=2, default=100,
        help_text=(
            "Domyślna zaliczka w PLN (dla klientów płacących w złotówkach), gdy rezerwacja nie ma własnej. "
            "Nie więcej niż podany niżej procent ceny kursu; zaokrąglana do pełnych złotych."
        ),
    )
    deposit_amount_eur = models.DecimalField(
        max_digits=7, decimal_places=2, default=25,
        help_text=(
            "Domyślna zaliczka w EUR (dla klientów w języku innym niż polski), gdy rezerwacja nie ma własnej. "
            "Nie więcej niż podany niżej procent ceny kursu; zaokrąglana do pełnych euro."
        ),
    )
    deposit_max_percent = models.PositiveSmallIntegerField(
        default=50,
        help_text="Domyślna zaliczka nie przekroczy tego procentu ceny kursu (np. 50 = połowa).",
    )
    payment_window_minutes = models.PositiveSmallIntegerField(
        default=60,
        help_text="Ile minut klient ma na zapłatę zaliczki po potwierdzeniu, zanim rezerwacja wygaśnie.",
    )
    eur_exchange_rate = models.DecimalField(
        max_digits=6, decimal_places=4, default="4.3000",
        help_text=(
            "Ile PLN za 1 EUR — do przeliczenia zaliczki/reszty dla klientów płacących w EUR, gdy kurs "
            "nie ma własnej ceny w EUR (np. rezerwacje z mapy na dowieziemycie.pl). Kursy katalogowe "
            "transfer247.pl liczą EUR ze swojej ceny w EUR."
        ),
    )
    driver_buffer_minutes = models.PositiveSmallIntegerField(
        default=60,
        help_text=(
            "Minimalny odstęp (w obie strony) między godzinami dwóch potwierdzonych kursów — "
            "czas na powrót kierowcy do bazy. Nowe rezerwacje w tym oknie są odrzucane."
        ),
    )
    dispatcher_phone = models.CharField(
        max_length=16, blank=True, help_text="Numer, na który idzie SMS o nowej rezerwacji do potwierdzenia.",
    )
    dispatcher_email = models.EmailField(
        blank=True, help_text="Adres, na który idzie e-mail o nowej rezerwacji do potwierdzenia.",
    )

    class Meta:
        verbose_name = "Ustawienia rezerwacji"
        verbose_name_plural = "Ustawienia rezerwacji"

    def __str__(self):
        return f"Ustawienia rezerwacji ({self.get_site_display()})"

    @classmethod
    def for_site(cls, site: str) -> "BookingSettings":
        settings, _ = cls.objects.get_or_create(site=site)
        return settings


class DaysOff(models.Model):
    """A period the driver doesn't work (holiday). While active it is shown
    above the booking form and no ride can be booked for those days; other
    dates stay bookable (unlike BookingSettings.bookings_paused)."""

    is_active = models.BooleanField(
        "aktywna", default=True,
        help_text="Włączona: baner nad formularzem i blokada tych dni. Wyłączona: strona działa normalnie.",
    )
    date_from = models.DateField("od (pierwszy dzień wolny)")
    date_to = models.DateField("do (ostatni dzień wolny, włącznie)")
    site = models.CharField(
        "strona", max_length=20, choices=SITE_CHOICES, blank=True, help_text="Puste = obie strony.",
    )
    message_pl = models.CharField(
        "własny tekst (PL)", max_length=300, blank=True,
        help_text=(
            "Opcjonalnie. Puste pole = gotowy tekst w danym języku: „W tych dniach nie pracujemy…”. "
            "Daty są zawsze pokazywane w nagłówku banera, nie trzeba ich tu wpisywać."
        ),
    )
    message_en = models.CharField("własny tekst (EN)", max_length=300, blank=True)
    message_de = models.CharField("własny tekst (DE)", max_length=300, blank=True)

    class Meta:
        ordering = ["-date_from"]
        verbose_name = "Przerwa w pracy (urlop)"
        verbose_name_plural = "Przerwy w pracy (urlop)"

    def __str__(self):
        return f"{self.date_from:%d.%m.%Y} – {self.date_to:%d.%m.%Y}"

    def clean(self):
        if self.date_from and self.date_to and self.date_to < self.date_from:
            raise ValidationError({"date_to": "Data „do” jest wcześniejsza niż data „od” — sprawdź rok."})

    @classmethod
    def current_for_site(cls, site: str):
        """Active periods that aren't over yet, soonest first."""
        return cls.objects.filter(
            is_active=True, site__in=["", site], date_to__gte=timezone.localdate(),
        ).order_by("date_from")


class PricingTier(models.Model):
    """A distance bracket with two prices — booked in advance vs. on-demand.

    Brackets work like tax brackets: the smallest `max_distance_km` that is
    still >= the route distance wins. E.g. rows (25, 149, 199) and
    (30, 199, 249) mean "up to 25 km: 149 zł reserved / 199 zł on-demand",
    "25-30 km: 199 zł / 249 zł". A route longer than the largest bracket gets
    a custom quote (price=None on the booking).
    """

    max_distance_km = models.PositiveSmallIntegerField(
        unique=True, help_text="Górna granica tej taryfy (km rzeczywistej trasy)."
    )
    price_reserved = models.DecimalField(
        max_digits=7, decimal_places=2,
        help_text="Cena przy rezerwacji z wyprzedzeniem (patrz ADVANCE_BOOKING_THRESHOLD_HOURS).",
    )
    price_on_demand = models.DecimalField(
        max_digits=7, decimal_places=2,
        help_text="Cena przy zamówieniu na już / bez wcześniejszej rezerwacji.",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["max_distance_km"]
        verbose_name = "Taryfa odległościowa"
        verbose_name_plural = "Taryfy odległościowe"

    def __str__(self):
        return f"do {self.max_distance_km} km · {self.price_reserved} zł / {self.price_on_demand} zł"

    @classmethod
    def find_matching(cls, distance_km) -> "PricingTier | None":
        if distance_km is None:
            return None
        return (
            cls.objects.filter(is_active=True, max_distance_km__gte=distance_km)
            .order_by("max_distance_km")
            .first()
        )


class LocalFarePolicy(models.Model):
    """Singleton. Gate for switching a booking from the flat distance-tier
    price list to a taxi-style per-km fare.

    The tier table (`PricingTier`) is tuned for the Kraków-commute pattern —
    a proper dispatch toward the city. But when a free driver (or one about
    to be free — see their active booking's dropoff) is already close to the
    pickup point, a short local hop near their base (e.g. Rybna→Czernichów)
    shouldn't cost the same as a 25 km trip into Kraków. In that case we
    price the trip as `minimum_fare` for the first `included_km`, plus
    `price_per_km` for each km beyond that — instead of looking up a tier —
    as long as the route itself isn't longer than `local_max_distance_km`
    (past that it's corridor territory, not a local hop, so it falls
    through to the tier table same as any other pickup outside the
    proximity radius).
    """

    proximity_threshold_km = models.DecimalField(
        max_digits=5, decimal_places=1, default=10.0,
        help_text=(
            "Jeśli najbliższy znany kierowca (wolny, albo kończący bieżący kurs) jest "
            "bliżej niż X km od miejsca odbioru, stosujemy taryfę lokalną zamiast cennika."
        ),
    )
    included_km = models.PositiveSmallIntegerField(
        default=10, help_text="Ile km trasy pokrywa stawka minimalna, zanim naliczy się cena za km.",
    )
    local_max_distance_km = models.PositiveSmallIntegerField(
        default=20,
        help_text="Powyżej ilu km trasy taryfa lokalna przestaje obowiązywać (dalej liczymy z cennika strefowego).",
    )
    price_per_km = models.DecimalField(
        max_digits=5, decimal_places=2, default=4.00, help_text="Cena za każdy km powyżej included_km.",
    )
    minimum_fare = models.DecimalField(
        max_digits=6, decimal_places=2, default=49.00, help_text="Stawka za pierwsze included_km trasy.",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Taryfa lokalna"
        verbose_name_plural = "Taryfa lokalna"

    def __str__(self):
        return f"Taryfa lokalna · {self.minimum_fare} zł do {self.included_km} km, potem {self.price_per_km} zł/km"


class Coupon(models.Model):
    class DiscountType(models.TextChoices):
        PERCENT = "PERCENT", "Procentowy"
        FIXED = "FIXED", "Kwotowy"

    code = models.CharField(max_length=32, unique=True)
    discount_type = models.CharField(max_length=10, choices=DiscountType.choices, default=DiscountType.PERCENT)
    value = models.DecimalField(
        max_digits=6, decimal_places=2,
        help_text="Dla typu procentowego: liczba 0-100. Dla kwotowego: złotówki.",
    )
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    max_uses = models.PositiveIntegerField(null=True, blank=True, help_text="Puste = bez limitu.")
    used_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-valid_from"]
        verbose_name = "Kupon rabatowy"
        verbose_name_plural = "Kupony rabatowe"

    def __str__(self):
        return f"{self.code} ({self.get_discount_type_display()} {self.value})"

    def is_valid(self):
        from django.utils import timezone

        now = timezone.now()
        if not self.is_active or not (self.valid_from <= now <= self.valid_until):
            return False
        if self.max_uses is not None and self.used_count >= self.max_uses:
            return False
        return True

    def apply(self, price):
        if self.discount_type == self.DiscountType.PERCENT:
            discounted = price * (1 - self.value / 100)
        else:
            discounted = price - self.value
        return max(discounted, 0)


REFERRAL_SOURCE_CHOICES = [
    ("google", "Google (wyszukiwarka)"),
    ("google_ads", "Reklama Google"),
    ("ai", "ChatGPT / AI"),
    ("friends", "Znajomi"),
    ("other", "Inne"),
]


class Booking(models.Model):
    class Status(models.TextChoices):
        NOWA = "NOWA", "Nowa (oczekuje na potwierdzenie)"
        POTWIERDZONA = "POTWIERDZONA", "Potwierdzona (oczekuje na zaliczkę)"
        OPLACONA = "OPLACONA", "Opłacona (czeka na kierowcę)"
        KIEROWCA_W_DRODZE = "KIEROWCA_W_DRODZE", "Kierowca w drodze"
        W_TRAKCIE = "W_TRAKCIE", "W trakcie kursu"
        ZAKONCZONA = "ZAKONCZONA", "Zakończona"
        ANULOWANA = "ANULOWANA", "Anulowana"

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="bookings")
    site = models.CharField(
        max_length=20, choices=SITE_CHOICES, default=DEFAULT_SITE,
        help_text="Z której marki przyszła ta rezerwacja — decyduje m.in. o brandingu SMS-a do klienta.",
    )
    language = models.CharField(
        max_length=2, choices=LANGUAGE_CHOICES, default=DEFAULT_LANGUAGE,
        help_text=(
            "Język, w którym klient korzystał ze strony przy rezerwacji — w tym języku dostaje SMS-y i e-maile "
            "(kod, potwierdzenie, kierowca w drodze, zmiana terminu, anulowanie). Powiadomienia dla "
            "dyspozytora i kierowców zawsze po polsku."
        ),
    )
    payment_currency = models.CharField(
        max_length=3, choices=[("pln", "PLN"), ("eur", "EUR")], default="pln",
        help_text=(
            "Waluta, w której klient płaci zaliczkę i resztę (link SMS). Ustawiana automatycznie: klient "
            "w języku innym niż polski płaci w EUR. Możesz to zmienić ręcznie przed wysłaniem linku."
        ),
    )
    pay_token = models.CharField(
        max_length=16, unique=True, null=True, blank=True, editable=False,
        help_text="Losowy token w krótkim linku do płatności (/pay/<token>) z SMS-a — bez logowania.",
    )
    payment_link_sent_at = models.DateTimeField(
        null=True, blank=True, editable=False,
        help_text="Kiedy ostatnio wysłano klientowi SMS-em link do płatności.",
    )
    pickup_address = models.CharField(max_length=200)
    pickup_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    pickup_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    dropoff_address = models.CharField(max_length=200)
    dropoff_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    dropoff_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    scheduled_at = models.DateTimeField()
    passenger_count = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        help_text="Liczba osób — pomaga zdecydować, czy wysłać bus czy auto osobowe.",
    )
    child_seat_ages = models.JSONField(
        default=list, blank=True,
        help_text="Wiek dzieci, dla których trzeba przygotować fotelik lub podkładkę.",
    )
    bike_count = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(4)],
        help_text="Liczba rowerów do przewiezienia na bagażniku Thule VeloSpace (0-4).",
    )
    flight_number = models.CharField(
        max_length=20, blank=True,
        help_text="Opcjonalny numer lotu (transfery lotniskowe) — pozwala dyspozytorowi sprawdzić opóźnienia.",
    )
    referral_source = models.CharField(
        "Skąd o nas wie", max_length=20, choices=REFERRAL_SOURCE_CHOICES, blank=True,
        help_text="Odpowiedź klienta z formularza rezerwacji (opcjonalna) — puste = nie wybrał.",
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NOWA)
    distance_km = models.DecimalField(
        max_digits=6, decimal_places=1, null=True, blank=True,
        help_text="Rzeczywista odległość trasy (OSRM), zapisana w momencie rezerwacji.",
    )
    duration_minutes = models.PositiveSmallIntegerField(
        null=True, blank=True,
        help_text=(
            "Ile minut ten kurs zajmuje kierowcy w obie strony — zrzut z FixedRoute/Tour.duration_minutes "
            "w momencie rezerwacji (katalogowe rezerwacje transfer247.pl). Puste = używany jest domyślny "
            "bufor z Ustawień rezerwacji (has_conflicting_booking w apps.bookings.availability)."
        ),
    )
    pricing_tier = models.ForeignKey(
        PricingTier, on_delete=models.SET_NULL, null=True, blank=True,
        help_text="Taryfa dopasowana wg dystansu w momencie rezerwacji (puste przy taryfie lokalnej).",
    )
    pricing_mode = models.CharField(
        max_length=10,
        choices=[("tier", "Cennik odległościowy"), ("local", "Taryfa lokalna")],
        default="tier",
        help_text="Jak wyliczono cenę: cennik odległościowy czy taryfa lokalna (bliski kierowca).",
    )
    is_reserved = models.BooleanField(
        default=True,
        help_text="Czy zamówiono z wyprzedzeniem (cena rezerwacji) czy na już (cena bez rezerwacji).",
    )
    price = models.DecimalField(
        max_digits=7, decimal_places=2, null=True, blank=True,
        help_text="Cena z dopasowanej taryfy (po rabacie kuponu). Puste = wycena indywidualna.",
    )
    price_eur = models.DecimalField(
        max_digits=7, decimal_places=2, null=True, blank=True,
        help_text=(
            "Migawka FixedRouteVehiclePrice/TourVehiclePrice.price_eur w momencie rezerwacji — tylko dla "
            "rezerwacji z katalogu transfer247.pl. Puste = płatność w EUR niedostępna dla tego kursu "
            "(price zostaje jedynym źródłem prawdy o cenie; price_eur tylko odblokowuje płatność w EUR)."
        ),
    )
    # Set only for catalog-mode bookings (transfer247.pl's fixed-price routes
    # and tours, created via CatalogBookingCreateView) — at most one of
    # fixed_route/tour is ever set. dowieziemycie.pl's map-based bookings
    # (BookingCreateView) leave all three null, unchanged.
    fixed_route = models.ForeignKey(
        "content.FixedRoute", on_delete=models.SET_NULL, null=True, blank=True,
    )
    tour = models.ForeignKey(
        "content.Tour", on_delete=models.SET_NULL, null=True, blank=True,
    )
    vehicle = models.ForeignKey(
        "fleet.Vehicle", on_delete=models.SET_NULL, null=True, blank=True,
    )
    assigned_driver = models.ForeignKey(
        Driver, on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings"
    )
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings")
    created_at = models.DateTimeField(auto_now_add=True)

    # Confirm-before-pay workflow: NOWA (just created) -> POTWIERDZONA (dispatcher
    # reviewed/adjusted price) -> OPLACONA (customer paid the deposit within the
    # payment window) -> normal driver-assignment flow picks up from there.
    confirmed_at = models.DateTimeField(null=True, blank=True)
    payment_deadline = models.DateTimeField(
        "Czas na zapłatę zaliczki", null=True, blank=True,
        help_text=(
            "Do kiedy klient ma zapłacić zaliczkę (ustawiane przy potwierdzeniu, ale możesz je ręcznie zmienić). "
            "Po tym czasie niezapłacona rezerwacja jest automatycznie anulowana (cron co 5 min), a link do płatności "
            "przestaje działać."
        ),
    )
    deposit_amount = models.DecimalField(
        "Zaliczka w PLN", max_digits=7, decimal_places=2, null=True, blank=True,
        help_text=(
            "Zaliczka do zapłaty w złotówkach (klient w języku polskim). Ustaw ją przed potwierdzeniem albo zostaw "
            "puste — wtedy przy potwierdzeniu wyliczy się domyślna z Ustawień rezerwacji (np. 100 zł, nie więcej "
            "niż 50% ceny, do pełnych złotych)."
        ),
    )
    deposit_amount_eur = models.DecimalField(
        "Zaliczka w EUR", max_digits=7, decimal_places=2, null=True, blank=True,
        help_text=(
            "Zaliczka do zapłaty w euro (klient w innym języku niż polski). Puste = domyślna z Ustawień rezerwacji "
            "(np. 25 EUR, nie więcej niż 50% ceny w EUR, do pełnych euro)."
        ),
    )
    remainder_amount = models.DecimalField(
        "Do zapłaty na koniec — PLN", max_digits=7, decimal_places=2, null=True, blank=True,
        help_text=(
            "Kwota ustalona ręcznie do zapłaty po zaliczce (np. po targach albo gdy cena wzrosła w trakcie kursu). "
            "Puste = cena kursu minus zaliczka. Używana przez link do dopłaty."
        ),
    )
    remainder_amount_eur = models.DecimalField(
        "Do zapłaty na koniec — EUR", max_digits=7, decimal_places=2, null=True, blank=True,
        help_text="To samo w euro (klient płacący w EUR). Puste = cena w EUR minus zaliczka w EUR.",
    )
    paid_at = models.DateTimeField(null=True, blank=True, help_text="Kiedy zaliczka (lub pełna kwota) wpłynęła.")
    remainder_paid_at = models.DateTimeField(
        null=True, blank=True,
        help_text=(
            "Kiedy reszta należności (price - deposit_amount) wpłynęła — ustawiane też razem z paid_at "
            "przy płatności całej kwoty od razu. Kurs jest opłacony w całości dokładnie wtedy, gdy to pole "
            "nie jest puste."
        ),
    )

    # Low-friction alternative to logging in to watch a driver: a 4-digit
    # code, generated when a driver accepts the booking. Its validity
    # window is anchored to the *scheduled ride time*, not to when it was
    # generated — a booking made days in advance for a ride at 20:00 gets a
    # code valid from 19:00 (an hour early, in case the driver runs ahead)
    # through a few hours after, not "1h from whenever a driver happened to
    # accept it". Anyone with the code can watch this one booking's live
    # position via /sledz, no account required — sent to the customer in
    # the same "driver is on the way" SMS. Low entropy (10,000
    # combinations) is an accepted tradeoff: it's scoped to a single
    # booking, time-boxed to the ride, and only ever exposes a GPS
    # position, nothing sensitive.
    tracking_code = models.CharField(max_length=4, blank=True)
    tracking_code_valid_from = models.DateTimeField(null=True, blank=True)
    tracking_code_expires_at = models.DateTimeField(null=True, blank=True)

    # Actual pickup/drop-off timestamps (KIEROWCA_W_DRODZE->W_TRAKCIE and
    # W_TRAKCIE->ZAKONCZONA respectively) — distinct from scheduled_at, which
    # is only ever the planned time. Lets the driver app show real ride
    # duration in Historia instead of just the plan.
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-scheduled_at"]
        verbose_name = "Rezerwacja"
        verbose_name_plural = "Rezerwacje"

    def __str__(self):
        return f"{self.customer} · {self.pickup_address} → {self.dropoff_address} ({self.scheduled_at:%Y-%m-%d %H:%M})"

    class PaymentState(models.TextChoices):
        UNPAID = "UNPAID", "Nieopłacona"
        DEPOSIT_PAID = "DEPOSIT_PAID", "Opłacono zaliczkę"
        PAID_IN_FULL = "PAID_IN_FULL", "Opłacono całość"

    @property
    def payment_state(self) -> str:
        """How much has been paid, independent of the ride's progress: the
        balance often lands after the ride (ZAKONCZONA), so `status` alone
        cannot say it. remainder_paid_at is also set for a one-go full payment."""
        if self.remainder_paid_at is not None:
            return self.PaymentState.PAID_IN_FULL
        if self.paid_at is not None:
            return self.PaymentState.DEPOSIT_PAID
        return self.PaymentState.UNPAID


class Payment(models.Model):
    """One row per Stripe PaymentIntent attempt — a log/audit layer under
    Booking.paid_at/deposit_amount (those stay the single source of truth for
    "is the deposit settled"). Needed so the webhook can look up which
    booking a `payment_intent.succeeded` event belongs to, and so it can
    no-op on a re-delivered event instead of double-processing it."""

    class Kind(models.TextChoices):
        DEPOSIT = "DEPOSIT", "Zaliczka"
        REMAINDER = "REMAINDER", "Dopłata"
        FULL = "FULL", "Pełna kwota"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Oczekuje"
        SUCCEEDED = "SUCCEEDED", "Opłacone"
        FAILED = "FAILED", "Nieudane"

    class Currency(models.TextChoices):
        PLN = "pln", "PLN"
        EUR = "eur", "EUR"

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="payments")
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.DEPOSIT)
    amount = models.DecimalField(max_digits=7, decimal_places=2)
    currency = models.CharField(max_length=3, choices=Currency.choices, default=Currency.PLN)
    # Blank until the customer actually pays through a Checkout link (the
    # PaymentIntent is only created by Stripe at that moment) — the webhook
    # then matches the payment by `payment_id` metadata and fills this in.
    stripe_payment_intent_id = models.CharField(max_length=64, unique=True, null=True, blank=True)
    stripe_checkout_session_id = models.CharField(
        max_length=100, blank=True, db_index=True,
        help_text="Sesja Stripe Checkout, jeśli to płatność z linku wysłanego SMS-em.",
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Płatność"
        verbose_name_plural = "Płatności"

    def __str__(self):
        symbol = "zł" if self.currency == self.Currency.PLN else "€"
        return f"{self.booking} · {self.get_kind_display()} · {self.amount} {symbol} ({self.get_status_display()})"


class ManualPaymentLink(models.Model):
    """A Stripe payment the dispatcher creates by hand in the driver app —
    a customer who rang to pay a deposit without booking on the site. Not
    tied to a Booking (Payment requires one and the booking webhook flow
    relies on that), so it has its own row, status and webhook branch. It
    is paid through the same short link as bookings: /pay/<token>."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Oczekuje"
        PAID = "PAID", "Opłacony"
        EXPIRED = "EXPIRED", "Wygasł"
        CANCELLED = "CANCELLED", "Anulowany"

    class Currency(models.TextChoices):
        PLN = "pln", "PLN"
        EUR = "eur", "EUR"

    # The lifetimes the dispatcher can pick, in hours. Stripe caps a Checkout
    # Session at 24 h, but the session is created only when the customer
    # clicks, so a longer link would still work (see manual_payment_links).
    VALID_HOURS = (1, 12, 24)
    DEFAULT_VALID_HOURS = 12

    # Stripe's minimum charge per currency.
    MIN_AMOUNT = {"pln": Decimal("2.00"), "eur": Decimal("0.50")}

    site = models.CharField("marka", max_length=20, choices=SITE_CHOICES)
    language = models.CharField("język klienta", max_length=2, choices=LANGUAGE_CHOICES, default=DEFAULT_LANGUAGE)
    currency = models.CharField("waluta", max_length=3, choices=Currency.choices, default=Currency.PLN)
    product_name = models.CharField("nazwa produktu", max_length=120)
    description = models.CharField(
        "opis", max_length=500, blank=True, help_text="Widoczny dla klienta na stronie płatności Stripe.",
    )
    amount = models.DecimalField("kwota", max_digits=8, decimal_places=2)
    customer_name = models.CharField("klient", max_length=120)
    customer_email = models.EmailField("e-mail klienta")
    customer_phone = models.CharField("telefon klienta", max_length=20, blank=True)
    token = models.CharField(max_length=16, unique=True, editable=False)
    expires_at = models.DateTimeField("ważny do")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    stripe_checkout_session_id = models.CharField(max_length=100, blank=True, editable=False)
    stripe_payment_intent_id = models.CharField(max_length=64, unique=True, null=True, blank=True, editable=False)
    paid_at = models.DateTimeField("opłacono", null=True, blank=True, editable=False)
    paid_amount = models.DecimalField(
        "wpłacono", max_digits=8, decimal_places=2, null=True, blank=True, editable=False,
        help_text="Kwota, która faktycznie wpłynęła według Stripe.",
    )
    created_by = models.ForeignKey(
        Driver, on_delete=models.SET_NULL, null=True, blank=True, related_name="manual_payment_links",
        verbose_name="utworzył",
    )
    note = models.CharField("notatka wewnętrzna", max_length=300, blank=True)
    booking = models.ForeignKey(
        Booking, on_delete=models.SET_NULL, null=True, blank=True, related_name="manual_payment_links",
        verbose_name="rezerwacja",
        help_text="Opcjonalne powiązanie z rezerwacją. Nie zmienia statusu rezerwacji.",
    )
    link_sent_email_at = models.DateTimeField("link wysłany e-mailem", null=True, blank=True, editable=False)
    link_sent_sms_at = models.DateTimeField("link wysłany SMS-em", null=True, blank=True, editable=False)
    confirmation_sent_at = models.DateTimeField(
        "potwierdzenie wysłane", null=True, blank=True, editable=False,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Ręczny link płatności"
        verbose_name_plural = "Ręczne linki płatności"

    def __str__(self):
        return f"{self.reference} · {self.customer_name} · {self.amount} {self.get_currency_display()}"

    @property
    def effective_status(self) -> str:
        """PENDING past expires_at reads as EXPIRED right away — no waiting
        for the cron to write it."""
        if self.status == self.Status.PENDING and self.expires_at and timezone.now() >= self.expires_at:
            return self.Status.EXPIRED
        return self.status

    @property
    def reference(self) -> str:
        prefix = "T247" if self.site == "transfer247" else "DC"
        return f"{prefix}-M-{self.pk or 0:06d}"
