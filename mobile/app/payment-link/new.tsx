import { useState } from "react";
import { useRouter } from "expo-router";
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Switch,
  Text,
  TextInput,
  View,
  type KeyboardTypeOptions,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import {
  createLink,
  FALLBACK_PRESETS,
  FALLBACK_VALID_HOURS,
  SITE_OPTIONS,
  type NewLinkPayload,
} from "@/lib/payment-links";
import { colors } from "@/lib/theme";
import type { Currency, Language, SiteCode } from "@/lib/types";

const LANGUAGES: { value: Language; label: string }[] = [
  { value: "pl", label: "PL" },
  { value: "en", label: "EN" },
  { value: "de", label: "DE" },
];
const CURRENCIES: { value: Currency; label: string }[] = [
  { value: "pln", label: "PLN" },
  { value: "eur", label: "EUR" },
];
const MIN_AMOUNT: Record<Currency, number> = { pln: 2, eur: 0.5 };
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

type Errors = Partial<Record<keyof NewLinkPayload | "form", string>>;

/** Validation the server repeats — here only so the dispatcher sees the
 * problem without a round trip. */
function validate(form: NewLinkPayload): Errors {
  const errors: Errors = {};
  if (!form.product_name.trim()) errors.product_name = "Podaj nazwę produktu.";
  const amount = Number(form.amount.replace(",", "."));
  if (!form.amount.trim() || !Number.isFinite(amount)) errors.amount = "Podaj kwotę.";
  else if (amount < MIN_AMOUNT[form.currency])
    errors.amount = `Minimalna kwota to ${form.currency === "pln" ? "2 zł" : "0.50 EUR"}.`;
  if (!form.customer_name.trim()) errors.customer_name = "Podaj imię i nazwisko klienta.";
  if (!EMAIL_RE.test(form.customer_email.trim())) errors.customer_email = "Podaj poprawny adres e-mail.";
  if (form.send_sms && !form.customer_phone.trim()) errors.customer_phone = "Podaj telefon, żeby wysłać SMS.";
  return errors;
}

export default function NewPaymentLinkScreen() {
  const { accessToken, driver } = useAuth();
  const router = useRouter();
  const validHours = driver?.payment_link_valid_hours ?? FALLBACK_VALID_HOURS;
  const [form, setForm] = useState<NewLinkPayload>({
    site: "transfer247",
    language: "pl",
    currency: "pln",
    product_name: "",
    description: "",
    amount: "",
    customer_name: "",
    customer_email: "",
    customer_phone: "",
    valid_hours: driver?.payment_link_default_valid_hours ?? 12,
    note: "",
    send_email: true,
    send_sms: false,
  });
  const [errors, setErrors] = useState<Errors>({});
  const [saving, setSaving] = useState(false);

  const presets =
    driver?.payment_link_presets?.[form.language] ?? FALLBACK_PRESETS[form.language] ?? FALLBACK_PRESETS.pl;

  function set<K extends keyof NewLinkPayload>(key: K, value: NewLinkPayload[K]) {
    setForm((f) => ({ ...f, [key]: value }));
    setErrors((e) => ({ ...e, [key]: undefined, form: undefined }));
  }

  function pickLanguage(language: Language) {
    // A foreign customer usually pays in euro — suggested, still changeable.
    setForm((f) => ({ ...f, language, currency: language === "pl" ? "pln" : "eur" }));
  }

  async function submit() {
    const payload = {
      ...form,
      amount: form.amount.replace(",", ".").trim(),
      customer_email: form.customer_email.trim(),
      product_name: form.product_name.trim(),
    };
    const found = validate(payload);
    if (Object.keys(found).length) {
      setErrors(found);
      return;
    }
    setSaving(true);
    try {
      const created = await createLink(accessToken, payload);
      router.replace({
        pathname: "/payment-link/[id]",
        params: {
          id: String(created.id),
          created: "1",
          email_sent: created.email_sent ? "1" : "0",
          sms_sent: created.sms_sent ? "1" : "0",
          sms_error: created.sms_error ?? "",
          wanted_email: payload.send_email ? "1" : "0",
          wanted_sms: payload.send_sms ? "1" : "0",
        },
      });
    } catch (err) {
      if (err instanceof ApiError && Object.keys(err.fieldErrors).length) {
        setErrors({ ...err.fieldErrors, form: err.message } as Errors);
      } else {
        setErrors({ form: err instanceof Error ? err.message : "Nie udało się utworzyć linku." });
      }
    } finally {
      setSaving(false);
    }
  }

  return (
    <SafeAreaView style={styles.screen} edges={["bottom"]}>
      <KeyboardAvoidingView style={styles.screen} behavior={Platform.OS === "ios" ? "padding" : undefined}>
        <ScrollView contentContainerStyle={styles.content} keyboardShouldPersistTaps="handled">
          <Label>Marka</Label>
          <Chips
            options={SITE_OPTIONS.map((s) => ({ value: s.value, label: s.label }))}
            value={form.site}
            onChange={(v) => set("site", v as SiteCode)}
          />

          <Label>Język klienta (strona płatności i e-maile)</Label>
          <Chips options={LANGUAGES} value={form.language} onChange={(v) => pickLanguage(v as Language)} />

          <Label>Nazwa produktu</Label>
          <View style={styles.chipsWrap}>
            {presets.map((preset) => (
              <Pressable
                key={preset}
                onPress={() => set("product_name", preset)}
                style={[styles.chip, form.product_name === preset && styles.chipActive]}
              >
                <Text style={[styles.chipText, form.product_name === preset && styles.chipTextActive]}>{preset}</Text>
              </Pressable>
            ))}
          </View>
          <Field value={form.product_name} onChangeText={(v) => set("product_name", v)} placeholder="np. Zaliczka za transfer" error={errors.product_name} />

          <Label>Opis (opcjonalnie, widzi go klient)</Label>
          <Field
            value={form.description}
            onChangeText={(v) => set("description", v)}
            placeholder="np. Kraków → Balice, 24.12 10:00"
            multiline
            error={errors.description}
          />

          <Label>Kwota</Label>
          <View style={styles.row}>
            <View style={styles.flex}>
              <Field
                value={form.amount}
                onChangeText={(v) => set("amount", v)}
                placeholder="0"
                keyboardType="decimal-pad"
                error={errors.amount}
              />
            </View>
            <Chips options={CURRENCIES} value={form.currency} onChange={(v) => set("currency", v as Currency)} />
          </View>

          <Label>Imię i nazwisko klienta</Label>
          <Field value={form.customer_name} onChangeText={(v) => set("customer_name", v)} error={errors.customer_name} />

          <Label>E-mail klienta (dostanie potwierdzenie wpłaty)</Label>
          <Field
            value={form.customer_email}
            onChangeText={(v) => set("customer_email", v)}
            keyboardType="email-address"
            autoCapitalize="none"
            error={errors.customer_email}
          />

          <Label>Telefon klienta (opcjonalnie)</Label>
          <Field
            value={form.customer_phone}
            onChangeText={(v) => set("customer_phone", v)}
            keyboardType="phone-pad"
            placeholder="+48…"
            error={errors.customer_phone}
          />

          <Label>Ważność linku</Label>
          <Chips
            options={validHours.map((h) => ({ value: String(h), label: `${h} h` }))}
            value={String(form.valid_hours)}
            onChange={(v) => set("valid_hours", Number(v))}
          />

          <Label>Notatka (tylko dla Ciebie)</Label>
          <Field value={form.note} onChangeText={(v) => set("note", v)} placeholder="np. Pan Nowak, 24.12 rano lotnisko" />

          <Toggle label="Wyślij link e-mailem" value={form.send_email} onChange={(v) => set("send_email", v)} />
          <Toggle label="Wyślij link SMS-em" value={form.send_sms} onChange={(v) => set("send_sms", v)} />

          {errors.form && <Text style={styles.formError}>{errors.form}</Text>}

          <Pressable
            onPress={submit}
            disabled={saving}
            style={({ pressed }) => [styles.submit, (pressed || saving) && styles.pressed]}
          >
            {saving ? <ActivityIndicator color="#1a1206" /> : <Text style={styles.submitText}>Utwórz link</Text>}
          </Pressable>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

function Label({ children }: { children: string }) {
  return <Text style={styles.label}>{children}</Text>;
}

function Field({
  error,
  multiline,
  ...props
}: {
  value: string;
  onChangeText: (v: string) => void;
  placeholder?: string;
  keyboardType?: KeyboardTypeOptions;
  autoCapitalize?: "none" | "sentences";
  multiline?: boolean;
  error?: string;
}) {
  return (
    <View>
      <TextInput
        {...props}
        multiline={multiline}
        placeholderTextColor={colors.muted}
        style={[styles.input, multiline && styles.inputMultiline, error && styles.inputError]}
      />
      {error && <Text style={styles.fieldError}>{error}</Text>}
    </View>
  );
}

function Chips({
  options,
  value,
  onChange,
}: {
  options: { value: string; label: string }[];
  value: string;
  onChange: (value: string) => void;
}) {
  return (
    <View style={styles.chipsWrap}>
      {options.map((o) => (
        <Pressable key={o.value} onPress={() => onChange(o.value)} style={[styles.chip, value === o.value && styles.chipActive]}>
          <Text style={[styles.chipText, value === o.value && styles.chipTextActive]}>{o.label}</Text>
        </Pressable>
      ))}
    </View>
  );
}

function Toggle({ label, value, onChange }: { label: string; value: boolean; onChange: (v: boolean) => void }) {
  return (
    <View style={styles.toggle}>
      <Text style={styles.toggleText}>{label}</Text>
      <Switch value={value} onValueChange={onChange} trackColor={{ true: colors.amber }} thumbColor={colors.text} />
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.bg },
  content: { padding: 16, gap: 8, paddingBottom: 40 },
  flex: { flex: 1 },
  row: { flexDirection: "row", gap: 10, alignItems: "flex-start" },
  label: { color: colors.muted, fontSize: 12, fontWeight: "700", marginTop: 10 },
  input: {
    backgroundColor: colors.panel2,
    borderRadius: 9,
    borderWidth: 1,
    borderColor: colors.line,
    color: colors.text,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 15,
  },
  inputMultiline: { minHeight: 64, textAlignVertical: "top" },
  inputError: { borderColor: colors.red },
  fieldError: { color: colors.red, fontSize: 12, marginTop: 4 },
  formError: { color: colors.red, fontSize: 13, marginTop: 12 },
  chipsWrap: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  chip: {
    borderWidth: 1,
    borderColor: colors.line,
    borderRadius: 18,
    paddingHorizontal: 12,
    paddingVertical: 8,
    backgroundColor: colors.panel,
  },
  chipActive: { borderColor: colors.amber, backgroundColor: colors.amberSoft },
  chipText: { color: colors.muted, fontSize: 13, fontWeight: "600" },
  chipTextActive: { color: colors.amber },
  toggle: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginTop: 10,
    paddingVertical: 4,
  },
  toggleText: { color: colors.text, fontSize: 14.5 },
  submit: { backgroundColor: colors.amber, borderRadius: 10, paddingVertical: 14, alignItems: "center", marginTop: 18 },
  submitText: { color: "#1a1206", fontSize: 16, fontWeight: "800" },
  pressed: { opacity: 0.8 },
});
