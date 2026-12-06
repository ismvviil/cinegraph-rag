// Welcome screen with tappable example questions. The tag shows which part of
// Graph RAG answers each question (handy for explaining the project).
import { Ionicons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { colors } from "../theme";

const EXAMPLES = [
  { tag: "Graph", icon: "git-network-outline", text: "Which movies did Christopher Nolan direct?" },
  { tag: "Multi-hop", icon: "git-compare-outline", text: "Which actors played in both a Nolan and a Tarantino movie?" },
  { tag: "Vector", icon: "sparkles-outline", text: "Recommend a movie about dreams and memory." },
  { tag: "Hybrid", icon: "layers-outline", text: "Sci-fi movies similar to Interstellar with the same actor?" },
];

export default function EmptyState({ onPick }) {
  return (
    <ScrollView contentContainerStyle={styles.wrap} keyboardShouldPersistTaps="handled">
      <LinearGradient colors={[colors.accent, colors.accent2]} style={styles.logo}>
        <Ionicons name="film" size={34} color="#fff" />
      </LinearGradient>
      <Text style={styles.title}>Ask anything about movies</Text>
      <Text style={styles.subtitle}>
        I combine a knowledge graph with semantic search, and I only answer from my data.
      </Text>
      {EXAMPLES.map((example) => (
        <Pressable key={example.text} style={({ pressed }) => [styles.card, pressed && styles.pressed]}
                   onPress={() => onPick(example.text)}>
          <Ionicons name={example.icon} size={22} color={colors.accent2} />
          <View style={styles.cardText}>
            <Text style={styles.tag}>{example.tag}</Text>
            <Text style={styles.question}>{example.text}</Text>
          </View>
          <Ionicons name="chevron-forward" size={18} color={colors.muted} />
        </Pressable>
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  wrap: { padding: 20, gap: 12, alignItems: "stretch" },
  logo: { width: 68, height: 68, borderRadius: 20, alignItems: "center", justifyContent: "center",
          alignSelf: "center", marginTop: 8 },
  title: { color: colors.text, fontSize: 22, fontWeight: "700", textAlign: "center", marginTop: 6 },
  subtitle: { color: colors.muted, textAlign: "center", lineHeight: 20, marginBottom: 8 },
  card: { flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: colors.surface,
          borderRadius: 14, padding: 14, borderWidth: 1, borderColor: colors.border },
  pressed: { backgroundColor: colors.surface2 },
  cardText: { flex: 1, gap: 2 },
  tag: { color: colors.accent2, fontSize: 11, fontWeight: "700", textTransform: "uppercase", letterSpacing: 0.8 },
  question: { color: colors.text, fontSize: 15, lineHeight: 20 },
});
