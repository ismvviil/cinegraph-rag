// Talks to the backend. Throws an Error with a message the user can read.
import { API_URL } from "./config";

const TIMEOUT_MS = 60000; // the LLM can take a few seconds

export async function askQuestion(question) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetch(`${API_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
      signal: controller.signal,
    });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(
        typeof body.detail === "string" ? body.detail : `Server error (${response.status})`
      );
    }
    return await response.json(); // { answer, sources: [{ movie_id, title, year }] }
  } catch (error) {
    if (error.name === "AbortError") throw new Error("The server took too long to answer.");
    if (error instanceof TypeError) {
      // fetch throws a TypeError when the network or the server is unreachable
      throw new Error(`Cannot reach the server at ${API_URL}. Is the backend running?`);
    }
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

// Quick check used by the header to show whether the backend is online.
export async function checkHealth() {
  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 4000);
    const response = await fetch(`${API_URL}/health`, { signal: controller.signal });
    clearTimeout(timer);
    return response.ok;
  } catch {
    return false;
  }
}
