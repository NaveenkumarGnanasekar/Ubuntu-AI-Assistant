# Ubuntu AI Assistant

    ollama pull qwen2.5:1.5b
    python3 main.py

Requires Python 3.10+. Tests: `python3 -m unittest test_routing`

| Variable | Default | Purpose |
|---|---|---|
| LLM_PROVIDER | ollama | ollama, groq or anthropic |
| LLM_MODEL | qwen2.5:1.5b (Ollama) | model name |
| LLM_NUM_CTX | 8192 | Ollama context size; lower it to save RAM |
| LLM_MAX_TOKENS | 1024 | longest reply (Ollama, Anthropic) |
| OLLAMA_URL | http://localhost:11434 | Ollama server |

Hidden files are never listed, searched or sent to the model.
