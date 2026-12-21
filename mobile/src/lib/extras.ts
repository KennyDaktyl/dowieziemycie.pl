import type { DriverBooking } from "./types";

/** "1 (4 l.)" / "2 (4, 7 l.)" — child seats the customer asked for, or null. */
export function childSeatsLabel(booking: Pick<DriverBooking, "child_seat_ages">): string | null {
  const ages = booking.child_seat_ages ?? [];
  if (ages.length === 0) return null;
  return `${ages.length} (wiek: ${ages.join(", ")} l.)`;
}

/** One line for list cards: "Fotelik: 1 (wiek: 4 l.) · Rowery: 2", or null. */
export function extrasSummary(booking: Pick<DriverBooking, "child_seat_ages" | "bike_count">): string | null {
  const parts: string[] = [];
  const seats = childSeatsLabel(booking);
  if (seats) parts.push(`Fotelik: ${seats}`);
  if (booking.bike_count) parts.push(`Rowery: ${booking.bike_count}`);
  return parts.length ? parts.join(" · ") : null;
}
