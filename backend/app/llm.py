"""Thin wrapper around the Groq chat API."""
from groq import Groq, GroqError

from app.config import GROQ_API_KEY, GROQ_MODEL


class LLMError(Exception):
    """Raised when the LLM cannot be reached or answers with an error."""


def ask_llm(system_prompt: str, user_prompt: str) -> str:
    """Send one system + user message to Groq and return the answer text."""
    if not GROQ_API_KEY:
        raise LLMError("GROQ_API_KEY is missing. Add it to backend/.env")
    try:
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,  # low = stick to the facts we give it
        )
        return response.choices[0].message.content.strip()
    except GroqError as exc:
        # str(exc) never contains the key; keep the message short for the app
        raise LLMError(f"LLM request failed: {exc}") from exc
