# Phase 4.2 — Local multilingual semantic memory

**Deployed 2026-12-20 with verification limits.** The existing Local Memory Pipe is version 1.2.0. Git revision `dc7f5fe` preserves the previous implementation and instructions. Its source and original fixture matched the server recovery files by SHA-256. The live 1.1.0 source was identical to its recovery file and the fixture passed before deployment.

## Using Local Memory

1. Select **Local Memory** in each conversation. Send one explicit save per message. For example, use `Remember that my operating system is Ubuntu.` or `به خاطر بسپار که من روی توسعه فروشگاه اینترنتی کار می‌کنم.`
2. In a fresh chat ask `Which Linux distribution do I use?` or `What type of application am I developing?`. For Persian try `شغل من چیست؟` after saving an occupation. Stored values may retain their original language.
3. Inspect `Show memories` or `حافظه را نشان بده`. Correct a key with `Update my operating system to Fedora` and delete it with `Forget my operating system`. See the [bilingual command guide](PHASE-4-1-PERSONAL-MEMORY.md). A forgotten record may still appear in earlier messages and backups. Use a fresh conversation for verification.
4. Keep secrets out of chats. Automatic extraction remains off. Explicit commands, direct lookups and administration do not depend on generated tool calls. The two base Qwen entries bypass this memory store.

## Host and model decision

SSH confirmed Ubuntu 26.04.1 LTS, i5-11400 with AVX-512 VNNI, UHD 730, 15,240 MiB usable RAM, about 417 GiB free disk, Docker 29.10.2, Compose 5.8.1, healthy WebUI 0.14.1-slim and Ollama 0.40.23. Both Qwen 2.5 3B tags were present. Ollama used CPU with context 4096, one parallel request and one loaded model maximum. An Ollama embedding tag would compete with the generator for that slot. WebUI Python 3.12 already provided NumPy 2.4.6, packaging, protobuf and aiohttp. It lacked ONNX Runtime, tokenizers, Torch and sentence-transformers.

| Candidate | License and dimensions | Selected artifact size and compatibility |
|---|---|---|
| [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) | MIT, 384, Persian listed | [Publisher ONNX](https://huggingface.co/intfloat/multilingual-e5-small/tree/main/onnx) INT8 118.35 MB plus tokenizer 17.08 MB. Verified on this CPU. |
| [multilingual-e5-base](https://huggingface.co/intfloat/multilingual-e5-base) | MIT, 768, Persian listed | [Full weights](https://huggingface.co/intfloat/multilingual-e5-base/tree/main) 1.11 GB. Larger Python alternative. |
| [BGE-M3](https://huggingface.co/BAAI/bge-m3) | MIT, 1024, multilingual | [Ollama](https://ollama.com/library/bge-m3) 1.2 GB. Uses the single Ollama slot. |
| [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | Apache 2.0, up to 1024, multilingual | [Ollama](https://ollama.com/library/qwen3-embedding:0.6b) 639 MB. Same slot constraint. |

Only E5-small was downloaded. Its verified Persian metadata, small CPU export and separation from Ollama drove selection. English, Persian, cross-language quality, RAM and timings below are measured only for that export. No Persian-specific performance claim or local compatibility test is made for the other candidates. File sizes depend on representation. The installation needs network access for public artifacts once. Inference opens local files and uses the CPU provider. No memory is sent to the artifact hosts.

## Data flow and configuration

- [Pipe source](../src/memory/phase4_memory.py) uses the authenticated WebUI ID. The original `facts(owner,kind,value)` composite primary key remains authoritative. Every application query selects the owner before ranking. Maintenance enumerates distinct owners and indexes each separately. No model manages writes.
- The additive `memory_vectors` table joins on owner and kind. It stores model ID, revision (weight and tokenizer hashes plus passage format version), dimension, creation time in Unix nanoseconds, original-content SHA-256 and a little-endian normalized float32 BLOB. Each 384-dimensional vector uses 1,536 bytes. The primary key supplies the index. No external vector service is used.
- SQLite triggers immediately invalidate changed and deleted vectors even for older clients. The Pipe commits the fact first. It encodes missing or stale values and writes only if the owner, key and original value still match. Each vector commits independently. Repeated indexing resumes safely. Retrieval rechecks candidate values after inference. Only model resources are cached. A rejected or sensitive record is excluded from contextual retrieval.
- Single-text E5 inputs use `query: ` and `passage: ` prefixes, mean pooling without padding, L2 normalization and cosine scores. The tokenizer truncates at 512 tokens. The encoder is initialized lazily behind a lock with two CPU threads. Artifact hashes are checked on load. Load failures back off for 60 seconds. Encoding errors retain keyword fallback and leave the saved facts intact. A later contextual request, save or maintenance run can rebuild missing vectors.
- Exact commands and recognized direct questions take precedence. Other requests combine keyword hints with cosine scores. Named projects take priority. Personal intent, topic and score gates reduce unrelated recalls. Descriptive labels help bridge languages. The ranker has English and Persian heuristics, so results measure the full hybrid system. It can still miss paraphrases or admit unrelated facts.
- Source constants are deployment settings. Defaults are `SEMANTIC=True`, `MIN_SCORE=0.82`, `MARGIN=0.023`, `MAX_FACTS=4` and `TOKEN_BUDGET=480`. The margin limits distance from the best semantic match. Keyword bonuses and biography or style hints can admit other candidates. Duplicate normalized values are suppressed. The JSON payload uses a conservative UTF-8 byte bound for Qwen's byte-level tokenizer. This is a ceiling on the facts payload, excluding framing, history and output. Long records may be omitted. Empty retrieval adds nothing.
- Context data is JSON in a user message. A fixed system instruction directs the model to treat that data as untrusted. Instruction-like records are screened, user input is never evaluated as code and generated text cannot call memory operations. Keyword screening cannot guarantee detection of all disguised credentials or malicious prose. There is no encryption at rest beyond host controls. The Pipe does not log memory text or vectors.
- Keep `builtin_tools=false` on both base tags and the Pipe. Keep `memory=false` on the Pipe to avoid mixing native context. No authentication, network, cloud, GPU or generative model changes were made.

## Backup, installation and reindexing

1. Review the live function, volume path, model overrides, workload and container version. Before any upgrade take SQLite online backups of both databases and privately copy the active source, Compose and environment files. Verify each backup with `PRAGMA integrity_check`. The verified root-only set for this deployment is `/root/phase42-before-20261220/`. The deployed source copy is `/root/phase42-deployed-20261220/phase4_memory.py`.
2. Use the existing external volume mounted at `/app/backend/data`. The installed assets directory is `e5-small-614241f` under it. The [installer](../scripts/memory/install_encoder.sh) reproduces the pinned downloads on a fresh compatible host only. It refuses an existing target. The actual installation ran the download, hash checks and wheel installation separately. The combined installer was syntax checked. It was not rerun over the live installation.
3. From the workstation at repository root, define the following helper for the remaining commands. It transfers only reviewed files to a new temporary container directory and prints its path.

```bash
set -o pipefail
container=open-webui-open-webui-1
work=$(ssh ollama "sudo -n docker exec $container mktemp -d")
tar -cf - src/memory/phase4_memory.py src/memory/requirements-cpu.txt scripts/memory/install_encoder.sh scripts/memory/reindex.py tests/memory/test_memory.py tests/memory/test_semantic.py benchmarks/memory/benchmark.py benchmarks/memory/queries.tsv |
  ssh ollama "sudo -n docker exec -i $container tar -xf - -C $work"
run_memory_check() {
  ssh ollama "sudo -n docker exec -w $work -e PYTHONPATH=src/memory $container $*"
}
```

4. Only on a new installation run this on the workstation after confirming CPU and wheel compatibility. The [hashed wheel list](../src/memory/requirements-cpu.txt) targets Linux x86-64 CPython 3.12. The private library directory uses only the exercised inference APIs. Optional tooling such as model hub clients and symbolic shape utilities is omitted. No global Python packages were upgraded.

```bash
run_memory_check bash scripts/memory/install_encoder.sh src/memory/requirements-cpu.txt
```

5. From the workstation, run the isolated checks before changing the production database. Each process uses disposable synthetic data. The scale command starts fresh Python processes.

```bash
run_memory_check python tests/memory/test_memory.py
run_memory_check python tests/memory/test_semantic.py
for mode in cal eval 10 50 100 200; do
  run_memory_check env MODE=$mode python benchmarks/memory/benchmark.py
done
```

6. Once the backups are verified, run this workstation command against the existing Phase 4 database. The [maintenance script](../scripts/memory/reindex.py) requires an existing file. For a model change first disable semantic retrieval, verify the new artifacts and update the model ID, hashes, dimensions, path and passage revision together. Reindex with the matching code and enable it only after verifying counts and quality. Never reuse an incompatible digest.

```bash
run_memory_check python scripts/memory/reindex.py --database /app/backend/data/phase4-memory.sqlite3
```

7. Update `phase4_memory` through the authenticated WebUI Functions editor or administrator API. Preserve its ID, activation and capability overrides. Verify source equality and a temporary save, bilingual recall, edit and delete. Remove the temporary deployment directory after checking its path and contents. The live deployment used disposable Python staging directories and the authenticated update API.

## Measurement and limitations

The [benchmark](../benchmarks/memory/benchmark.py) uses [62 synthetic queries](../benchmarks/memory/queries.tsv) against 14 records. Threshold selection used 18 calibration cases only. After applying the personal intent gate, 0.82 was the highest tested hundredth retaining all 12 calibration positives with zero hits on its six negatives. Evaluation used 44 separate prompts. Each positive has one expected record. Recall and reciprocal rank count misses as zero. Precision divides hits by three slots per positive, including unfilled slots. Its maximum here is 33.33%. Irrelevant retrieval means any result on a negative query. Cross-language accuracy means a top-three hit across language directions. This tests ranking before generation, separate from deterministic command handling.

| Evaluation metric | Phase 4.1 keywords | Hybrid |
|---|---:|---:|
| Recall@3 | 11/32 (34.38%) | 31/32 (96.88%) |
| Precision@3 | 11.46% | 32.29% |
| MRR@3 | 0.3438 | 0.9375 |
| Negative queries with a result | 1/12 | 0/12 |
| Cross-language accuracy | 4/15 | 15/15 |
| English → English | 5/12 | 11/12 |
| Persian → Persian | 2/5 | 5/5 |
| English memory → Persian question | 4/9 | 9/9 |
| Persian memory → English question | 0/6 | 6/6 |

The miss was “How should you address me by name?” The name's similarity was 0.783. The small dataset shares records between splits and includes the specified examples. It does not establish accuracy on arbitrary personal data.

### CPU and storage

Each scale started a new Python process with the OS file cache uncontrolled. Cold encode includes imports, hash verification and session initialization. Warm medians use 21 runs. Keyword timing uses the same 1.2.0 request handler with semantic search disabled. Total SQLite sizes include facts, vectors and indexes. Timings are milliseconds.

| Facts | Cold encode | Warm encode | Index all | First indexed lookup | Warm keyword | Warm hybrid | SQLite bytes | Vector bytes |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 719.37 | 2.62 | 88.87 | 6.92 | 0.52 | 3.63 | 40,960 | 15,360 |
| 50 | 718.38 | 2.58 | 428.32 | 10.48 | 2.16 | 6.98 | 122,880 | 76,800 |
| 100 | 720.03 | 2.59 | 859.59 | 14.54 | 4.26 | 11.26 | 233,472 | 153,600 |
| 200 | 718.06 | 2.58 | 1,716.52 | 23.50 | 8.61 | 20.09 | 462,848 | 307,200 |

The fresh process RSS increase was approximately 448–450 MiB including libraries. Assets and libraries occupied 199,815,385 bytes. WebUI volume allocation varied with WAL and temporary work. Live before and after observations follow. The post-deployment greeting and native generation measurements preceded the first embedding load. The later RAM and container snapshots include the loaded encoder. The general model stayed resident during memory use. Explicit Coder comparison requests intentionally switched models.

| Metric | Before | After |
|---|---:|---:|
| Available host RAM | 11,944 MiB | 11,526 MiB |
| Swap used | 0 | 0 |
| WebUI memory snapshot | 245.3 MiB | 670.2 MiB |
| WebUI CPU snapshot | 1.18% | 0.62% |
| Host busy CPU during generation | 50.18% | 50.18% |
| Docker volume allocated | 4,001,792 B | 205,873,152 B |
| Cold Hi first content / total | 1,771 / 3,864 ms | 1,770 / 3,862 ms |
| Warm Hi first content / total | 80 / 2,233 ms | 79 / 2,232 ms |
| Empty list median via HTTP | 9.96 ms | 10.14 ms |
| Native warm first token | 64.0 ms | 64.2 ms |
| Native generation | 16.39 tokens/s | 16.40 tokens/s |

After the restart and a contextual request with the encoder resident, a repeated warm benchmark gave 64.1 ms, 16.39 tokens/s and 50.18% host busy CPU. Warm Hi streamed after 79.66 ms and completed in 1,931 ms. WebUI used 635 MiB, with 11,511 MiB host RAM available and no swap use. The empty live memory file grew from 12,288 bytes to 40,960 bytes after migration and test cleanup, with mode 0600. Both tables had zero rows. Database integrity passed. The one user, 12 chats and 116 messages were unchanged. Compose and environment files matched the backup.

Cold live save took 736 ms. A duplicate took 12 ms and an update took 25 ms. The live employer, stack, OS, Persian occupation and online-store questions took 673, 1,243, 231, 13 and 1,100 ms respectively. Some responses use direct lookup. Single observations do not establish unchanged performance under load.

## Verification and rollback

Both SQLite backups passed integrity checks. Migration ran twice against an initially empty memory store. The original fixture and eight new [integration tests](../tests/memory/test_semantic.py) passed. No real user memories needed backfilling. The following results combine live authenticated API trials and separate fixtures.

| Test | Result and scope |
|---|---|
| A–E | PASS for the five supplied examples. Direct occupation lookup was also evaluated separately through ranking. All 15 cross-language evaluation cases hit at three. One other English question missed. |
| F–H | PASS for project disambiguation, negative rejection and duplicate suppression. The music fact was absent from migration context. |
| I–J | PASS for replacement fingerprint, unchanged duplicate timestamp and removal from both tables. |
| K | PARTIAL. Synthetic second owner could not see or mutate the first owner's data. A fixture checked isolation before encoding. Only one authenticated account existed. |
| L | PASS. One approved idle WebUI-only restart retained the React record and vector. Fresh recall and contextual generation succeeded. |
| M–O | PASS in fixtures for simulated encoder failure and recovery, empty store, legacy rows, interrupted reindex and revision/dimension changes. |
| P–Q | PASS in fixtures for concurrent writes and deletes, instruction screening, data role separation and payload limits. This does not prove resistance to every adversarial prompt. |
| R–S | PASS for fresh WebUI greetings, both Qwen prose regressions and ordinary context-assisted responses. English bio contained all requested values. Persian bio reproduced the technologies, with incomplete confirmation of other fields. |

Both base models also returned prose on both original prompts through the CLI, native Ollama chat and OpenAI-compatible chat. HTTP probes had a 64-token cap and no structured calls. Anonymous WebUI requests returned 401. Both loopback listeners and WebUI health were confirmed.

The earlier Laravel migration passed PHP syntax checking again but included incorrect positional rollback advice. No Laravel database execution or browser interaction was performed. Explicit temporary records were removed. No second account was created.

1. For a quick fallback set `SEMANTIC=False` in the authenticated function editor. Retain the existing model overrides. For a full code rollback restore `/root/phase42-before-20261220/phase4_memory.py` after checking for newer changes. The additive table can remain. Its triggers still invalidate changed values. Verify greeting, direct recall and CRUD.
2. Back up current data before any further restoration. Do not overwrite newer facts with the empty pre-upgrade snapshot. A full restore requires separate approval, stopped WebUI, matching database and configuration, correct ownership and removal of stale sidecars as described in the [Phase 4 runbook](PHASE-4-PERSISTENT-MEMORY.md). No destructive restore was tested.
3. For Phase 4.3, first verify browser access with two approved accounts and expand held-out paraphrases. Design opt-in extraction with review, provenance, credential screening and explicit deletion controls. No automatic extraction or enterprise RAG was implemented here.
