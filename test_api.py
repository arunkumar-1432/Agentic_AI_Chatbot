from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config.settings import (
    API_KEY_CONFIGURED,
    GOOGLE_API_KEY,
    GOOGLE_MODEL
)


def main():
    if not API_KEY_CONFIGURED:
        raise SystemExit(
            "Gemini API key missing or placeholder. "
            "Add GOOGLE_API_KEY to the project-root .env file."
        )

    from google import genai
    from google.genai import types

    print("Checking Gemini API connection (key is not displayed)...")

    try:
        retry_options = types.HttpRetryOptions(
            attempts=5,
            initial_delay=1.0,
            max_delay=16.0,
            exp_base=2.0,
            jitter=1.0,
        )

        http_options = types.HttpOptions(
            retry_options=retry_options
        )

        client = genai.Client(
            api_key=GOOGLE_API_KEY,
            http_options=http_options
        )

        result = client.models.generate_content(
            model=GOOGLE_MODEL,
            contents="Reply with exactly: Gemini API connection successful.",
            config=types.GenerateContentConfig(max_output_tokens=30),
        )

        print("[OK] Gemini authentication and model request succeeded.")
        print("Model response:", (result.text or "").strip())

    except Exception as exc:
        msg = str(exc).lower()

        if "401" in msg or "api key" in msg or "unauthorized" in msg:
            raise SystemExit(
                "[FAIL] Gemini authentication failed. "
                "Check that the key is active and belongs to "
                "the intended Google AI Studio project."
            )

        if "429" in msg or "quota" in msg or "resource_exhausted" in msg:
            raise SystemExit(
                "[FAIL] Gemini quota/rate limit reached. "
                "Check free-tier eligibility and usage limits "
                "in Google AI Studio. " + str(exc)
            )

        raise SystemExit(f"[FAIL] {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
