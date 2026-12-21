"""Customer-facing SMS / e-mail copy in every language the sites offer (pl, en,
de). The language is the one the customer was browsing in when they booked
(Booking.language) or requested a login code — see config.sites.

Only messages addressed to the *customer* live here. Dispatcher and driver
notifications are internal and stay Polish in notifications.py.

The SMSAPI gateway garbles non-ASCII (see apps.accounts.sms), which strips
diacritics at send time. The German SMS copy is therefore spelled with
ae/oe/ue/ss up front ("Gueltig", not "Gültig" -> "Gultig"); English is ASCII
anyway. E-mail copy uses proper characters.

Placeholders: {site} brand name, {when} "dd.mm HH:MM (czas polski)"; amounts arrive
pre-formatted (see notifications._money).
"""

from apps.accounts.sms import sms_safe
from config.sites import DEFAULT_LANGUAGE

TEXTS = {
    "pl": {
        "otp_sms": "{site} - Twoj kod: {code}. Wazny {minutes} min.",
        # Appended to every {when} in customer messages: the time is Polish time.
        "polish_time": "czas polski",
        "tagline_dowieziemycie": "Twój sąsiad z busem",
        "tagline_transfer247": "Transfery lotniskowe bez stresu",
        # --- confirmation -------------------------------------------------
        "confirmed_sms": (
            "{site}: Rezerwacja na {when} potwierdzona! ZALICZKA do zaplaty teraz: {deposit} "
            "(to nie cala cena kursu - cena kursu: {price}). Aby kurs byl wazny, zaplac zaliczke w ciagu "
            "{minutes} min: {link}"
        ),
        "confirmed_sms_nolink": (
            "{site}: Rezerwacja na {when} potwierdzona! ZALICZKA do zaplaty teraz: {deposit} "
            "(to nie cala cena kursu - cena kursu: {price}). Aby kurs byl wazny, zaplac zaliczke w ciagu "
            "{minutes} min - zaloguj sie na stronie {site} i zaplac w panelu klienta."
        ),
        "confirmed_subject": "{site}: rezerwacja potwierdzona — zapłać zaliczkę",
        "confirmed_heading": "Rezerwacja potwierdzona!",
        "confirmed_line1": "Twoja rezerwacja na {when} została potwierdzona.",
        "confirmed_line2": "Cena całego kursu: {price}. Do zapłaty teraz: zaliczka {deposit} (to nie cała cena kursu).",
        "confirmed_line3": (
            "Aby kurs był ważny, zapłać zaliczkę w ciągu {minutes} minut — w przeciwnym razie rezerwacja "
            "wygaśnie. Możesz to zrobić przyciskiem poniżej albo linkiem z SMS-a."
        ),
        "confirmed_cta": "Zapłać zaliczkę",
        # --- price change -------------------------------------------------
        "price_changed_sms": "{site}: Cena Twojego kursu została zaktualizowana - nowa cena: {price}.",
        "price_changed_remaining": " Do dopłaty: {remaining}.",
        # --- driver en route ----------------------------------------------
        "en_route_sms": (
            "{site}: Kierowca {driver} jedzie do Ciebie! Kurs: {pickup}. "
            "Kod do sledzenia: {code}, aktywny od {active_from}."
        ),
        # --- ride lifecycle -----------------------------------------------
        "ride_started_sms": "{site}: Kurs się rozpoczął. Miłej podróży!",
        "ride_finished_sms": "{site}: Kurs zakończony. Dziękujemy za skorzystanie z naszych usług!",
        "ride_finished_subject": "{site}: kurs zakończony — dziękujemy",
        "ride_finished_heading": "Dziękujemy za skorzystanie z naszych usług!",
        "ride_finished_line": "Kurs został zakończony. Mamy nadzieję, że podróż minęła komfortowo.",
        "ride_finished_cta": "Zarezerwuj kolejny kurs",
        # --- reschedule ---------------------------------------------------
        "rescheduled_sms": "{site}: Termin Twojego kursu ({pickup} -> {dropoff}) zostal zmieniony z {old} na {new}.",
        "rescheduled_email_line": (
            "{site}: Termin Twojego kursu ({pickup} → {dropoff}) został zmieniony z {old} na {new}."
        ),
        "rescheduled_subject": "{site}: zmiana terminu kursu",
        "rescheduled_heading": "Zmiana terminu kursu",
        "rescheduled_cta": "Zobacz szczegóły w panelu",
        # --- cancellation by dispatcher -----------------------------------
        "cancelled_sms": "{site}: Twoj kurs na {when} ({pickup} -> {dropoff}) zostal anulowany. Przepraszamy za utrudnienia.",
        "cancelled_email_line": (
            "{site}: Twój kurs na {when} ({pickup} → {dropoff}) został anulowany. Przepraszamy za utrudnienia."
        ),
        "cancelled_subject": "{site}: kurs anulowany",
        "cancelled_heading": "Kurs anulowany",
        "cancelled_cta": "Zarezerwuj nowy termin",
        "currency_fallback": "zł",
        "deposit_link_sms": (
            "{site}: Przypomnienie - do zaplaty ZALICZKA {deposit} (nie cala cena kursu), "
            "aby kurs na {when} byl wazny. Zaplac do {deadline}: {link}"
        ),
        "remainder_link_sms": "{site}: Prosimy o zapłatę pozostałej kwoty {amount} za kurs na {when}: {link}",
        "payment_received_deposit_sms": (
            "{site}: Dziękujemy, otrzymaliśmy zaliczkę {amount}. Twój kurs na {when} jest potwierdzony!"
        ),
        "payment_received_remainder_sms": "{site}: Dziękujemy, otrzymaliśmy wpłatę {amount}. Kurs jest opłacony w całości.",
        "checkout_product_deposit": "Zaliczka za przejazd",
        "checkout_product_remainder": "Dopłata za przejazd",
        # --- manual payment link (dispatcher-made, no booking) -------------
        "manual_link_sms": "{site}: {product} - do zaplaty {amount}. Link wazny do {until}: {link}",
        "manual_link_subject": "{site}: link do płatności — {product}",
        "manual_link_heading": "Link do płatności",
        "manual_link_line_amount": "{product}: {amount}.",
        "manual_link_line_valid": "Link jest ważny do {until}. Płatność kartą{blik} na bezpiecznej stronie Stripe.",
        "manual_link_blik": " lub BLIK-iem",
        "manual_link_cta": "Zapłać {amount}",
        "manual_paid_subject": "{site}: potwierdzenie wpłaty {reference}",
        "manual_paid_heading": "Potwierdzenie wpłaty",
        "manual_paid_line_thanks": "Dziękujemy, otrzymaliśmy Twoją wpłatę.",
        "manual_paid_line_amount": "Kwota: {amount}",
        "manual_paid_line_product": "Tytuł: {product}",
        "manual_paid_line_description": "Opis: {description}",
        "manual_paid_line_date": "Data wpłaty: {when}",
        "manual_paid_line_reference": "Numer referencyjny: {reference}",
        "manual_paid_line_contact": "Masz pytania? Skontaktuj się z nami: {contact}.",
        "manual_paid_cta": "Przejdź na stronę",
    },
    "en": {
        "otp_sms": "{site} - Your code: {code}. Valid for {minutes} min.",
        # Appended to every {when} in customer messages: the time is Polish time.
        "polish_time": "Polish time",
        "tagline_dowieziemycie": "Your neighbourhood van",
        "tagline_transfer247": "Stress-free airport transfers",
        "confirmed_sms": (
            "{site}: Your booking for {when} is confirmed! DEPOSIT due now: {deposit} "
            "(not the full ride price - ride price: {price}). To keep the booking valid, pay the deposit "
            "within {minutes} min: {link}"
        ),
        "confirmed_sms_nolink": (
            "{site}: Your booking for {when} is confirmed! DEPOSIT due now: {deposit} "
            "(not the full ride price - ride price: {price}). To keep the booking valid, pay the deposit "
            "within {minutes} min - log in on the {site} website and pay in your account."
        ),
        "confirmed_subject": "{site}: booking confirmed — pay the deposit",
        "confirmed_heading": "Booking confirmed!",
        "confirmed_line1": "Your booking for {when} has been confirmed.",
        "confirmed_line2": "Full ride price: {price}. Due now: the deposit of {deposit} (not the full price).",
        "confirmed_line3": (
            "To keep your booking valid, please pay the deposit within {minutes} minutes — otherwise it "
            "will expire. Use the button below or the link from the text message."
        ),
        "confirmed_cta": "Pay the deposit",
        "price_changed_sms": "{site}: The price of your ride has been updated - new price: {price}.",
        "price_changed_remaining": " Remaining to pay: {remaining}.",
        "en_route_sms": (
            "{site}: Your driver {driver} is on the way! Ride: {pickup}. "
            "Tracking code: {code}, active from {active_from}."
        ),
        "ride_started_sms": "{site}: Your ride has started. Have a pleasant trip!",
        "ride_finished_sms": "{site}: Your ride is complete. Thank you for choosing us!",
        "ride_finished_subject": "{site}: ride completed — thank you",
        "ride_finished_heading": "Thank you for riding with us!",
        "ride_finished_line": "Your ride is complete. We hope you had a comfortable journey.",
        "ride_finished_cta": "Book another ride",
        "rescheduled_sms": "{site}: The time of your ride ({pickup} -> {dropoff}) has been changed from {old} to {new}.",
        "rescheduled_email_line": (
            "{site}: The time of your ride ({pickup} → {dropoff}) has been changed from {old} to {new}."
        ),
        "rescheduled_subject": "{site}: ride time changed",
        "rescheduled_heading": "Ride time changed",
        "rescheduled_cta": "View details in your account",
        "cancelled_sms": "{site}: Your ride on {when} ({pickup} -> {dropoff}) has been cancelled. We apologise for the inconvenience.",
        "cancelled_email_line": (
            "{site}: Your ride on {when} ({pickup} → {dropoff}) has been cancelled. "
            "We apologise for the inconvenience."
        ),
        "cancelled_subject": "{site}: ride cancelled",
        "cancelled_heading": "Ride cancelled",
        "cancelled_cta": "Book a new time",
        "currency_fallback": "PLN",
        "deposit_link_sms": (
            "{site}: Reminder - the DEPOSIT of {deposit} is due (not the full ride price) to keep your ride "
            "on {when} valid. Pay by {deadline}: {link}"
        ),
        "remainder_link_sms": "{site}: Please pay the remaining {amount} for your ride on {when}: {link}",
        "payment_received_deposit_sms": (
            "{site}: Thank you, we received your {amount} deposit. Your ride on {when} is confirmed!"
        ),
        "payment_received_remainder_sms": "{site}: Thank you, we received your {amount} payment. Your ride is paid in full.",
        "checkout_product_deposit": "Deposit for your ride",
        "checkout_product_remainder": "Remaining payment for your ride",
        "manual_link_sms": "{site}: {product} - amount due {amount}. Link valid until {until}: {link}",
        "manual_link_subject": "{site}: payment link — {product}",
        "manual_link_heading": "Payment link",
        "manual_link_line_amount": "{product}: {amount}.",
        "manual_link_line_valid": "The link is valid until {until}. Pay by card{blik} on Stripe's secure page.",
        "manual_link_blik": " or BLIK",
        "manual_link_cta": "Pay {amount}",
        "manual_paid_subject": "{site}: payment confirmation {reference}",
        "manual_paid_heading": "Payment confirmation",
        "manual_paid_line_thanks": "Thank you, we have received your payment.",
        "manual_paid_line_amount": "Amount: {amount}",
        "manual_paid_line_product": "For: {product}",
        "manual_paid_line_description": "Details: {description}",
        "manual_paid_line_date": "Paid on: {when}",
        "manual_paid_line_reference": "Reference number: {reference}",
        "manual_paid_line_contact": "Any questions? Contact us: {contact}.",
        "manual_paid_cta": "Visit our website",
    },
    "de": {
        "otp_sms": "{site} - Ihr Code: {code}. Gueltig {minutes} Min.",
        # Appended to every {when} in customer messages: the time is Polish time.
        "polish_time": "polnische Zeit",
        "tagline_dowieziemycie": "Ihr Nachbar mit dem Bus",
        "tagline_transfer247": "Stressfreie Flughafentransfers",
        "confirmed_sms": (
            "{site}: Ihre Buchung fuer {when} wurde bestaetigt! ANZAHLUNG jetzt faellig: {deposit} "
            "(nicht der volle Fahrpreis - Fahrpreis: {price}). Damit die Buchung gueltig bleibt, zahlen Sie "
            "die Anzahlung innerhalb von {minutes} Min.: {link}"
        ),
        "confirmed_sms_nolink": (
            "{site}: Ihre Buchung fuer {when} wurde bestaetigt! ANZAHLUNG jetzt faellig: {deposit} "
            "(nicht der volle Fahrpreis - Fahrpreis: {price}). Damit die Buchung gueltig bleibt, zahlen Sie "
            "die Anzahlung innerhalb von {minutes} Min. - melden Sie sich auf der Website {site} an und "
            "zahlen Sie im Kundenbereich."
        ),
        "confirmed_subject": "{site}: Buchung bestätigt — bitte Anzahlung leisten",
        "confirmed_heading": "Buchung bestätigt!",
        "confirmed_line1": "Ihre Buchung für {when} wurde bestätigt.",
        "confirmed_line2": "Voller Fahrpreis: {price}. Jetzt fällig: die Anzahlung von {deposit} (nicht der volle Preis).",
        "confirmed_line3": (
            "Damit Ihre Buchung gültig bleibt, zahlen Sie die Anzahlung bitte innerhalb von {minutes} Minuten — "
            "sonst verfällt sie. Nutzen Sie dazu die Schaltfläche unten oder den Link aus der SMS."
        ),
        "confirmed_cta": "Anzahlung leisten",
        "price_changed_sms": "{site}: Der Preis Ihrer Fahrt wurde aktualisiert - neuer Preis: {price}.",
        "price_changed_remaining": " Noch zu zahlen: {remaining}.",
        "en_route_sms": (
            "{site}: Ihr Fahrer {driver} ist auf dem Weg zu Ihnen! Fahrt: {pickup}. "
            "Tracking-Code: {code}, aktiv ab {active_from}."
        ),
        "ride_started_sms": "{site}: Ihre Fahrt hat begonnen. Gute Reise!",
        "ride_finished_sms": "{site}: Ihre Fahrt ist beendet. Vielen Dank, dass Sie uns gewaehlt haben!",
        "ride_finished_subject": "{site}: Fahrt beendet — vielen Dank",
        "ride_finished_heading": "Vielen Dank, dass Sie mit uns gefahren sind!",
        "ride_finished_line": "Ihre Fahrt ist beendet. Wir hoffen, Sie hatten eine angenehme Reise.",
        "ride_finished_cta": "Weitere Fahrt buchen",
        "rescheduled_sms": "{site}: Der Termin Ihrer Fahrt ({pickup} -> {dropoff}) wurde von {old} auf {new} geaendert.",
        "rescheduled_email_line": (
            "{site}: Der Termin Ihrer Fahrt ({pickup} → {dropoff}) wurde von {old} auf {new} geändert."
        ),
        "rescheduled_subject": "{site}: Fahrttermin geändert",
        "rescheduled_heading": "Fahrttermin geändert",
        "rescheduled_cta": "Details im Kundenbereich ansehen",
        "cancelled_sms": "{site}: Ihre Fahrt am {when} ({pickup} -> {dropoff}) wurde storniert. Wir bitten um Entschuldigung.",
        "cancelled_email_line": (
            "{site}: Ihre Fahrt am {when} ({pickup} → {dropoff}) wurde storniert. Wir bitten um Entschuldigung."
        ),
        "cancelled_subject": "{site}: Fahrt storniert",
        "cancelled_heading": "Fahrt storniert",
        "cancelled_cta": "Neuen Termin buchen",
        "currency_fallback": "PLN",
        "deposit_link_sms": (
            "{site}: Erinnerung - die ANZAHLUNG von {deposit} ist faellig (nicht der volle Fahrpreis), damit "
            "Ihre Fahrt am {when} gueltig bleibt. Zahlen Sie bis {deadline}: {link}"
        ),
        "remainder_link_sms": "{site}: Bitte zahlen Sie den Restbetrag von {amount} fuer Ihre Fahrt am {when}: {link}",
        "payment_received_deposit_sms": (
            "{site}: Vielen Dank, Ihre Anzahlung von {amount} ist eingegangen. Ihre Fahrt am {when} ist bestaetigt!"
        ),
        "payment_received_remainder_sms": (
            "{site}: Vielen Dank, Ihre Zahlung von {amount} ist eingegangen. Die Fahrt ist vollstaendig bezahlt."
        ),
        "checkout_product_deposit": "Anzahlung für Ihre Fahrt",
        "checkout_product_remainder": "Restzahlung für Ihre Fahrt",
        "manual_link_sms": "{site}: {product} - zu zahlen {amount}. Link gueltig bis {until}: {link}",
        "manual_link_subject": "{site}: Zahlungslink — {product}",
        "manual_link_heading": "Zahlungslink",
        "manual_link_line_amount": "{product}: {amount}.",
        "manual_link_line_valid": "Der Link ist gültig bis {until}. Zahlung per Karte{blik} auf der sicheren Stripe-Seite.",
        "manual_link_blik": " oder BLIK",
        "manual_link_cta": "{amount} bezahlen",
        "manual_paid_subject": "{site}: Zahlungsbestätigung {reference}",
        "manual_paid_heading": "Zahlungsbestätigung",
        "manual_paid_line_thanks": "Vielen Dank, Ihre Zahlung ist eingegangen.",
        "manual_paid_line_amount": "Betrag: {amount}",
        "manual_paid_line_product": "Verwendungszweck: {product}",
        "manual_paid_line_description": "Details: {description}",
        "manual_paid_line_date": "Zahlungsdatum: {when}",
        "manual_paid_line_reference": "Referenznummer: {reference}",
        "manual_paid_line_contact": "Fragen? Kontaktieren Sie uns: {contact}.",
        "manual_paid_cta": "Zur Website",
    },
}


def _is_sms(key: str) -> bool:
    return "sms" in key or key == "price_changed_remaining"  # the latter is appended to an SMS


def text(language: str, key: str, **values) -> str:
    """One customer-facing string in `language` (Polish if unknown). SMS
    strings come back as plain ASCII (see apps.accounts.sms.sms_safe) — what
    is stored and logged is exactly what the handset receives, including any
    diacritics in a customer-typed address or a driver's name."""
    catalog = TEXTS.get(language) or TEXTS[DEFAULT_LANGUAGE]
    result = catalog[key].format(**values)
    return sms_safe(result) if _is_sms(key) else result
