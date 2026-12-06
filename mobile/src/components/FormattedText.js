// The LLM answers in light Markdown (**bold**, "- " bullets). React Native's Text does not
// understand Markdown, so this tiny renderer handles just those two things.
import { StyleSheet, Text, View } from "react-native";
import { colors } from "../theme";

const BULLET = /^\s*[-*•]\s+/;

function Inline({ text }) {
  // Split on **bold** parts; strip leftover *italic* and ### heading marks.
  const parts = text.replace(/^#+\s*/, "").split(/(\*\*.+?\*\*)/g);
  return parts.map((part, i) =>
    part.startsWith("**") && part.endsWith("**") && part.length > 4 ? (
      <Text key={i} style={styles.bold}>{part.slice(2, -2)}</Text>
    ) : (
      <Text key={i}>{part.replace(/\*([^*]+)\*/g, "$1")}</Text>
    )
  );
}

export default function FormattedText({ text }) {
  const lines = text.split("\n").filter((line) => line.trim() !== "");
  return (
    <View style={styles.wrap}>
      {lines.map((line, i) =>
        BULLET.test(line) ? (
          <View key={i} style={styles.row}>
            <Text style={styles.dot}>•</Text>
            <Text style={[styles.text, styles.flex]}><Inline text={line.replace(BULLET, "")} /></Text>
          </View>
        ) : (
          <Text key={i} style={styles.text}><Inline text={line} /></Text>
        )
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { gap: 6 },
  flex: { flex: 1 },
  row: { flexDirection: "row", gap: 8 },
  dot: { color: colors.accent2, fontSize: 16, lineHeight: 22 },
  text: { color: colors.text, fontSize: 16, lineHeight: 22 },
  bold: { fontWeight: "700" },
});
