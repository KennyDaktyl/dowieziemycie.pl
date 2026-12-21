import { apiFetch } from "./api";
import type { StatusTone } from "./theme";
import type { Currency, Language, LinkDelivery, ManualLinkStatus, ManualPaymentLink, SiteCode } from "./types";

const BASE = "/api/fleet/driver/payment-links/";

export const MANUAL_LINK_STATUS: Record<ManualLinkStatus, { label: string; tone: StatusTone }> = {
  PENDING: { label: "Oczekuje", tone: "amber" },
  PAID: { label: "Opłacone", tone: "green" },
  EXPIRED: { label: "Wygasł", tone: "muted" },
  CANCELLED: { label: "Anulowany", tone: "red" },
};

/** Used when /driver/me/ didn't send them (older server). */
export const FALLBACK_PRESETS: Record<Language, string[]> = {
  pl: ["Zaliczka za transfer", "Zaliczka za przejazd", "Opłata za przejazd", "Dopłata za przejazd"],
  en: ["Transfer deposit", "Ride deposit", "Ride payment", "Ride balance payment"],
  de: ["Anzahlung für den Transfer", "Anzahlung für die Fahrt", "Fahrpreis", "Restzahlung für die Fahrt"],
};
export const FALLBACK_VALID_HOURS = [1, 12, 24];

export const SITE_OPTIONS: { value: SiteCode; label: string; short: string }[] = [
  { value: "transfer247", label: "transfer247.pl", short: "T247" },
  { value: "dowieziemycie", label: "dowieziemycie.pl", short: "DC" },
];

export interface NewLinkPayload {
  site: SiteCode;
  language: Language;
  currency: Currency;
  product_name: string;
  description: string;
  amount: string;
  customer_name: string;
  customer_email: string;
  customer_phone: string;
  valid_hours: number;
  note: string;
  send_email: boolean;
  send_sms: boolean;
}

export type LinkFilter = "ALL" | "PENDING" | "PAID";

export function listLinks(token: string | null, filter: LinkFilter) {
  const query = filter === "ALL" ? "" : `?status=${filter}`;
  return apiFetch<ManualPaymentLink[]>(`${BASE}${query}`, token);
}

export function getLink(token: string | null, id: number | string) {
  return apiFetch<ManualPaymentLink>(`${BASE}${id}/`, token);
}

export function createLink(token: string | null, payload: NewLinkPayload) {
  return apiFetch<ManualPaymentLink & LinkDelivery>(BASE, token, { method: "POST", body: JSON.stringify(payload) });
}

export function cancelLink(token: string | null, id: number) {
  return apiFetch<ManualPaymentLink>(`${BASE}${id}/cancel/`, token, { method: "POST" });
}

export function resendLink(token: string | null, id: number, channel: "email" | "sms" | "confirmation") {
  return apiFetch<ManualPaymentLink & LinkDelivery>(`${BASE}${id}/resend/`, token, {
    method: "POST",
    body: JSON.stringify({ channel }),
  });
}

export function siteShort(site: string): string {
  return SITE_OPTIONS.find((s) => s.value === site)?.short ?? site;
}

/** "18:30" today, "24.12 18:30" otherwise — Polish time. */
export function shortWhen(value: string): string {
  const date = new Date(value);
  const opts = { timeZone: "Europe/Warsaw" } as const;
  const day = (d: Date) => d.toLocaleDateString("pl-PL", { ...opts, day: "2-digit", month: "2-digit" });
  const time = date.toLocaleTimeString("pl-PL", { ...opts, hour: "2-digit", minute: "2-digit" });
  return day(date) === day(new Date()) ? time : `${day(date)} ${time}`;
}
