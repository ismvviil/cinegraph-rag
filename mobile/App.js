import { useCallback, useEffect, useRef, useState } from "react";
import { FlatList, KeyboardAvoidingView, Platform, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import { askQuestion, checkHealth } from "./src/api";
import Bubble from "./src/components/Bubble";
import EmptyState from "./src/components/EmptyState";
import TypingIndicator from "./src/components/TypingIndicator";
import { colors } from "./src/theme";

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [online, setOnline] = useState(null); // null = checking
  const listRef = useRef(null);

  // Show a green / red dot in the header: is the backend reachable?
  useEffect(() => {
    const refresh = () => checkHealth().then(setOnline);
    refresh();
    const timer = setInterval(refresh, 15000);
    return () => clearInterval(timer);
  }, []);

  const send = useCallback(async (text) => {
    const question = text.trim();
    if (!question || loading) return;
    setInput("");
    setMessages((prev) => [...prev, { id: `u${Date.now()}`, role: "user", text: question }]);
    setLoading(true);
    try {
      const { answer, sources } = await askQuestion(question);
      setMessages((prev) => [...prev, { id: `b${Date.now()}`, role: "bot", text: answer, sources }]);
      setOnline(true);
    } catch (error) {
      setMessages((prev) => [...prev, { id: `e${Date.now()}`, role: "error", text: error.message, question }]);
      checkHealth().then(setOnline);
    } finally {
      setLoading(false);
    }
  }, [loading]);

  // Retry = send the same question again (and remove the old error bubble).
  const retry = (message) => {
    setMessages((prev) => prev.filter((m) => m.id !== message.id));
    send(message.question);
  };

  const statusColor = online === null ? colors.muted : online ? "#34d399" : colors.danger;
  const statusText = online === null ? "Connecting…" : online ? "Online" : "Offline";
  const canSend = input.trim().length > 0 && !loading;

  return (
    <SafeAreaProvider>
      <SafeAreaView style={styles.screen} edges={["top", "bottom"]}>
        <StatusBar style="light" />

        <LinearGradient colors={["#2a0b10", colors.bg]} style={styles.header}>
          <LinearGradient colors={[colors.accent, colors.accent2]} style={styles.logo}>
            <Ionicons name="film" size={20} color="#fff" />
          </LinearGradient>
          <View style={styles.headerText}>
            <Text style={styles.title}>CineGraph</Text>
            <View style={styles.statusRow}>
              <View style={[styles.statusDot, { backgroundColor: statusColor }]} />
              <Text style={styles.status}>{statusText}</Text>
            </View>
          </View>
          {messages.length > 0 && (
            <Pressable onPress={() => setMessages([])} hitSlop={10} style={styles.clear}>
              <Ionicons name="trash-outline" size={20} color={colors.muted} />
            </Pressable>
          )}
        </LinearGradient>

        <KeyboardAvoidingView style={styles.flex} behavior={Platform.OS === "ios" ? "padding" : undefined}>
          {messages.length === 0 ? (
            <EmptyState onPick={send} />
          ) : (
            <FlatList
              ref={listRef}
              data={messages}
              keyExtractor={(m) => m.id}
              renderItem={({ item }) => (
                <Bubble message={item} onRetry={item.role === "error" && !loading ? () => retry(item) : undefined} />
              )}
              contentContainerStyle={styles.list}
              ListFooterComponent={loading ? <TypingIndicator /> : null}
              onContentSizeChange={() => listRef.current?.scrollToEnd({ animated: true })}
              keyboardShouldPersistTaps="handled"
            />
          )}

          <View style={styles.inputRow}>
            <TextInput
              style={styles.input}
              value={input}
              onChangeText={setInput}
              placeholder="Ask a movie question…"
              placeholderTextColor={colors.muted}
              onSubmitEditing={() => send(input)}
              returnKeyType="send"
              editable={!loading}
              maxLength={500}
            />
            <Pressable onPress={() => send(input)} disabled={!canSend} style={!canSend && styles.sendDisabled}>
              <LinearGradient colors={[colors.accent, colors.accent2]} style={styles.sendButton}>
                <Ionicons name="arrow-up" size={22} color="#fff" />
              </LinearGradient>
            </Pressable>
          </View>
        </KeyboardAvoidingView>
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  screen: { flex: 1, backgroundColor: colors.bg },
  header: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 16, paddingVertical: 12,
            borderBottomWidth: 1, borderBottomColor: colors.border },
  logo: { width: 38, height: 38, borderRadius: 12, alignItems: "center", justifyContent: "center" },
  headerText: { flex: 1 },
  title: { color: colors.text, fontSize: 20, fontWeight: "800", letterSpacing: 0.3 },
  statusRow: { flexDirection: "row", alignItems: "center", gap: 6, marginTop: 2 },
  statusDot: { width: 8, height: 8, borderRadius: 4 },
  status: { color: colors.muted, fontSize: 12 },
  clear: { padding: 6 },
  list: { paddingVertical: 14, gap: 12 },
  inputRow: { flexDirection: "row", alignItems: "center", gap: 10, padding: 10,
              borderTopWidth: 1, borderTopColor: colors.border, backgroundColor: colors.bg },
  input: { flex: 1, backgroundColor: colors.surface, color: colors.text, borderRadius: 22,
           paddingHorizontal: 16, paddingVertical: 11, fontSize: 16, borderWidth: 1, borderColor: colors.border },
  sendButton: { width: 44, height: 44, borderRadius: 22, alignItems: "center", justifyContent: "center" },
  sendDisabled: { opacity: 0.35 },
});
