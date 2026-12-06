// One chat message: user bubble, bot bubble (+ movie cards), or error bubble (+ retry).
import { Ionicons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { ScrollView, StyleSheet, Text, Pressable, View } from "react-native";
import { colors } from "../theme";
import FormattedText from "./FormattedText";
import MovieCard from "./MovieCard";

export default function Bubble({ message, onRetry }) {
  if (message.role === "user") {
    return (
      <LinearGradient colors={[colors.accent, colors.accent2]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }}
                      style={[styles.bubble, styles.user]}>
        <Text style={styles.userText}>{message.text}</Text>
      </LinearGradient>
    );
  }

  if (message.role === "error") {
    return (
      <View style={[styles.bubble, styles.error]}>
        <View style={styles.errorHeader}>
          <Ionicons name="cloud-offline-outline" size={18} color={colors.danger} />
          <Text style={styles.errorTitle}>Something went wrong</Text>
        </View>
        <Text style={styles.errorText}>{message.text}</Text>
        {onRetry && (
          <Pressable style={styles.retry} onPress={onRetry}>
            <Ionicons name="refresh" size={16} color={colors.text} />
            <Text style={styles.retryText}>Try again</Text>
          </Pressable>
        )}
      </View>
    );
  }

  const sources = message.sources ?? [];
  return (
    <View style={styles.botRow}>
      <View style={styles.avatar}>
        <Ionicons name="film" size={16} color="#fff" />
      </View>
      <View style={styles.botColumn}>
        <View style={[styles.bubble, styles.bot]}>
          <FormattedText text={message.text} />
        </View>
        {sources.length > 0 && (
          <>
            <Text style={styles.sourcesLabel}>Movies used</Text>
            <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.cards}>
              {sources.map((movie) => <MovieCard key={movie.movie_id} movie={movie} />)}
            </ScrollView>
          </>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  bubble: { padding: 12, borderRadius: 18 },
  user: { alignSelf: "flex-end", maxWidth: "82%", borderBottomRightRadius: 4, marginRight: 12 },
  userText: { color: "#fff", fontSize: 16, lineHeight: 22 },
  botRow: { flexDirection: "row", gap: 8, paddingLeft: 12, alignItems: "flex-start" },
  avatar: { width: 28, height: 28, borderRadius: 14, backgroundColor: colors.accent,
            alignItems: "center", justifyContent: "center", marginTop: 2 },
  botColumn: { flex: 1 },
  bot: { alignSelf: "flex-start", maxWidth: "94%", backgroundColor: colors.surface, borderTopLeftRadius: 4,
         borderWidth: 1, borderColor: colors.border },
  sourcesLabel: { color: colors.muted, fontSize: 12, marginTop: 10, marginBottom: 6, marginLeft: 4,
                  textTransform: "uppercase", letterSpacing: 0.6 },
  cards: { gap: 10, paddingRight: 12 },
  error: { alignSelf: "flex-start", maxWidth: "88%", marginLeft: 12, backgroundColor: "#2a1519",
           borderWidth: 1, borderColor: "#5a2229", gap: 8 },
  errorHeader: { flexDirection: "row", alignItems: "center", gap: 6 },
  errorTitle: { color: colors.danger, fontWeight: "700" },
  errorText: { color: colors.text, fontSize: 14, lineHeight: 20 },
  retry: { flexDirection: "row", alignItems: "center", gap: 6, alignSelf: "flex-start",
           backgroundColor: colors.surface2, paddingVertical: 8, paddingHorizontal: 12, borderRadius: 999 },
  retryText: { color: colors.text, fontWeight: "600" },
});
