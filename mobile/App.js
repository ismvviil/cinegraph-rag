import { useRef, useState } from "react";
import {
  ActivityIndicator,
  FlatList,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import { StatusBar } from "expo-status-bar";
import { askQuestion } from "./src/api";

const EXAMPLES = [
  "Which movies did Christopher Nolan direct?",
  "Which actors played in both a Nolan and a Tarantino movie?",
  "Recommend a movie about dreams and memory.",
  "Sci-fi movies similar to Interstellar with the same actor?",
];

// The LLM answers in Markdown (**bold**, "- " bullets); plain Text would show the symbols.
const cleanText = (text) =>
  text.replace(/\*\*(.+?)\*\*/g, "$1").replace(/^\s*[-*] /gm, "• ").replace(/\*(.+?)\*/g, "$1");

function Bubble({ message }) {
  const isUser = message.role === "user";
  return (
    <View style={[styles.bubble, isUser ? styles.userBubble : styles.botBubble,
                  message.role === "error" && styles.errorBubble]}>
      <Text style={isUser ? styles.userText : styles.botText}>{message.text}</Text>
      {message.sources?.length > 0 && (
        <Text style={styles.sources}>
          Sources: {message.sources.map((s) => (s.year ? `${s.title} (${s.year})` : s.title)).join(", ")}
        </Text>
      )}
    </View>
  );
}

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const listRef = useRef(null);

  async function send(text) {
    const question = text.trim();
    if (!question || loading) return;
    setInput("");
    setMessages((prev) => [...prev, { id: `u${Date.now()}`, role: "user", text: question }]);
    setLoading(true);
    try {
      const { answer, sources } = await askQuestion(question);
      setMessages((prev) => [...prev, { id: `b${Date.now()}`, role: "bot", text: cleanText(answer), sources }]);
    } catch (error) {
      setMessages((prev) => [...prev, { id: `e${Date.now()}`, role: "error", text: error.message }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <SafeAreaProvider>
      <SafeAreaView style={styles.screen}>
        <StatusBar style="light" />
        <View style={styles.header}>
          <Text style={styles.title}>🎬 CineGraph</Text>
          <Text style={styles.subtitle}>Ask me about movies</Text>
        </View>

        <KeyboardAvoidingView style={styles.flex} behavior={Platform.OS === "ios" ? "padding" : undefined}>
          {messages.length === 0 ? (
            <View style={styles.empty}>
              <Text style={styles.emptyTitle}>Try asking:</Text>
              {EXAMPLES.map((q) => (
                <Pressable key={q} style={styles.example} onPress={() => send(q)}>
                  <Text style={styles.exampleText}>{q}</Text>
                </Pressable>
              ))}
            </View>
          ) : (
            <FlatList
              ref={listRef}
              data={messages}
              keyExtractor={(m) => m.id}
              renderItem={({ item }) => <Bubble message={item} />}
              contentContainerStyle={styles.list}
              onContentSizeChange={() => listRef.current?.scrollToEnd({ animated: true })}
            />
          )}

          {loading && (
            <View style={styles.loading}>
              <ActivityIndicator color="#e50914" />
              <Text style={styles.loadingText}>Searching the movie graph…</Text>
            </View>
          )}

          <View style={styles.inputRow}>
            <TextInput
              style={styles.input}
              value={input}
              onChangeText={setInput}
              placeholder="Ask a movie question…"
              placeholderTextColor="#888"
              onSubmitEditing={() => send(input)}
              returnKeyType="send"
              editable={!loading}
            />
            <Pressable
              style={[styles.sendButton, (loading || !input.trim()) && styles.sendDisabled]}
              onPress={() => send(input)}
              disabled={loading || !input.trim()}
            >
              <Text style={styles.sendText}>Send</Text>
            </Pressable>
          </View>
        </KeyboardAvoidingView>
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  screen: { flex: 1, backgroundColor: "#14141a" },
  header: { padding: 16, borderBottomWidth: 1, borderBottomColor: "#26262e" },
  title: { color: "#fff", fontSize: 22, fontWeight: "700" },
  subtitle: { color: "#9a9aa5", marginTop: 2 },
  list: { padding: 12, gap: 10 },
  bubble: { maxWidth: "85%", padding: 12, borderRadius: 16 },
  userBubble: { alignSelf: "flex-end", backgroundColor: "#e50914", borderBottomRightRadius: 4 },
  botBubble: { alignSelf: "flex-start", backgroundColor: "#262630", borderBottomLeftRadius: 4 },
  errorBubble: { backgroundColor: "#5a1a1f" },
  userText: { color: "#fff", fontSize: 16 },
  botText: { color: "#f0f0f5", fontSize: 16, lineHeight: 22 },
  sources: { color: "#9a9aa5", fontSize: 12, marginTop: 8 },
  empty: { flex: 1, padding: 16, justifyContent: "center", gap: 10 },
  emptyTitle: { color: "#9a9aa5", fontSize: 16, marginBottom: 4 },
  example: { backgroundColor: "#1f1f28", borderRadius: 12, padding: 14, borderWidth: 1, borderColor: "#2e2e3a" },
  exampleText: { color: "#f0f0f5", fontSize: 15 },
  loading: { flexDirection: "row", alignItems: "center", gap: 8, paddingHorizontal: 16, paddingBottom: 8 },
  loadingText: { color: "#9a9aa5" },
  inputRow: { flexDirection: "row", padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: "#26262e" },
  input: { flex: 1, backgroundColor: "#262630", color: "#fff", borderRadius: 20, paddingHorizontal: 16, paddingVertical: 10, fontSize: 16 },
  sendButton: { backgroundColor: "#e50914", borderRadius: 20, paddingHorizontal: 18, justifyContent: "center" },
  sendDisabled: { opacity: 0.4 },
  sendText: { color: "#fff", fontWeight: "600" },
});
