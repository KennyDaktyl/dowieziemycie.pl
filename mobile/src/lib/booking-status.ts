import type { StatusTone } from "./theme";
import type { DriverBooking, PaymentState } from "./types";

/** One place for what a Booking.status means visually — label + color tone
 * — reused by every card and the detail screen's badge, instead of each
 * screen keeping its own partial STATUS_LABELS map with inconsistent
 * coloring (the old all-bookings.tsx rendered every status in amber,
 * NOWA and ZAKONCZONA alike). */
export const BOOKING_STATUS: Record<string, { label: string; tone: StatusTone }> = {
  NOWA: { label: "Nowa", tone: "blue" },
  POTWIERDZONA: { label: "Potwierdzona", tone: "amber" },
  OPLACONA: { label: "Opłacona", tone: "amber" },
  KIEROWCA_W_DRODZE: { label: "W drodze do klienta", tone: "amber" },
  W_TRAKCIE: { label: "W trakcie kursu", tone: "amber" },
  ZAKONCZONA: { label: "Zakończona", tone: "green" },
  ANULOWANA: { label: "Anulowana", tone: "red" },
};

/** paid_at / remainder_paid_at read the same way as Booking.payment_state
 * on the server — for a server that doesn't send the field yet. */
export function paymentStateOf(booking: Pick<DriverBooking, "payment_state" | "paid_at" | "remainder_paid_at">): PaymentState {
  if (booking.payment_state) return booking.payment_state;
  if (booking.remainder_paid_at) return "PAID_IN_FULL";
  if (booking.paid_at) return "DEPOSIT_PAID";
  return "UNPAID";
}

export const PAYMENT_STATE: Record<PaymentState, { label: string; tone: StatusTone }> = {
  UNPAID: { label: "Nieopłacona", tone: "red" },
  DEPOSIT_PAID: { label: "Opłacono zaliczkę", tone: "amber" },
  PAID_IN_FULL: { label: "Opłacono całość", tone: "green" },
};

/** OPLACONA only says "paid enough to send a driver" — the label says which:
 * the deposit or everything. Pass the booking to get that. */
export function bookingStatusInfo(
  status: string,
  booking?: Pick<DriverBooking, "payment_state" | "paid_at" | "remainder_paid_at">,
): { label: string; tone: StatusTone } {
  if (status === "OPLACONA" && booking) {
    return paymentStateOf(booking) === "PAID_IN_FULL"
      ? { label: "Opłacono całość", tone: "green" }
      : { label: "Opłacono zaliczkę", tone: "amber" };
  }
  return BOOKING_STATUS[status] ?? { label: status, tone: "muted" };
}

/** A second, payment badge for rides already under way or done — whether
 * the balance is still to collect matters there too. Null where the status
 * badge already says it (OPLACONA) or nothing has been paid yet. */
export function paymentBadge(booking: DriverBooking): { label: string; tone: StatusTone } | null {
  if (!["KIEROWCA_W_DRODZE", "W_TRAKCIE", "ZAKONCZONA"].includes(booking.status)) return null;
  const state = paymentStateOf(booking);
  if (state === "PAID_IN_FULL") return { label: "Całość opłacona", tone: "green" };
  if (state === "DEPOSIT_PAID") return { label: "Zaliczka opłacona", tone: "amber" };
  return { label: "Nieopłacona", tone: "red" };
}
