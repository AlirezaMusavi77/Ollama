# Ollama Private AI Server

Documentation and operational runbooks for the self-hosted Ollama server running on the `ollama` Ubuntu host.

## Project status

- **Phase 1 — Infrastructure assessment:** completed.
- **Phase 2 — Ollama, Docker and Open WebUI deployment:** passed.
- **Phase 3 — Model and API evaluation:** completed with quality warnings.
- **Persistent cross-chat memory:** planned, **not implemented**.
- **GPU/Vulkan inference:** not verified; CPU inference is the current baseline.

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
| Ollama API | 127.0.0.1:11434 (loopback only) |
| Open WebUI | 127.0.0.1:8080 (loopback only) |

## Documentation

- [Implementation and operations report](docs/IMPLEMENTATION-AND-OPERATIONS.md)
- [Project startup prompt for Codex or another assistant](docs/PROJECT-STARTUP-PROMPT.md)

## Open the WebUI from your workstation

Run this on the workstation that has the SSH alias configured:

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:3000:127.0.0.1:8080 ollama
```

Keep the tunnel running, then open [http://127.0.0.1:3000](http://127.0.0.1:3000) in the workstation's browser. Sign in with the administrator account created during setup.

## Security notes

- Do not expose Ollama port 11434 or Open WebUI port 8080 directly to a LAN or the public internet.
- Do not commit SSH private keys, passwords, API tokens, bootstrap credentials, or the Open WebUI database.
- Use SSH key authentication. Passwordless sudo is enabled for the dedicated `alireza` account; this grants that account full root-equivalent privileges and must be protected accordingly.
- UFW was reported inactive. Docker manages packet-filtering rules and enables IPv4 forwarding; review Docker's firewall behavior before changing networking.
- Remove `/opt/open-webui/admin-initial.json` on the server after the administrator has changed the bootstrap password and confirmed a successful login. Never copy its contents into this repository.

See the operations report for the verified setup, access procedure, benchmark results, limitations, and next steps.
