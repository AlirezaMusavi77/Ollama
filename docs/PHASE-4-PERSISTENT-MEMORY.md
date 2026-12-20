# Phase 4 — Persistent memory and model behavior

> Historical deployment record. See [Phase 4.1 personal memory](PHASE-4-1-PERSONAL-MEMORY.md) for current commands, limits and backup paths.

## Live investigation on 2026-12-20

SSH confirmed Ubuntu 26.04.1 LTS, i5-11400, UHD 730, 15,240 MiB usable RAM (16 GB nominal), Docker 29.10.2, Compose 5.8.1, Ollama 0.40.23 and healthy Open WebUI v0.14.1-slim. Both Qwen 2.5 3B tags were present. Ollama reported 100% CPU with a 4,096-token context. Ports 11434 and 8080 remained on loopback. The server-side deployment notes agreed with Docker inspection on the external volume.

### Why the JSON appeared

1. The two reported responses were stored in `chat_message` under `qwen2.5-coder:3b`. Decoding the database content yielded JSON text inside a normal message. Both prompts occurred as root messages. A further greeting also had a predecessor. Other general-model turns had distinct `function_call` and `function_call_output` entries. Those represent a different failure mode.
2. Both stock Modelfiles had the Qwen helpful-assistant system instruction. Their templates conditionally describe JSON inside XML tool tags when tools are supplied. Coder additionally demands no other text in a call. No custom model, function, filter or tool records existed. The user had no saved generation overrides, chat and global default parameters were empty and no forced response format was found. Historical HTTP bodies were unavailable. The sampled WebUI log contained 29 completion path matches, one warning and no ERROR or traceback matches.
3. In the installed backend, `utils/payload.py` defaults to native calling. In `utils/middleware.py` a session ID activates built-ins by default unless calling is legacy or the model disables them. `utils/tools.py` selects permitted tools. This explains why a plain API probe can miss the problem. Tool search was off. The historical strings do not establish that any such function ran.
4. Fresh requests used `hi` and `i want to know about laravel migration .` separately. Authenticated WebUI tests used `/api/chat/completions`, a test session ID without a saved chat, temperature zero and a 96-token cap. Coder produced raw `hello` and `list_automations` objects with no structured calls. Removing the session produced prose. Legacy mode produced a Laravel explanation. This isolates the automatic tool prompt as a trigger for Coder's invented calls. It does not establish a model-size cause. CLI and direct API samples used stock defaults.

## Memory decision

The [Open WebUI memory guide](https://docs.openwebui.com/features/chat-conversations/memory/) was checked against the installed 0.14.1 backend in `utils/memory.py`, `routers/memories.py`, `utils/tools.py` and `utils/middleware.py`.

- Native memories and system context were enabled with zero rows. The request must enable memory and the user needs permission. Background review can extract and revise facts with the chat model. It was disabled, with an interval of ten turns. Both user and context budgets were 2,000 characters.
- Native SQLite records carry user and optional folder IDs. Shared folder rules matter. User notes can be included directly. Context recall also uses path hints and vector search. Without built-ins the backend can append context to the last user message. Native mode can preload a hidden tool result. Retrieval therefore need not wait for the model to choose a tool.
- Manual add inserts a row before invoking the embedding function. The configured local MiniLM model had no discoverable cache, `sentence_transformers` was absent, and offline mode was enabled. No live native write was attempted because a failed embedding could leave a row. Native persistence is expected from the volume layout. Native restart behavior was not tested.
- Both models have tool-aware templates. Reliable native memory mutations were unproven and the session tests exposed tool failures. Background extraction could save unintended information. No global extraction, embedding download, cloud AI, package installation, service or GPU change was needed.

## Backup and rollback

1. The external volume `open-webui-data` maps `/var/lib/docker/volumes/open-webui-data/_data` to `/app/backend/data`. WebUI uses `webui.db` in WAL mode. Before configuration changes the SQLite online backup API captured a consistent database in `/root/phase4-20261220/` on the server. Integrity check returned `ok`. It contained one user, 10 chats, 80 messages and zero model overrides, functions and native memories. The root-only directory includes `.env`, `docker-compose.yml` and rollback notes. Keep it private. No model files or uploads were changed.
2. For routine rollback first check for later edits. Disable the Local Memory function under Admin Panel → Functions. Remove only the Phase 4 overrides or restore the prior default built-in capability on the two Qwen entries. Preserve the separate memory database. Removing a function does not erase its saved data.
3. For emergency recovery obtain downtime and data-loss approval. Stop only WebUI, preserve the current volume including WAL and SHM and the current configuration, then restore the verified snapshot with correct ownership and no stale sidecars. Restore configuration only if damaged. Restart the same image and verify health, loopback listeners, login, model visibility and chat counts. A full restore discards subsequent database writes. Never print the environment or bootstrap credentials.

## Deployed behavior and user guide

1. Select **Local Memory** in the WebUI model picker. Keep it selected in each new chat. This optional Pipe runs within the WebUI process using its existing Python runtime, SQLite and aiohttp. The function source lives in WebUI under `phase4_memory`. No new dependency was installed. Treat function edits as privileged code changes.
2. Send one command per message. A save replaces the corresponding slot. The table shows independent examples.

| Purpose | English | Persian |
|---|---|---|
| Save or replace project | Remember project Maple-10 Laravel Vue | به خاطر بسپار نام پروژه من افرا است و از Laravel و Vue استفاده می‌کند |
| Recall | What is my project? | اسم پروژه من چیست؟ |
| Change frontend | Change my project frontend to React | فرانت پروژه را به React تغییر بده |
| Save a language preference | Remember my preferred language is Persian | زبان مورد علاقه من را ذخیره کن فارسی |
| Inspect | Show memories | حافظه را نشان بده |
| Forget | Forget my project | پروژه من را فراموش کن |
| Forget preference | Forget my language | زبان را فراموش کن |

3. Confirm the reply and inspect the result in a fresh chat. Use `What is my preferred language?` for the language slot. The preference is recallable and does not enforce a generation language. Keep secrets out of all messages. Deleting a saved fact leaves earlier chats and backup copies intact.

### Scope and safeguards

- Admin API changes created three WebUI metadata entries with `meta.capabilities.builtin_tools=false` for `qwen2.5:3b`, `qwen2.5-coder:3b` and `phase4_memory`. The Pipe also sets `memory=false` to avoid mixing native context. No global calling override was applied. Explicitly selected tools and specialized note chats may still behave differently. The original Ollama tags, templates, Compose, authentication and network configuration were unchanged.
- The authenticated server-provided user ID and fact kind form the SQLite primary key in `facts`. Parameterized reads, upserts and deletes use the owner. A frontend change reads and replaces the project inside an immediate transaction. The file `/app/backend/data/phase4-memory.sqlite3` was restricted to mode `0600`. Verify permissions again after any file recreation. The local database is plaintext and accessible to host administrators.
- Matching commands and relevant direct questions use deterministic local responses. Other text goes to loopback `/api/chat` with the general Qwen model, temperature zero, context 4096 and a 900-token output cap. No automatic extraction, arbitrary free-text notes, semantic search or general personalization is provided. Tool calls are unnecessary. Background tasks return a generic title. The Pipe is text-only and does not implement WebUI tools.
- The project slot accepts a short single-word Latin or Persian label with an optional hyphen and up to five digits. Supported backends are Laravel, Django, FastAPI, Express, Rails, Spring and Flask. Frontends are Vue, React, Angular, Svelte, Nuxt and Next.js. Language choices are English and Persian. Unrecognized wording may fall through to ordinary inference. Credential keywords are rejected and fields are constrained. No detector can identify a secret deliberately disguised as a valid label. Never submit one.

## Verification

Both models returned prose for both original prompts via CLI, native chat and OpenAI-compatible chat. Neither HTTP API returned structured calls. The CLI exposes displayed text only. In WebUI the general model gave an empty greeting in one native session probe and prose for Laravel. Legacy and sessionless controls gave prose on the general model. After disabling built-ins both models answered both original prompts and `Hi` in prose without structured calls.

All live chat tests used normal authenticated HTTP requests with fresh single-message arrays. No saved chat ID or prior answers were sent. Browser interaction was not exercised. Tests used the existing administrator account. The original bootstrap login still worked. Schedule rotation and removal of the bootstrap file separately.

| Test | Result | Evidence |
|---|---|---|
| A | PASS | Natural greeting from both base entries and Local Memory, including streamed responses after restart |
| B | WARNING | The Pipe explained schema changes and produced a reversible users-table migration. Its PHP body passed workstation syntax checking. It described migrations imprecisely as SQL scripts and added incorrect positional rollback advice. No Laravel application or database migration was run. |
| C | PASS | The exact Cedar-4827 save and repeat produced one project row with Laravel and Vue |
| D | PASS | Independent English request returned the name and both technologies |
| E | PASS | Independent Persian request returned all three in Persian. Persian streaming also worked after the update. |
| F | PASS | One row contained React and no Vue. Both languages reflected the replacement. |
| G | PASS | After checking for idle inference and recent writes, only WebUI restarted. An idle proxy socket was present. Health, authentication, both listeners, the row and bilingual recall were verified afterward. |
| I | PARTIAL | Before forgetting, a synthetic second owner saw no project through the deployed lookup logic. Separate temporary-database tests also checked cross-owner deletion. Only one real account existed. Two-account HTTP isolation was not run. |
| H | PASS | Forget returned the store to zero rows. Fresh English, Persian and inspection requests found nothing. Dummy credential requests left zero rows. |

The deployed source matched the logic used for isolation testing. Temporary database tests also covered Persian save, change and forget and the language preference. The main database retained one user, 10 chats, 80 messages and zero native memories. Anonymous account access returned 401. Docker reported healthy. Backup integrity and byte equality of the Compose and environment copies were rechecked. No destructive restore was attempted.

## Resource comparison

The warm benchmark used native streaming with the general model, the Laravel acceptance prompt, a two-token warmup, temperature zero, 4,096 context and 96 generated tokens. Host busy time is the change in aggregate CPU counters excluding idle and I/O wait. Generation rate uses Ollama evaluation duration. These are single observations on either side of the deployment.

| Metric | Before | After |
|---|---:|---:|
| Available RAM | 11,761 MiB | 11,917 MiB |
| Swap used | 0 | 0 |
| Host CPU during generation | 50.20% | 50.18% |
| WebUI snapshot CPU | 1.04% | 0.74% |
| WebUI snapshot memory | 267.9 MiB | 230.6 MiB |
| WebUI volume allocated | 5,414,912 B | 1,368,064 B |
| New memory database | absent | 12,288 B |
| Warm time to first token | 64.0 ms | 64.3 ms |
| Generation | 16.36 tokens/s | 16.39 tokens/s |
| Local lookup median over 50 reads | unavailable | 0.178 ms |
| Authenticated recall median over 12 requests | unavailable | 24.68 ms |

The restart and SQLite WAL size affect the snapshots. No resource savings can be inferred. The Pipe source occupied 7,178 bytes before database overhead. Backup files totaled 1,303,658 bytes outside the volume. After restart, streamed `Hi` took 113.89 ms to first content through Local Memory and 79.32 ms on the warm general model. The Coder model switch took 1,843.68 ms. No matching pre-change WebUI streaming timing was collected.

## Next validation

1. Verify real browser chat, streaming, permissions and isolation with two authorized accounts before broader use. Keep registration closed.
2. Exercise restore on a disposable copy and arrange ongoing private backups of both databases.
3. Agree on additional bilingual memory categories and correction rules before broadening extraction. Recheck coding quality separately.
