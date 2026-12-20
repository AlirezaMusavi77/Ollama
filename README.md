# Ollama Private AI Server

Source, tests, documentation and operational runbooks for the self-hosted Ollama server running on the `ollama` Ubuntu host.

## Project status

- **Phase 1 — Infrastructure assessment:** completed.
- **Phase 2 — Ollama, Docker and Open WebUI deployment:** passed.
- **Phase 3 — Model and API evaluation:** completed with quality warnings.
- **Phase 4.2 — Local Memory 1.2.0** combines multilingual E5-small embeddings and keyword retrieval on CPU. Saves and edits remain explicit. Two-account isolation still needs verification.
- **GPU/Vulkan inference:** not verified; CPU inference is the current baseline.
- **LAN access (2026-12-19)** — Open <https://192.168.11.109/> from `192.168.11.0/24` except gateway `192.168.11.1`. HTTP redirects to HTTPS. Internet publication remains pending.

## Server at a glance

| Component | Verified state |
|---|---|
| Hostname / SSH alias | `ollama` |
| OS | Ubuntu Server 26.04.1 LTS |
| CPU | Intel Core i5-11400 |
| RAM | 16 GB |
| GPU | Intel UHD Graphics 730 (Vulkan acceleration unverified) |
| Storage | Samsung 970 EVO Plus NVMe, 500 GB |
| Ollama | 0.40.23 |
| Docker Engine | 29.10.2 |
| containerd | 2.4.3 |
| Buildx | 0.39.1 |
| Docker Compose | 5.8.1 |
| Open WebUI | 0.14.1-slim |
| Nginx | 1.28.3, LAN HTTPS on `192.168.11.109:443`, HTTP redirect on port 80 |
| Ollama API | 127.0.0.1:11434 (loopback only) |
| Open WebUI | 127.0.0.1:8080 (loopback only) |

## Documentation

- [Phase 4.2 semantic memory, deployment, benchmarks and rollback](docs/PHASE-4-2-SEMANTIC-MEMORY.md)
- [Phase 4.1 personal memory commands, tests and recovery](docs/PHASE-4-1-PERSONAL-MEMORY.md)
- [Historical Phase 4 memory commands, tests and rollback](docs/PHASE-4-PERSISTENT-MEMORY.md)
- [Implementation and operations report](docs/IMPLEMENTATION-AND-OPERATIONS.md)
- [Project startup prompt for Codex or another assistant](docs/PROJECT-STARTUP-PROMPT.md)
- [MikroTik network preparation for internet access](docs/MIKROTIK-INTERNET-ACCESS.md)

## Open the WebUI from your workstation

For LAN access, open <https://192.168.11.109/> and sign in with your own WebUI account. The self-signed certificate expires on 2027-01-18 UTC. Have the administrator configure client trust before signing in. The administrator can retrieve the public certificate over SSH on the workstation.

```bash
ssh ollama 'sudo -n cat /etc/nginx/webui-tls/test.crt' > ollama-lan.crt
openssl x509 -in ollama-lan.crt -noout -fingerprint -sha256
```

Expected SHA-256 fingerprint is `50:93:A5:8C:DA:8B:2B:09:F0:7D:68:CB:B6:91:A2:EA:4C:A3:97:BF:A4:55:7C:38:81:65:0D:60:EE:83:81:0B`.

For the existing SSH tunnel, run this on the workstation that has the SSH alias configured:

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:3000:127.0.0.1:8080 ollama
```

Keep the tunnel running, then open [http://127.0.0.1:3000](http://127.0.0.1:3000) in the workstation's browser. Sign in with the administrator account created during setup.

## Use saved memory

1. Select **Local Memory** in the WebUI model picker. Send `Remember that I am a full-stack developer.` and `Remember that I use Laravel, Vue and Docker.` as separate messages.
2. Start a new chat with **Local Memory**. Ask `تخصص من چیست؟` or try `Write a short professional bio for me.`
3. Check `Show memories`. Use `Update my occupation to software engineer` or `Forget my occupation` to manage one record. Never enter credentials.

The stock Qwen entries have automatic built-in tools disabled and do not read this store. See the [bilingual guide](docs/PHASE-4-1-PERSONAL-MEMORY.md) for multiple projects, custom labels and limitations.

The [Pipe](src/memory/phase4_memory.py) keeps facts and vectors in local SQLite. Try `Remember that my operating system is Ubuntu.` followed by `Which Linux distribution do I use?` in a new chat. See the [deployment and test procedure](docs/PHASE-4-2-SEMANTIC-MEMORY.md#backup-installation-and-reindexing) before running the [integration tests](tests/memory/test_semantic.py) or [benchmark](benchmarks/memory/benchmark.py).

## Security notes

- Do not expose Ollama port 11434 or Open WebUI port 8080 directly to a LAN or the public internet.
- Do not commit SSH private keys, passwords, API tokens, bootstrap credentials, or the Open WebUI database.
- Use SSH key authentication. Passwordless sudo is enabled for the dedicated `alireza` account; this grants that account full root-equivalent privileges and must be protected accordingly.
- UFW was reported inactive. Docker manages packet-filtering rules and enables IPv4 forwarding; review Docker's firewall behavior before changing networking.
- Remove `/opt/open-webui/admin-initial.json` on the server after the administrator has changed the bootstrap password and confirmed a successful login. Never copy its contents into this repository.

See the operations report for the verified setup, access procedure, benchmark results, limitations, and next steps.
