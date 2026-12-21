import { useCallback, useRef, useState } from "react";
import { useFocusEffect, useRouter } from "expo-router";
import { ActivityIndicator, FlatList, Pressable, RefreshControl, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { StatusBadge } from "@/components/StatusBadge";
import { useAuth } from "@/lib/auth-context";
import { formatMoney } from "@/lib/payment";
import { listLinks, MANUAL_LINK_STATUS, shortWhen, siteShort, type LinkFilter } from "@/lib/payment-links";
import { colors } from "@/lib/theme";
import type { ManualPaymentLink } from "@/lib/types";

const FILTERS: { value: LinkFilter; label: string }[] = [
  { value: "ALL", label: "Wszystkie" },
  { value: "PENDING", label: "Oczekujące" },
  { value: "PAID", label: "Opłacone" },
];

// While a link waits for the customer, the list re-checks this often (only
// while the screen is open), so "Opłacone" shows up without pulling down.
const AUTO_REFRESH_MS = 15_000;

/** Dispatcher-only: payment links made by hand for customers who called
 * instead of booking on the site, with whether they have paid. */
export default function PaymentsScreen() {
  const { accessToken } = useAuth();
  const router = useRouter();
  const [filter, setFilter] = useState<LinkFilter>("ALL");
  const [links, setLinks] = useState<ManualPaymentLink[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  // Bumped per request, so a slow answer for the previous filter can't
  // overwrite the list for the one picked since.
  const requestRef = useRef(0);

  const load = useCallback(async () => {
    const request = ++requestRef.current;
    try {
      const data = await listLinks(accessToken, filter);
      if (request !== requestRef.current) return;
      setLinks(data);
      setError(null);
    } catch (err) {
      if (request === requestRef.current) setError(err instanceof Error ? err.message : "Nie udało się pobrać listy.");
    } finally {
      if (request === requestRef.current) setLoading(false);
    }
  }, [accessToken, filter]);

  const hasPending = links.some((link) => link.effective_status === "PENDING");
  // Runs on focus and again whenever the filter (so `load`) changes.
  useFocusEffect(
    useCallback(() => {
      load();
      if (!hasPending) return undefined;
      const timer = setInterval(load, AUTO_REFRESH_MS);
      return () => clearInterval(timer);
    }, [load, hasPending]),
  );

  function pickFilter(value: LinkFilter) {
    if (value === filter) return;
    setLoading(true);
    setFilter(value);
  }

  async function onRefresh() {
    setRefreshing(true);
    await load();
    setRefreshing(false);
  }

  return (
    <SafeAreaView style={styles.screen} edges={["bottom"]}>
      <View style={styles.toolbar}>
        <Pressable
          onPress={() => router.push("/payment-link/new")}
          style={({ pressed }) => [styles.newButton, pressed && styles.pressed]}
        >
          <Text style={styles.newButtonText}>+ Nowy link płatności</Text>
        </Pressable>
        <View style={styles.filters}>
          {FILTERS.map((f) => (
            <Pressable
              key={f.value}
              onPress={() => pickFilter(f.value)}
              style={[styles.filter, filter === f.value && styles.filterActive]}
            >
              <Text style={[styles.filterText, filter === f.value && styles.filterTextActive]}>{f.label}</Text>
            </Pressable>
          ))}
        </View>
      </View>
      {error && <Text style={styles.error}>{error}</Text>}
      {loading ? (
        <View style={styles.center}>
          <ActivityIndicator color={colors.amber} />
        </View>
      ) : (
        <FlatList
          data={links}
          keyExtractor={(item) => String(item.id)}
          contentContainerStyle={styles.list}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={colors.amber} />}
          ListEmptyComponent={
            <View style={styles.center}>
              <Text style={styles.emptyText}>Brak linków płatności.</Text>
            </View>
          }
          renderItem={({ item }) => (
            <LinkCard link={item} onPress={() => router.push({ pathname: "/payment-link/[id]", params: { id: String(item.id) } })} />
          )}
        />
      )}
    </SafeAreaView>
  );
}

function LinkCard({ link, onPress }: { link: ManualPaymentLink; onPress: () => void }) {
  const status = MANUAL_LINK_STATUS[link.effective_status];
  const label =
    link.effective_status === "PAID" && link.paid_at ? `${status.label} ${shortWhen(link.paid_at)}` : status.label;
  const validity =
    link.effective_status === "PENDING"
      ? `ważny do ${shortWhen(link.expires_at)}`
      : link.effective_status === "EXPIRED"
        ? "wygasł"
        : null;

  return (
    <Pressable onPress={onPress} style={({ pressed }) => [styles.card, pressed && styles.pressed]}>
      <View style={styles.cardHeader}>
        <Text style={styles.site}>
          {siteShort(link.site)} · {link.reference}
        </Text>
        <StatusBadge label={label} tone={status.tone} size="sm" />
      </View>
      <Text style={styles.customer}>{link.customer_name}</Text>
      <Text style={styles.product} numberOfLines={1}>
        {link.product_name}
        {validity ? ` · ${validity}` : ""}
      </Text>
      <Text style={styles.amount}>{formatMoney(link.amount, link.currency)}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.bg },
  center: { flex: 1, alignItems: "center", justifyContent: "center", paddingTop: 60 },
  emptyText: { color: colors.muted, fontSize: 14 },
  error: { color: colors.red, fontSize: 13, paddingHorizontal: 16, paddingTop: 8 },
  list: { padding: 16, gap: 12 },
  toolbar: {
    gap: 10,
    paddingHorizontal: 16,
    paddingTop: 12,
    paddingBottom: 12,
    borderBottomWidth: 1,
    borderBottomColor: colors.line,
  },
  newButton: { backgroundColor: colors.amber, borderRadius: 10, paddingVertical: 12, alignItems: "center" },
  newButtonText: { color: "#1a1206", fontSize: 15, fontWeight: "800" },
  pressed: { opacity: 0.85 },
  filters: { flexDirection: "row", gap: 8 },
  filter: {
    flex: 1,
    borderWidth: 1,
    borderColor: colors.line,
    borderRadius: 8,
    paddingVertical: 8,
    alignItems: "center",
  },
  filterActive: { borderColor: colors.amber, backgroundColor: colors.panel2 },
  filterText: { color: colors.muted, fontSize: 12, fontWeight: "600" },
  filterTextActive: { color: colors.amber },
  card: {
    backgroundColor: colors.panel,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colors.line,
    padding: 16,
    gap: 4,
  },
  cardHeader: { flexDirection: "row", justifyContent: "space-between", alignItems: "flex-start", gap: 8 },
  site: { color: colors.muted, fontSize: 11, fontWeight: "700", textTransform: "uppercase", letterSpacing: 0.5 },
  customer: { color: colors.text, fontSize: 15.5, fontWeight: "700", marginTop: 4 },
  product: { color: colors.muted, fontSize: 12.5 },
  amount: { color: colors.text, fontSize: 20, fontWeight: "800", marginTop: 6 },
});
