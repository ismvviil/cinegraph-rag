// Three dots that pulse one after another while we wait for the answer.
import { useEffect, useRef } from "react";
import { Animated, Easing, StyleSheet, Text, View } from "react-native";
import { colors } from "../theme";

function Dot({ delay }) {
  const opacity = useRef(new Animated.Value(0.25)).current;
  useEffect(() => {
    const loop = Animated.loop(
      Animated.sequence([
        Animated.delay(delay),
        Animated.timing(opacity, { toValue: 1, duration: 350, easing: Easing.inOut(Easing.quad), useNativeDriver: true }),
        Animated.timing(opacity, { toValue: 0.25, duration: 350, easing: Easing.inOut(Easing.quad), useNativeDriver: true }),
      ])
    );
    loop.start();
    return () => loop.stop();
  }, [delay, opacity]);
  return <Animated.View style={[styles.dot, { opacity }]} />;
}

export default function TypingIndicator() {
  return (
    <View style={styles.bubble}>
      <Dot delay={0} /><Dot delay={150} /><Dot delay={300} />
      <Text style={styles.label}>Searching the movie graph…</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  bubble: { flexDirection: "row", alignItems: "center", gap: 6, alignSelf: "flex-start",
            backgroundColor: colors.surface, borderRadius: 16, paddingVertical: 12, paddingHorizontal: 14,
            marginLeft: 12, marginBottom: 8 },
  dot: { width: 8, height: 8, borderRadius: 4, backgroundColor: colors.accent2 },
  label: { color: colors.muted, marginLeft: 6, fontSize: 13 },
});
