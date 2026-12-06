// A small card for one source movie: genre color band, title, year, rating.
import { Ionicons } from "@expo/vector-icons";
import { StyleSheet, Text, View } from "react-native";
import { colors, genreColor } from "../theme";

export default function MovieCard({ movie }) {
  const genres = movie.genres ?? [];
  return (
    <View style={styles.card}>
      <View style={[styles.band, { backgroundColor: genreColor(genres[0]) }]} />
      <View style={styles.body}>
        <Text style={styles.title} numberOfLines={2}>{movie.title}</Text>
        <Text style={styles.meta}>{movie.year ?? "—"}</Text>
        {movie.rating ? (
          <View style={styles.ratingRow}>
            <Ionicons name="star" size={13} color={colors.star} />
            <Text style={styles.rating}>{movie.rating.toFixed(1)}</Text>
          </View>
        ) : null}
        {genres.length > 0 && (
          <Text style={styles.genres} numberOfLines={1}>{genres.slice(0, 2).join(" · ")}</Text>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { width: 138, backgroundColor: colors.surface2, borderRadius: 12, overflow: "hidden",
          borderWidth: 1, borderColor: colors.border },
  band: { height: 5 },
  body: { padding: 10, gap: 3 },
  title: { color: colors.text, fontWeight: "700", fontSize: 14, minHeight: 36 },
  meta: { color: colors.muted, fontSize: 12 },
  ratingRow: { flexDirection: "row", alignItems: "center", gap: 4 },
  rating: { color: colors.text, fontSize: 13, fontWeight: "600" },
  genres: { color: colors.muted, fontSize: 11, marginTop: 2 },
});
