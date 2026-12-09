import { apiFetch } from "@/lib/api";
import { getGoodsPricing } from "@/lib/rates";
import type {
  BlogPost,
  ContactInfo,
  EventDriverPricing,
  EventOfferListItem,
  LocalFarePolicy,
  LocalRoute,
  PricingTier,
  ServicePageListItem,
  Vehicle,
} from "@/lib/types";

/** /llms.txt (llmstxt.org): a plain-text map of the site for AI assistants
 * (ChatGPT search, Perplexity, Claude). Every price, route, event, service
 * page and guide comes from the backend, so the file never goes stale:
 * apiFetch tags its requests, and a change in Django Admin expires them
 * (POST /api/revalidate). The hour below is only the fallback. Every backend
 * call has a fallback, so a backend outage still yields a valid file with
 * the fixed sections instead of a 500. Links use the same /pl URLs as
 * sitemap.xml. Wording rule: this is passenger transport, never "taksówka". */
export const revalidate = 3600;

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://dowieziemycie.pl";

function url(path: string): string {
  return `${SITE_URL}/pl${path}`;
}

/** One-line plain text: no HTML/Markdown, no line breaks, no brackets that
 * would break a Markdown link label. */
function oneLine(text: string | null | undefined): string {
  return (text ?? "")
    .replace(/<[^>]*>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/[*_#`[\]]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

function zl(value: string | number): string {
  const n = Number(value);
  return `${Number.isInteger(n) ? n : n.toFixed(2)} zł`;
}

/** "06:00:00" -> "6:00". */
function hour(value: string): string {
  return value.slice(0, 5).replace(/^0/, "");
}

/** First sentence of a CMS lead/excerpt, so each list line stays short. */
function firstSentence(text: string): string {
  const clean = oneLine(text);
  const match = clean.match(/^.*?[.!?](\s|$)/);
  return (match ? match[0] : clean).trim();
}

function line(label: string, href: string, note?: string): string {
  return `- [${oneLine(label)}](${href})${note ? `: ${note}` : ""}`;
}

export async function GET() {
  const [contact, vehicles, tiers, localFare, eventPricing, goodsPricing, routes, events, servicePages, posts] =
    await Promise.all([
      apiFetch<ContactInfo>("/api/contact-info/").catch(() => null),
      apiFetch<Vehicle[]>("/api/fleet/vehicles/").catch(() => [] as Vehicle[]),
      apiFetch<PricingTier[]>("/api/pricing-tiers/").catch(() => [] as PricingTier[]),
      apiFetch<LocalFarePolicy>("/api/local-fare-policy/").catch(() => null),
      apiFetch<EventDriverPricing>("/api/event-driver-pricing/").catch(() => null),
      getGoodsPricing(),
      apiFetch<LocalRoute[]>("/api/routes/").catch(() => [] as LocalRoute[]),
      apiFetch<EventOfferListItem[]>("/api/events/").catch(() => [] as EventOfferListItem[]),
      apiFetch<ServicePageListItem[]>("/api/service-pages/").catch(() => [] as ServicePageListItem[]),
      apiFetch<BlogPost[]>("/api/blog/").catch(() => [] as BlogPost[]),
    ]);

  const vehicle = vehicles[0];
  const vehicleText = vehicle ? `busem ${oneLine(`${vehicle.name} ${vehicle.model}`)} (${vehicle.seats} miejsc)` : "busem";
  const sortedTiers = [...tiers].sort((a, b) => a.max_distance_km - b.max_distance_km);
  const indexablePages = servicePages.filter((page) => !page.noindex);

  const lines: string[] = [
    "# dowieziemycie.pl",
    "",
    `> Lokalny przewóz osób i rzeczy ${vehicleText} spod Krakowa: gminy Czernichów, Liszki i Alwernia (Rybna, Liszki, Kaszów, Czernichów, Sanka, Przeginia Narodowa, Alwernia) oraz kursy do i z Krakowa. 24/7, także w nocy i w niedziele. Jeden stały kierowca, stała cena znana przed kursem, podgląd pozycji auta na mapie na żywo.`,
    "",
    "## Kontakt",
    "",
  ];

  if (contact) {
    lines.push(
      `- Telefon / WhatsApp: ${contact.phone_display} (https://wa.me/${contact.phone.replace(/\D/g, "")})`,
      `- E-mail: ${contact.email}`,
    );
  }
  lines.push(`- Rezerwacja online: ${url("/rezerwacja")}`);
  if (contact) {
    lines.push(
      `- Baza: ${contact.address_street}, ${contact.address_postal_code} ${contact.address_city}. ${contact.legal_name}, NIP ${contact.nip}`,
    );
  }
  lines.push("- Licencjonowany przewoźnik nr 5/2026, pojazd ubezpieczony", "");

  lines.push("## Cennik (ceny brutto z VAT, bez dopłat nocnych i weekendowych)", "");
  if (localFare) {
    lines.push(
      `- Kurs lokalny (odbiór do ${Number(localFare.proximity_threshold_km)} km od Rybnej, cała trasa do ${localFare.local_max_distance_km} km): ${zl(localFare.minimum_fare)} za pierwsze ${localFare.included_km} km, potem ${zl(localFare.price_per_km)}/km.`,
    );
  }
  for (const tier of sortedTiers) {
    lines.push(
      `- Do ${tier.max_distance_km} km: ${zl(tier.price_reserved)} z wyprzedzeniem, ${zl(tier.price_on_demand)} na już.`,
    );
  }
  if (sortedTiers.length > 0) {
    lines.push(`- Powyżej ${sortedTiers[sortedTiers.length - 1].max_distance_km} km: wycena indywidualna.`);
  }
  if (eventPricing) {
    const wedding = events.find((event) => event.slug.includes("wesel") && event.price_from);
    lines.push(
      `- Kierowca na wesele lub imprezę: ${zl(eventPricing.day_hourly_rate)}/godz. (od ${hour(eventPricing.day_starts_at)}), ${zl(eventPricing.night_hourly_rate)}/godz. (od ${hour(eventPricing.night_starts_at)}), dojazdy ${zl(eventPricing.price_per_100km)} za każde 100 km.${wedding?.price_from ? ` Wesela od ${zl(wedding.price_from)}.` : ""}`,
    );
  }
  if (goodsPricing) {
    lines.push(
      `- Transport rzeczy: ${zl(goodsPricing.hourly_rate)}/godz. (od ${hour(goodsPricing.day_starts_at)}), ${zl(goodsPricing.night_hourly_rate)}/godz. (od ${hour(goodsPricing.night_starts_at)}), ${zl(goodsPricing.price_per_100km)} za każde 100 km, przyczepa ${zl(goodsPricing.trailer_price_per_day)}/doba, ${goodsPricing.loading_price_from ? `pomoc przy załadunku od ${zl(goodsPricing.loading_price_from)}` : "pomoc przy załadunku wyceniana indywidualnie"}.`,
    );
  }
  lines.push(`- Szczegóły: ${url("/cennik")}`, "");

  if (routes.length > 0) {
    lines.push("## Kierunki z Krakowa", "");
    for (const route of routes) {
      const town = oneLine(route.destination_town);
      const label = town.startsWith("Lotnisko") ? town : `Kraków – ${town}`;
      const price = route.example_price ? `od ${zl(route.example_price)}` : "wycena indywidualna";
      lines.push(line(label, url(`/trasa/${route.slug}`), price));
    }
    lines.push("");
  }

  lines.push(
    "## Usługi",
    "",
    line("Lokalny przewóz osób", url("/lokalny-przewoz-osob"), "dojazdy do pracy, szkoły, lekarza, na dworzec."),
    line("Zamiast taxi: Czernichów, Rybna, Alwernia", url("/zamiast-taxi-czernichow"), "przewóz osób busem ze stałą ceną znaną przed kursem."),
    line("Nocny powrót z Krakowa", url("/nocny-transfer-krakow"), "gdy nie ma już komunikacji."),
  );
  // Parent service pages first, each followed by its subpages.
  for (const page of indexablePages.filter((p) => !p.parent_slug)) {
    lines.push(line(page.title_pl, url(`/${page.slug}`), firstSentence(page.lead_pl)));
    for (const child of indexablePages.filter((p) => p.parent_slug === page.slug)) {
      lines.push(line(child.title_pl, url(`/${page.slug}/${child.slug}`), firstSentence(child.lead_pl)));
    }
  }
  for (const event of events) {
    const price = event.price_from ? `od ${zl(event.price_from)}. ` : "";
    lines.push(line(event.title_pl, url(`/imprezy/${event.slug}`), `${price}${firstSentence(event.excerpt_pl)}`.trim()));
  }
  lines.push(
    line("Wynajem busa z kierowcą, przewóz pracowników, długie trasy", url("/wynajem-busa-z-kierowca")),
    line("Flota i zdjęcia", url("/flota")),
    "",
  );

  lines.push(
    "## Jak to działa",
    "",
    "- Kurs lokalny zamawiasz online i płacisz zaliczkę BLIK-iem. Imprezy i dłuższe trasy ustalasz telefonicznie lub na WhatsApp.",
    "- Po rezerwacji widzisz pozycję kierowcy na mapie i czas dojazdu na żywo.",
    "- W aucie terminal: karta, BLIK, zbliżeniowo, gotówka. Faktura na życzenie.",
    "",
  );

  if (posts.length > 0) {
    lines.push("## Poradniki", "", ...posts.map((post) => line(post.title_pl, url(`/blog/${post.slug}`))), "");
  }

  lines.push(
    "## Dla turystów",
    "",
    "- Transfery z lotnisk Kraków-Balice i Katowice-Pyrzowice oraz wycieczki (Auschwitz, Wieliczka) po angielsku: https://transfer247.pl/en",
    `- English version of this site: ${SITE_URL}/en`,
  );

  return new Response(`${lines.join("\n")}\n`, {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
}
