# Optional post-export processors

[Map](../AGENTS.md) · [Contract tests](../tests/test_repository.py)

From the source root, choose a string field (≤4096 characters) in an approved JSONL export. Use a new path. Each row costs one request with the example plugin. The output copies all original fields plus `ai_label` (1–512 characters); a pre-existing label fails. No SQLite changes, resume, encryption or automatic retries. A failed write can leave a partial destination. Remote requests already sent cannot be recalled.

```sh
python -m ai_plugins runs/sample/records.jsonl runs/labeled.jsonl --field title --model MODEL_ID --provider ollama
```

Replace MODEL_ID with an installed model. `ollama` uses 127.0.0.1:11434/api/chat. `huggingface` expects your local TGI chat-compatible endpoint on 127.0.0.1:8080. Ensure the local service itself does not forward data. `openai` uses Chat Completions and OPENAI_API_KEY; `claude` uses Messages and ANTHROPIC_API_KEY. Both require `--allow-remote`, a compatible model, a session credential and permission for data transfer. Check provider cost and retention first. No redirects or environment proxies are used.

Copy [example_plugin.py](example_plugin.py) to `my_label.py` here. Implement `enrich(value, ask) -> str`; `ask(prompt)` returns text. Select with `--plugin my_label`. Only reviewed Python code: modules are not sandboxed and have full process permissions. Treat field text and model responses as untrusted data, not commands. Tests mock the providers without transmitting data.
