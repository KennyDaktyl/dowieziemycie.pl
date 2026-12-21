import { useCallback, useState } from "react";
import * as Clipboard from "expo-clipboard";
import { useFocusEffect, useLocalSearchParams } from "expo-router";
import { ActivityIndicator, Alert, Pressable, ScrollView, Share, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { StatusBadge } from "@/components/StatusBadge";
import { useAuth } from "@/lib/auth-context";
import { formatDateTime, formatMoney } from "@/lib/payment";
import { cancelLink, getLink, MANUAL_LINK_STATUS, resendLink, SITE_OPTIONS } from "@/lib/payment-links";
import { colors } from "@/lib/theme";
import type { ManualPaymentLink } from "@/lib/types";

const LANGUAGE_LABEL: Record<string, string> = { pl: "polski", en: "angielski", de: "niemiecki" };
const POLL_MS = 15_000;

export default function PaymentLinkScreen() {
  const params = useLocalSearchParams<{
    id: string;
    created?: string;
    email_sent?: string;
    sms_sent?: string;
    sms_error?: string;
    wanted_email?: string;
    wanted_sms?: string;
  }>();
  const { accessToken } = useAuth();
  const [link, setLink] = useState<ManualPaymentLink | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(() => (params.created === "1" ? deliveryNotice(params) : null));

  const load = useCallback(async () => {
    try {
      setLink(await getLink(accessToken, params.id));
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Nie udało się pobrać linku.");
    }
  }, [accessToken, params.id]);

  // The detail call also asks Stripe whether it was paid — poll while pending.
  const pending = link?.effective_status === "PENDING";
  useFocusEffect(
    useCallback(() => {
      load();
      if (!pending) return undefined;
      const timer = setInterval(load, POLL_MS);
      return () => clearInterval(timer);
    }, [load, pending]),
  );

  async function run(key: string, action: () => Promise<string | null>) {
    setBusy(key);
    try {
      const message = await action();
      if (message) setNotice(message);
    } catch (err) {
      Alert.alert("Nie udało się", err instanceof Error ? err.message : "Spróbuj ponownie.");
    } finally {
      setBusy(null);
    }
  }

  if (!link) {
    return (
      <SafeAreaView style={[styles.screen, styles.center]} edges={["bottom"]}>
        {error ? <Text style={styles.error}>{error}</Text> : <ActivityIndicator color={colors.amber} />}
      </SafeAreaView>
    );
  }

  const status = MANUAL_LINK_STATUS[link.effective_status];
  const shareText = `${link.product_name}: ${formatMoney(link.amount, link.currency)}\n${link.url}`;

  function resend(channel: "email" | "sms" | "confirmation") {
    run(channel, async () => {
      const result = await resendLink(accessToken, link!.id, channel);
      setLink(result);
      if (channel === "sms") return result.sms_sent ? "SMS wysłany." : `SMS nie poszedł: ${result.sms_error ?? "błąd bramki"}. Udostępnij link ręcznie.`;
      return channel === "confirmation" ? "Potwierdzenie wysłane ponownie." : "E-mail z linkiem wysłany.";
    });
  }

  function confirmCancel() {
    Alert.alert("Anulować link?", "Klient nie będzie mógł już zapłacić tym linkiem.", [
      { text: "Nie", style: "cancel" },
      {
        text: "Anuluj link",
        style: "destructive",
        onPress: () =>
          run("cancel", async () => {
            setLink(await cancelLink(accessToken, link!.id));
            return "Link anulowany.";
          }),
      },
    ]);
  }

  const history: [string, string | null][] = [
    ["Utworzono", `${formatDateTime(link.created_at)}${link.created_by_name ? ` (${link.created_by_name})` : ""}`],
    ["Link wysłany e-mailem", link.link_sent_email_at && formatDateTime(link.link_sent_email_at)],
    ["Link wysłany SMS-em", link.link_sent_sms_at && formatDateTime(link.link_sent_sms_at)],
    ["Opłacono", link.paid_at && formatDateTime(link.paid_at)],
    ["Potwierdzenie wysłane", link.confirmation_sent_at && formatDateTime(link.confirmation_sent_at)],
  ];

  return (
    <SafeAreaView style={styles.screen} edges={["bottom"]}>
      <ScrollView contentContainerStyle={styles.content}>
        {notice && <Text style={styles.notice}>{notice}</Text>}

        <View style={styles.card}>
          <View style={styles.header}>
            <Text style={styles.muted}>
              {SITE_OPTIONS.find((s) => s.value === link.site)?.label ?? link.site} · {link.reference}
            </Text>
            <StatusBadge label={status.label} tone={status.tone} />
          </View>
          <Text style={styles.amount}>{formatMoney(link.amount, link.currency)}</Text>
          <Text style={styles.product}>{link.product_name}</Text>
          {!!link.description && <Text style={styles.muted}>{link.description}</Text>}
          {link.paid_amount != null && link.paid_amount !== link.amount && (
            <Text style={styles.muted}>Wpłacono: {formatMoney(link.paid_amount, link.currency)}</Text>
          )}
          <Text style={styles.muted}>
            {link.effective_status === "PENDING" ? "Ważny do " : "Ważność do "}
            {formatDateTime(link.expires_at)}
          </Text>
        </View>

        {link.effective_status === "PENDING" && (
          <View style={styles.card}>
            <Text style={styles.sectionTitle}>Link dla klienta</Text>
            <Text selectable style={styles.url}>
              {link.url}
            </Text>
            <View style={styles.row}>
              <Button label="Udostępnij" onPress={() => Share.share({ message: shareText })} primary />
              <Button
                label="Kopiuj"
                onPress={async () => {
                  await Clipboard.setStringAsync(link.url);
                  setNotice("Link skopiowany.");
                }}
              />
            </View>
          </View>
        )}

        <View style={styles.card}>
          <Text style={styles.sectionTitle}>Klient</Text>
          <Row label="Imię i nazwisko" value={link.customer_name} />
          <Row label="E-mail" value={link.customer_email} />
          {!!link.customer_phone && <Row label="Telefon" value={link.customer_phone} />}
          <Row label="Język" value={LANGUAGE_LABEL[link.language] ?? link.language} />
          {!!link.note && <Row label="Notatka" value={link.note} />}
          {link.booking != null && <Row label="Rezerwacja" value={`#${link.booking}`} />}
        </View>

        <View style={styles.card}>
          <Text style={styles.sectionTitle}>Historia</Text>
          {history
            .filter(([, value]) => value)
            .map(([label, value]) => (
              <Row key={label} label={label} value={value!} />
            ))}
        </View>

        <View style={styles.actions}>
          {link.effective_status === "PENDING" && (
            <>
              <Button label="Wyślij ponownie e-mailem" onPress={() => resend("email")} busy={busy === "email"} />
              {!!link.customer_phone && (
                <Button label="Wyślij ponownie SMS-em" onPress={() => resend("sms")} busy={busy === "sms"} />
              )}
              <Button label="Anuluj link" onPress={confirmCancel} busy={busy === "cancel"} danger />
            </>
          )}
          {link.effective_status === "PAID" && (
            <Button
              label="Wyślij ponownie potwierdzenie"
              onPress={() => resend("confirmation")}
              busy={busy === "confirmation"}
            />
          )}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

function deliveryNotice(params: Record<string, string | undefined>): string {
  const parts = ["Link utworzony."];
  if (params.wanted_email === "1") parts.push(params.email_sent === "1" ? "E-mail wysłany." : "E-mail NIE został wysłany.");
  if (params.wanted_sms === "1")
    parts.push(params.sms_sent === "1" ? "SMS wysłany." : `SMS nie poszedł (${params.sms_error || "błąd bramki"}) — udostępnij link ręcznie.`);
  return parts.join(" ");
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <View style={styles.infoRow}>
      <Text style={styles.infoLabel}>{label}</Text>
      <Text style={styles.infoValue}>{value}</Text>
    </View>
  );
}

function Button({
  label,
  onPress,
  busy,
  primary,
  danger,
}: {
  label: string;
  onPress: () => void;
  busy?: boolean;
  primary?: boolean;
  danger?: boolean;
}) {
  return (
    <Pressable
      onPress={onPress}
      disabled={busy}
      style={({ pressed }) => [
        styles.button,
        primary && styles.buttonPrimary,
        danger && styles.buttonDanger,
        (pressed || busy) && styles.pressed,
      ]}
    >
      {busy ? (
        <ActivityIndicator color={primary ? "#1a1206" : colors.text} />
      ) : (
        <Text style={[styles.buttonText, primary && styles.buttonTextPrimary, danger && styles.buttonTextDanger]}>
          {label}
        </Text>
      )}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.bg },
  center: { alignItems: "center", justifyContent: "center" },
  content: { padding: 16, gap: 12, paddingBottom: 40 },
  error: { color: colors.red, fontSize: 14, padding: 16 },
  notice: {
    color: colors.text,
    backgroundColor: colors.blueSoft,
    borderRadius: 10,
    padding: 12,
    fontSize: 13.5,
    overflow: "hidden",
  },
  card: { backgroundColor: colors.panel, borderRadius: 14, borderWidth: 1, borderColor: colors.line, padding: 16, gap: 6 },
  header: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 8 },
  muted: { color: colors.muted, fontSize: 12.5 },
  amount: { color: colors.text, fontSize: 26, fontWeight: "800", marginTop: 4 },
  product: { color: colors.text, fontSize: 15.5, fontWeight: "700" },
  sectionTitle: { color: colors.muted, fontSize: 11, fontWeight: "700", textTransform: "uppercase", letterSpacing: 0.5 },
  url: { color: colors.amber, fontSize: 15, fontWeight: "600", marginVertical: 4 },
  row: { flexDirection: "row", gap: 10 },
  infoRow: { flexDirection: "row", justifyContent: "space-between", gap: 12 },
  infoLabel: { color: colors.muted, fontSize: 13.5 },
  infoValue: { color: colors.text, fontSize: 13.5, flexShrink: 1, textAlign: "right" },
  actions: { gap: 10 },
  button: {
    flex: 1,
    borderWidth: 1,
    borderColor: colors.line,
    borderRadius: 10,
    paddingVertical: 12,
    alignItems: "center",
    backgroundColor: colors.panel,
  },
  buttonPrimary: { backgroundColor: colors.amber, borderColor: colors.amber },
  buttonDanger: { borderColor: colors.red },
  buttonText: { color: colors.text, fontSize: 14.5, fontWeight: "700" },
  buttonTextPrimary: { color: "#1a1206" },
  buttonTextDanger: { color: colors.red },
  pressed: { opacity: 0.8 },
});
