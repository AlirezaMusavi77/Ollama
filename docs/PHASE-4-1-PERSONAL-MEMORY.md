# Phase 4.1 — Personal memory in Open WebUI

> Historical 1.1.0 reference. Use [Phase 4.2](PHASE-4-2-SEMANTIC-MEMORY.md) for the current deployment and benchmark.

**Deployed 2026-12-20 with verification limits.** The existing `phase4_memory` Pipe is now version 1.1.0. Select **Local Memory** in each new conversation. Its store is independent of chat history and model weights. The two stock Qwen entries still have automatic built-in tools disabled and do not use this store.

## Use your memories

1. Sign in and select **Local Memory**. Use one explicit command per message. Never send credentials, private keys or other secrets.
2. Give each independent item a short, distinct label. The following examples are independent. The final column shows equivalent operations or additional sample facts.

| Purpose | English | Persian |
|---|---|---|
| Name | Remember that my name is Sam. | به خاطر بسپار که نام من سارا است. |
| Occupation | Remember that I am a full-stack developer. | یادت باشد من یک مهندس هستم. |
| Company | Remember that I work at ExampleCo. | به خاطر بسپار که من در شرکت آفتاب کار می‌کنم. |
| Skills | Remember that I use Laravel, Vue and Docker. | به خاطر بسپار من از لینوکس استفاده می‌کنم. |
| Personal information | Remember personal hometown is Shiraz. | به خاطر بسپار شهر من شیراز است. |
| Project | Remember project Maple-10 Laravel Vue. | به خاطر بسپار پروژه افرا از Laravel و Vue استفاده می‌کند. |
| Another project | Remember project Oak-2 Django React. | به خاطر بسپار پروژه بلوط از Django و React استفاده می‌کند. |
| Preference | Remember preference color is blue. | به خاطر بسپار ترجیح رنگ من آبی است. |
| Technical environment | Remember my operating system is Ubuntu. | به خاطر بسپار سیستم عامل من اوبونتو است. |
| Custom fact | Remember my favorite music is jazz. | به خاطر بسپار موسیقی محبوب من جاز است. |
| List | Show memories. | حافظه را نشان بده. |
| Read | Where do I work? | کجا کار می‌کنم؟ |
| Correct | Update my company to SampleWorks. | شرکت من را به سپهر تغییر بده. |
| Delete | Forget my name. | اسم من را فراموش کن. |

3. Start a new chat. Ask a direct question or try `Write a one-sentence professional bio for me.` Direct lookups return stored values. Writing requests use selected facts as model context. Check generated statements against `Show memories`.
4. Use the displayed category and label to address a specific record, for example `Show project Oak-2`, `Change project Oak-2 frontend to Vue`, `Update preference color to green` or `Forget project Oak-2`. A generic project deletion is refused if multiple projects exist. Deleting a record leaves previous messages and private backups intact.

## Storage and behavior

- The active SQLite file is `/app/backend/data/phase4-memory.sqlite3` on the external `open-webui-data` volume. Its host mode was 0600. It is plaintext and privileged administrators can access it. WebUI stores the Pipe source in `webui.db`.
- No schema migration was needed. The existing primary key is `(owner, kind)`. Canonical fields use stable keys, while categories use keys such as `project:oak-2` and `fact:favorite music`. Values remain JSON arrays. Legacy `project` is addressed by its stored project name while retaining the original physical key. The original `language` key still works.
- WebUI supplies the authenticated ID in `__user__`. Missing IDs fail closed. Every read and mutation uses that owner. Mutations use an immediate transaction, parameterized SQL and secure deletion. Repeating a normalized value does nothing. A new explicit save with the same key replaces its value. Update requires an existing key. A skills statement replaces the skills list. Use separate named entries for multiple preferences, skills or environments.
- English and Persian patterns handle explicit commands and common questions. Matching normalizes case, whitespace, Persian separators and Arabic letter variants. Custom labels retain their own language. Use the same label for later requests. Equivalent meanings under different labels can coexist. Built-in aliases such as occupation and job share a key.
- Other requests rank the user's facts by label and topic. Up to six are included as JSON data in a system message before the latest user message. A greeting alone gets no memory context. Generation uses loopback Ollama with `qwen2.5:3b`, context 4096, temperature zero and up to 900 generated tokens. Changing the generation model does not require rewriting the records. Model output never performs database operations.
- The Pipe is text-only. No automatic extraction, embedding service, external provider, new dependency, model installation or restart was involved. Rules limit commands to 400 characters, labels including category to 200, each value part to 300 and records to 200 per owner. Unsupported phrasing can fall through to chat or create a different custom key. Use the list to confirm changes.
- Sensitive keywords, several credential formats and suspicious instruction patterns are rejected on writes. Pattern matching can reject harmless input or miss disguised secrets. Treat model output as untrusted. Avoid using saved facts in chats intended for sharing.

## Live verification

The live store initially contained zero rows. Tests used the sole authenticated account, temporary values, independent session identifiers, one message per request and no saved chat IDs. Fresh SQLite connections checked the authenticated owner's rows. No second account or browser was used.

| Check | Observed result |
|---|---|
| Conversation 1 | Four supplied saves produced exactly four expected rows. Repeating all four produced no duplicates. |
| Conversation 2 | Four independent English questions returned the supplied name, employer, occupation and all three technologies. |
| Conversation 3 | Three Persian questions returned the correct name, employer and occupation. |
| Conversation 4 | The list contained all four values. |
| Conversation 5 | English and Persian employer changes and occupation deletion preserved every unrelated row. |
| Ordinary conversation | English bio included all four facts. Persian bio contained employer, occupation and technologies. Name inclusion was not confirmed in that generated answer. |
| Other categories | Two projects, color, hometown, operating system and music coexisted. Ambiguous project deletion left both intact. |
| Isolation | The deployed logic rejected missing identities in fixtures. A synthetic other owner could not read, update, delete or receive the first owner's facts as context. Two real authenticated accounts remain untested. |
| Safety and cleanup | Four dummy credential requests left the store unchanged. Individual deletes returned it to zero rows. A fresh name lookup omitted the test name. User, chat and message counts remained 1, 12 and 116. |
| Compatibility | Populated disposable Phase 4 project and language rows passed read and update checks. The live store was empty before testing. No restart or destructive recovery test was run. |
| JSON regression | Both base models answered the original greeting and Laravel prompts in prose with no structured calls. Local Memory answered Hi naturally. Health passed, anonymous account access returned 401 and both listeners stayed on loopback. |

## Performance

The same CPU benchmark used the general model with a two-token warmup and 96 generated tokens on the Laravel prompt. The numbers are single samples except for the listed medians. Host CPU excludes idle and I/O wait.

| Metric | Before | After |
|---|---:|---:|
| Available RAM | 11,934 MiB | 11,903 MiB |
| Swap used | 0 | 0 |
| Host CPU during generation | 50.2% | 50.3% |
| WebUI memory snapshot | 242.3 MiB | 244 MiB |
| WebUI CPU snapshot | 1.05% | 0.74% |
| WebUI volume allocation | 3,850,240 B | 3,973,120 B |
| Memory SQLite file | 12,288 B | 12,288 B |
| Warm first token | 64.1 ms | 64.4 ms |
| Generation rate | 16.35 tokens/s | 16.33 tokens/s |
| Empty list via authenticated HTTP, median of 15 | 11.06 ms | 11.79 ms |

With four records, median authenticated direct recall took 10.72 ms over 15 requests. Median internal lookup took 0.122 ms and bio context selection took 0.139 ms over 50 runs each. English and Persian bio completion took 2.01 and 3.42 seconds. Docker snapshots include unrelated activity and the post-test model switch. Volume allocation includes SQLite journals. These differences do not isolate the cost of the Pipe.

## Backup, recovery and repeatable checks

1. Before updating the function, SQLite online backups of both databases, the prior Pipe, Compose and environment files were saved under `/root/phase41-20261220-1508/` on the server. Both database checks returned `ok`. Configuration copies matched the live files. Keep the directory private. The deployment used the authenticated function update API. No network or authentication setting changed.
2. The deployed source and disposable test are under `/root/phase41-deployed-20261220/`. To rerun after reviewing both files, run on the server in Bash. The command combines the source and test in one interpreter using the existing container dependencies. It creates a temporary SQLite fixture.

```bash
set -o pipefail
d=/root/phase41-deployed-20261220
{ sudo -n cat "$d/phase4_memory.py"; echo; sudo -n tail -n +2 "$d/test_memory.py"; } | sudo -n docker exec -i open-webui-open-webui-1 python - | tail -1
```

3. For rollback, first back up current data and check for subsequent edits. Restore only the previous `phase4_memory.py` through the authenticated WebUI function editor or its version history. Retain the model capability overrides. Verify login, a greeting and the legacy list. The old Pipe will not display new dynamic keys. Preserve the current memory file for forward recovery.
4. Obtain downtime and data-loss approval before any full database restore. Follow the [Phase 4 recovery procedure](PHASE-4-PERSISTENT-MEMORY.md#backup-and-rollback) for the affected file with the Phase 4.1 backup set. The pre-update memory snapshot was empty. Restoring it would discard subsequent memories.

## Next checks

Verify two separately authenticated users and browser streaming, then evaluate additional Persian phrasing, credential detection and context selection on a larger set of disposable facts.

## Reproduce the 1.1.0 deployment

1. Use the Phase 4.1 Git revision for this historical procedure. Inspect `src/memory/phase4_memory.py` and run the fixture from the workstation. It uses a temporary database and the container's installed Python packages.

```bash
set -o pipefail
{ cat src/memory/phase4_memory.py; echo; tail -n +2 tests/memory/test_memory.py; } | ssh ollama 'sudo -n docker exec -i open-webui-open-webui-1 python -'
```

2. Back up both databases, the function and deployment configuration as above. In the authenticated WebUI admin Functions editor, update the existing `phase4_memory` Pipe with the reviewed source. Keep `DB` on the existing persistent volume and `MODEL` set to the general Qwen tag. This upgrade expects the Phase 4 `facts(owner,kind,value)` table with the composite primary key.
3. Keep the function active and retain the three model capability overrides detailed in the [Phase 4 guide](PHASE-4-PERSISTENT-MEMORY.md). Check a fresh greeting and a temporary save, recall and delete. Use the rollback steps above if verification fails.
