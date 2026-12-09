import { apiFetch } from "@/lib/api";
import { extractFaqPairs, type FaqPair } from "@/lib/faq";
import { fillRateTokens, getGoodsPricing } from "@/lib/rates";
import type {
  BlogPost,
  ContactInfo,
  EventDriverPricing,
  EventOffer,
  EventOfferListItem,
  GoodsTransportPricing,
  LocalFarePolicy,
  LocalRoute,
  PricingTier,
  ServicePage,
  ServicePageListItem,
  Vehicle,
} from "@/lib/types";

/** Shared builder of /llms.txt (short index) and /llms-full.txt (every
 * route, event and service page with its full description and FAQ), per
 * llmstxt.org. Every price, route, event, service page, FAQ and guide comes
 * from the backend, so neither file goes stale: apiFetch tags its requests,
 * and a change in Django Admin expires them (POST /api/revalidate). Every
 * backend call has a fallback: an outage yields the fixed sections, never a
 * 500. Links use the same /pl URLs as sitemap.xml. Wording rule: this is
 * passenger transport, never described as "taksówka". */

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://dowieziemycie.pl";

/** How many FAQ entries the short /llms.txt carries; /llms-full.txt has
 * every FAQ inside each page's own section. */
const SHORT_FAQ_LIMIT = 10;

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
    .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
    .replace(/[*_#`[\]]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

/** CMS Markdown body made safe to embed in llms-full.txt: its headings sit
 * under the page's own "###", and site-relative links become absolute /pl
 * URLs (unprefixed ones would redirect). */
function embedBody(markdown: string): string {
  return markdown
    .replace(/\r\n?/g, "\n")
    .replace(/^(#{1,6})\s/gm, (_, hashes: string) => `${"#".repeat(Math.min(hashes.length + 2, 6))} `)
    .replace(/\]\(\/(?!pl\/|en\/)([^)]*)\)/g, (_, rest: string) => `](${SITE_URL}/pl${rest && !rest.startsWith("#") ? "/" : ""}${rest})`)
    .replace(/\]\(\/(pl|en)\/([^)]*)\)/g, `](${SITE_URL}/$1/$2)`)
    .replace(/\n{3,}/g, "\n\n")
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

/** A page with a description, for the full file. */
type Section = { title: string; href: string; facts?: string; body: string };

function section({ title, href, facts, body }: Section): string[] {
  return [`### ${oneLine(title)}`, "", `${facts ? `${facts}. ` : ""}Strona: ${href}`, "", embedBody(body), ""];
}

/** Polish FAQ for the short /llms.txt: page by page, routes first, so
 * every question keeps the context of the page it was written for;
 * duplicates dropped. */
function collectFaqs(bodies: string[], limit: number): FaqPair[] {
  const seen = new Set<string>();
  const out: FaqPair[] = [];
  for (const pair of bodies.flatMap((body) => extractFaqPairs(body))) {
    const key = pair.question.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
    if (seen.has(key)) continue;
    seen.add(key);
    out.push(pair);
    if (out.length >= limit) break;
  }
  return out;
}

function routeLabel(route: LocalRoute): string {
  const town = oneLine(route.destination_town);
  return town.startsWith("Lotnisko") ? town : `Kraków – ${town}`;
}

function routePrice(route: LocalRoute): string {
  return route.example_price ? `od ${zl(route.example_price)}` : "wycena indywidualna";
}

function pricingLines(
  localFare: LocalFarePolicy | null,
  tiers: PricingTier[],
  eventPricing: EventDriverPricing | null,
  weddingFrom: string | null,
  goodsPricing: GoodsTransportPricing | null,
): string[] {
  const lines: string[] = [];
  if (localFare) {
    lines.push(
      `- Kurs lokalny (odbiór do ${Number(localFare.proximity_threshold_km)} km od Rybnej, cała trasa do ${localFare.local_max_distance_km} km): ${zl(localFare.minimum_fare)} za pierwsze ${localFare.included_km} km, potem ${zl(localFare.price_per_km)}/km.`,
    );
  }
  const sortedTiers = [...tiers].sort((a, b) => a.max_distance_km - b.max_distance_km);
  for (const tier of sortedTiers) {
    lines.push(`- Do ${tier.max_distance_km} km: ${zl(tier.price_reserved)} z wyprzedzeniem, ${zl(tier.price_on_demand)} na już.`);
  }
  if (sortedTiers.length > 0) {
    lines.push(`- Powyżej ${sortedTiers[sortedTiers.length - 1].max_distance_km} km: wycena indywidualna.`);
  }
  if (eventPricing) {
    lines.push(
      `- Kierowca na wesele lub imprezę: ${zl(eventPricing.day_hourly_rate)}/godz. (od ${hour(eventPricing.day_starts_at)}), ${zl(eventPricing.night_hourly_rate)}/godz. (od ${hour(eventPricing.night_starts_at)}), dojazdy ${zl(eventPricing.price_per_100km)} za każde 100 km.${weddingFrom ? ` Wesela od ${zl(weddingFrom)}.` : ""}`,
    );
  }
  if (goodsPricing) {
    lines.push(
      `- Transport rzeczy: ${zl(goodsPricing.hourly_rate)}/godz. (od ${hour(goodsPricing.day_starts_at)}), ${zl(goodsPricing.night_hourly_rate)}/godz. (od ${hour(goodsPricing.night_starts_at)}), ${zl(goodsPricing.price_per_100km)} za każde 100 km, przyczepa ${zl(goodsPricing.trailer_price_per_day)}/doba, ${goodsPricing.loading_price_from ? `pomoc przy załadunku od ${zl(goodsPricing.loading_price_from)}` : "pomoc przy załadunku wyceniana indywidualnie"}.`,
    );
  }
  lines.push(`- Szczegóły: ${url("/cennik")}`);
  return lines;
}

export async function buildLlmsText(variant: "short" | "full"): Promise<string> {
  const full = variant === "full";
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

  // Service pages: parents first, each followed by its subpages.
  const indexable = servicePages.filter((page) => !page.noindex);
  const orderedPages = indexable
    .filter((page) => !page.parent_slug)
    .flatMap((parent) => [parent, ...indexable.filter((child) => child.parent_slug === parent.slug)]);
  const pagePath = (page: ServicePageListItem) =>
    page.parent_slug ? `/${page.parent_slug}/${page.slug}` : `/${page.slug}`;

  // Event and service page bodies are only in their detail endpoints;
  // the full file needs them, the short one only the event FAQ.
  const [eventDetails, pageDetails] = await Promise.all([
    Promise.all(events.map((event) => apiFetch<EventOffer>(`/api/events/${event.slug}/`).catch(() => null))),
    full
      ? Promise.all(orderedPages.map((page) => apiFetch<ServicePage>(`/api/service-pages/${page.slug}/`).catch(() => null)))
      : Promise.resolve([] as (ServicePage | null)[]),
  ]);

  const vehicle = vehicles[0];
  const vehicleText = vehicle ? `busem ${oneLine(`${vehicle.name} ${vehicle.model}`)} (${vehicle.seats} miejsc)` : "busem";
  const weddingFrom = events.find((event) => event.slug.includes("wesel") && event.price_from)?.price_from ?? null;

  const lines: string[] = [
    "# dowieziemycie.pl",
    "",
    `> Lokalny przewóz osób i rzeczy ${vehicleText} spod Krakowa: gminy Czernichów, Liszki i Alwernia (Rybna, Liszki, Kaszów, Czernichów, Sanka, Przeginia Narodowa, Alwernia) oraz kursy do i z Krakowa. 24/7, także w nocy i w niedziele. Jeden stały kierowca, stała cena znana przed kursem, podgląd pozycji auta na mapie na żywo.`,
    "",
    full
      ? `To pełna wersja: opisy wszystkich tras, imprez i usług z odpowiedziami na pytania. Skrócony spis: ${SITE_URL}/llms.txt`
      : `Pełne opisy tras, imprez i usług z odpowiedziami na pytania: ${SITE_URL}/llms-full.txt`,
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

  lines.push(
    "## Cennik (ceny brutto z VAT, bez dopłat nocnych i weekendowych)",
    "",
    ...pricingLines(localFare, tiers, eventPricing, weddingFrom, goodsPricing),
    "",
  );

  if (routes.length > 0) {
    lines.push("## Kierunki z Krakowa", "");
    for (const route of routes) {
      if (full) {
        lines.push(
          ...section({
            title: routeLabel(route),
            href: url(`/trasa/${route.slug}`),
            facts: `Cena: ${routePrice(route)}, przykładowo ${route.example_distance_km} km`,
            body: route.body_pl || route.lead_pl,
          }),
        );
      } else {
        lines.push(line(routeLabel(route), url(`/trasa/${route.slug}`), `${routePrice(route)}. ${firstSentence(route.lead_pl)}`.trim()));
      }
    }
    if (!full) lines.push("");
  }

  lines.push(
    "## Usługi",
    "",
    line("Lokalny przewóz osób", url("/lokalny-przewoz-osob"), "dojazdy do pracy, szkoły, lekarza, na dworzec."),
    line("Zamiast taxi: Czernichów, Rybna, Alwernia", url("/zamiast-taxi-czernichow"), "przewóz osób busem ze stałą ceną znaną przed kursem."),
    line("Nocny powrót z Krakowa", url("/nocny-transfer-krakow"), "gdy nie ma już komunikacji."),
    line("Wynajem busa z kierowcą, przewóz pracowników, długie trasy", url("/wynajem-busa-z-kierowca")),
  );
  if (full) {
    lines.push("");
    orderedPages.forEach((page, index) => {
      const detail = pageDetails[index];
      lines.push(
        ...section({
          title: page.title_pl,
          href: url(pagePath(page)),
          body: fillRateTokens(detail?.body_pl || page.lead_pl, goodsPricing, "pl"),
        }),
      );
    });
    events.forEach((event, index) => {
      lines.push(
        ...section({
          title: event.title_pl,
          href: url(`/imprezy/${event.slug}`),
          facts: event.price_from ? `Cena: od ${zl(event.price_from)}` : undefined,
          body: eventDetails[index]?.body_pl || event.excerpt_pl,
        }),
      );
    });
  } else {
    for (const page of orderedPages) {
      lines.push(line(page.title_pl, url(pagePath(page)), firstSentence(fillRateTokens(page.lead_pl, goodsPricing, "pl"))));
    }
    for (const event of events) {
      const price = event.price_from ? `od ${zl(event.price_from)}. ` : "";
      lines.push(line(event.title_pl, url(`/imprezy/${event.slug}`), `${price}${firstSentence(event.excerpt_pl)}`.trim()));
    }
    lines.push("");
  }

  lines.push("## Pojazd", "");
  for (const item of vehicles) {
    const description = oneLine(item.description_pl);
    lines.push(`- ${oneLine(`${item.name} ${item.model}`)}, ${item.seats} miejsc.${description ? ` ${description}` : ""}`);
  }
  lines.push(`- Zdjęcia: ${url("/flota")}`, "");

  lines.push(
    "## Jak to działa",
    "",
    "- Kurs lokalny zamawiasz online i płacisz zaliczkę BLIK-iem. Imprezy i dłuższe trasy ustalasz telefonicznie lub na WhatsApp.",
    "- Po rezerwacji widzisz pozycję kierowcy na mapie i czas dojazdu na żywo.",
    "- W aucie terminal: karta, BLIK, zbliżeniowo, gotówka. Faktura na życzenie.",
    "",
  );

  if (!full) {
    const faqs = collectFaqs(
      [...routes.map((route) => route.body_pl), ...eventDetails.map((detail) => detail?.body_pl ?? "")],
      SHORT_FAQ_LIMIT,
    );
    if (faqs.length > 0) {
      lines.push("## Najczęściej zadawane pytania", "");
      for (const faq of faqs) lines.push(`### ${faq.question}`, "", faq.answer, "");
    }
  }

  if (posts.length > 0) {
    lines.push("## Poradniki", "");
    for (const post of posts) {
      const excerpt = full ? firstSentence(post.excerpt_pl) : "";
      lines.push(line(post.title_pl, url(`/blog/${post.slug}`), excerpt || undefined));
    }
    lines.push("");
  }

  lines.push(
    "## Dla turystów",
    "",
    "- Transfery z lotnisk Kraków-Balice i Katowice-Pyrzowice oraz wycieczki (Auschwitz, Wieliczka) po angielsku: https://transfer247.pl/en",
    `- English version of this site: ${SITE_URL}/en`,
  );

  return `${lines.join("\n").replace(/\n{3,}/g, "\n\n").trim()}\n`;
}

export function llmsResponse(text: string): Response {
  return new Response(text, { headers: { "Content-Type": "text/plain; charset=utf-8" } });
}
