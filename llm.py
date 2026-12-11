import os

PROVIDER = os.environ.get("LLM_PROVIDER", "groq")

DEFAULT_MODELS = {
    "groq": "openai/gpt-oss-20b",
    "ollama": "qwen2.5:1.5b",
    "anthropic": "claude-sonnet-5-5",
}

MODEL = os.environ.get("LLM_MODEL", DEFAULT_MODELS[PROVIDER])

REMINDER = "[No API key set. Ask your lab instructor to configure llm.py.]"


def ask_llm(prompt, system=None):

    if PROVIDER == "anthropic":
        if not os.environ.get("ANTHROPIC_API_KEY"):
            return REMINDER

        import anthropic

        request = {
            "model": MODEL,
            "max_tokens": 500,
            "messages": [{"role": "user", "content": prompt}]
        }

        if system:
            request["system"] = system

        response = anthropic.Anthropic().messages.create(**request)
        return response.content[0].text

    from openai import OpenAI

    if PROVIDER == "ollama":
        client = OpenAI(
            base_url="http://localhost:11434/v1",
            api_key="ollama"
        )

    else:
        if not os.environ.get("GROQ_API_KEY"):
            return REMINDER

        client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=os.environ["GROQ_API_KEY"]
        )

    messages = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        max_tokens=5000
    )

    return response.choices[0].message.content
