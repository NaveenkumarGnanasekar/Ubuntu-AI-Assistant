import json
import os
import urllib.error
import urllib.request

PROVIDER = os.environ.get("LLM_PROVIDER", "ollama")

DEFAULT_MODELS = {
    "groq": "openai/gpt-oss-20b",
    "ollama": "qwen2.5:1.5b",
    "anthropic": "claude-sonnet-5-5",
}

if PROVIDER not in DEFAULT_MODELS:
    raise SystemExit(f"LLM_PROVIDER must be one of: {', '.join(DEFAULT_MODELS)}")

MODEL = os.environ.get("LLM_MODEL", DEFAULT_MODELS[PROVIDER])

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
NUM_CTX = int(os.environ.get("LLM_NUM_CTX", "8192"))
MAX_TOKENS = int(os.environ.get("LLM_MAX_TOKENS", "1024"))

REMINDER = "[No API key set. Ask your lab instructor to configure llm.py.]"


def _stream_ollama(messages):
    body = {
        "model": MODEL,
        "messages": messages,
        "stream": True,
        # Keep the model loaded so the next question does not reload it
        "keep_alive": "30m",
        "options": {
            "num_ctx": NUM_CTX,
            "num_predict": MAX_TOKENS,
            # Low temperature: fewer invented details
            "temperature": 0.2,
        },
    }
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            for line in response:
                chunk = json.loads(line)
                if "error" in chunk:
                    raise RuntimeError(chunk["error"])
                yield chunk.get("message", {}).get("content", "")
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")
        if error.code == 404:
            detail += f"\nTry: ollama pull {MODEL}"
        raise RuntimeError(f"Ollama error {error.code}: {detail}") from error
    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Cannot reach Ollama at {OLLAMA_URL}. Is it running? "
            "Try: ollama serve"
        ) from error


def stream_llm(messages, system=None):
    """Yield the reply in pieces. messages is a list of role/content dicts."""

    if PROVIDER == "anthropic":
        if not os.environ.get("ANTHROPIC_API_KEY"):
            yield REMINDER
            return

        import anthropic

        request = {"model": MODEL, "max_tokens": MAX_TOKENS, "messages": messages}
        if system:
            request["system"] = system

        with anthropic.Anthropic().messages.stream(**request) as stream:
            yield from stream.text_stream
        return

    if system:
        messages = [{"role": "system", "content": system}] + messages

    if PROVIDER == "ollama":
        yield from _stream_ollama(messages)
        return

    if not os.environ.get("GROQ_API_KEY"):
        yield REMINDER
        return

    from openai import OpenAI

    client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=os.environ["GROQ_API_KEY"],
    )
    for chunk in client.chat.completions.create(
        model=MODEL, messages=messages, max_tokens=5000, stream=True
    ):
        if chunk.choices:
            yield chunk.choices[0].delta.content or ""


def ask_llm(prompt, system=None):
    return "".join(stream_llm([{"role": "user", "content": prompt}], system))
