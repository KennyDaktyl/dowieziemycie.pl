export type Currency = "pln" | "eur";
export type PaymentState = "UNPAID" | "DEPOSIT_PAID" | "PAID_IN_FULL";
export type Language = "pl" | "en" | "de";
export type SiteCode = "transfer247" | "dowieziemycie";

export interface DriverBooking {
  id: number;
  site: string;
  customer_phone: string;
  customer_name: string;
  pickup_address: string;
  pickup_lat: string | null;
  pickup_lng: string | null;
  dropoff_address: string;
  dropoff_lat: string | null;
  dropoff_lng: string | null;
  flight_number: string;
  scheduled_at: string;
  passenger_count: number;
  /** Age of each child who needs a child seat / booster (empty = none). */
  child_seat_ages: number[];
  bike_count: number;
  status: string;
  /** How much is paid, independent of the ride's progress (the balance
   * often lands after the ride). Missing on an old server — fall back to
   * paid_at / remainder_paid_at. */
  payment_state?: PaymentState;
  distance_km: string | null;
  actual_distance_km: number | null;
  duration_minutes: number | null;
  price: string | null;
  price_eur: string | null;
  deposit_amount: string | null;
  /** EUR deposit — the one set on the booking or the default rule's value. */
  deposit_amount_eur: string | null;
  /** Amounts fixed by hand for the end of the ride (null = price − deposit). */
  remainder_amount: string | null;
  remainder_amount_eur: string | null;
  /** Still unpaid balance, in each currency (null = nothing owed / unknown). */
  remaining_amount: string | null;
  remaining_amount_eur: string | null;
  /** Language the customer booked in, and the currency they pay in. */
  language: "pl" | "en" | "de";
  payment_currency: Currency;
  payment_link_sent_at: string | null;
  confirmed_at: string | null;
  payment_deadline: string | null;
  paid_at: string | null;
  remainder_paid_at: string | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
  tracking_code: string;
  tracking_code_valid_from: string | null;
  tracking_code_expires_at: string | null;
  assigned_driver_id: number | null;
  assigned_driver_name: string | null;
}

export type ManualLinkStatus = "PENDING" | "PAID" | "EXPIRED" | "CANCELLED";

/** A payment link the dispatcher made by hand ("Płatności" tab). */
export interface ManualPaymentLink {
  id: number;
  reference: string;
  site: SiteCode;
  language: Language;
  currency: Currency;
  product_name: string;
  description: string;
  amount: string;
  customer_name: string;
  customer_email: string;
  customer_phone: string;
  note: string;
  booking: number | null;
  status: ManualLinkStatus;
  /** PENDING past expires_at already reads EXPIRED here. */
  effective_status: ManualLinkStatus;
  expires_at: string;
  paid_at: string | null;
  paid_amount: string | null;
  url: string;
  link_sent_email_at: string | null;
  link_sent_sms_at: string | null;
  confirmation_sent_at: string | null;
  created_by_name: string | null;
  created_at: string;
  updated_at: string;
}

/** What creating / resending reports about delivery. */
export interface LinkDelivery {
  email_sent: boolean;
  sms_sent: boolean;
  sms_error: string | null;
}
