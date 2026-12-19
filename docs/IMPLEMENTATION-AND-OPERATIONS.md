# Ollama Private AI Server — Implementation and Operations Report

**Repository:** https://github.com/AlirezaMusavi77/Ollama  
**Remote host / SSH alias:** `ollama`  
**Report status:** Consolidated from the completed Phase 1–3 assessment and implementation results supplied during the project.  
**Last consolidated:** 2026-12-19

> This document records verified results reported during implementation. It does not replace a fresh live audit of the server. Where an exact setting was not included in the completion evidence, this report says so rather than guessing.

## 1. Executive summary

A dedicated Ubuntu server was installed and configured to run local language models through Ollama, with Docker and Open WebUI providing a browser-based chat interface. Administration is performed remotely from the workstation through SSH public-key authentication.

Phase 1 assessment completed, Phase 2 deployment passed, and Phase 3 model/API evaluation completed. The system is operational with loopback-only service bindings and browser access through an SSH tunnel.

The server currently uses CPU inference. Intel UHD 730 Vulkan acceleration has not been verified. Persian response quality is inconsistent with the installed small models, and coding benchmark results are weak; these are known limitations, not installation failures.

Persistent cross-conversation AI memory and enterprise knowledge-base/RAG features have **not** been implemented. They remain future work.

## 2. Hardware and operating system

| Item | Assessment |
|---|---|
| Operating system | Ubuntu Server 26.04.1 LTS |
| Hostname | `ollama` |
| CPU | Intel Core i5-11400 |
| Memory | 16 GB |
| Graphics | Intel UHD Graphics 730 |
| Storage | Samsung 970 EVO Plus NVMe, 500 GB |
| Initial free disk reported | Approximately 426 GiB |
| Initial available RAM reported | Approximately 14.28 GiB |

The installer used the standard Ubuntu Server installation, Ethernet DHCP, a whole-disk ext4 root filesystem and an EFI system partition. LVM and disk encryption were not selected. The SSD was selected as the installation target; this replaced the previous Windows installation on that disk.

The initial DHCP address observed during installation was `192.168.11.109/24`. It is not guaranteed to remain current. Use `ssh ollama` as the supported connection method and inspect the current address with `hostname -I` when needed.

## 3. Access and credential management

### 3.1 SSH access

The workstation has an SSH client configuration alias named `ollama`. Public-key authentication was tested successfully, and the connection works without an interactive SSH password prompt.

Connect from the authorized workstation:

```bash
ssh ollama
```

Inspect the effective SSH configuration locally:

```bash
ssh -G ollama
```

Useful fields include `hostname`, `user`, `port` and `identityfile`. The actual private-key path and server address are intentionally not recorded in this repository.

A typical SSH config entry has this shape, but use the values already configured on the workstation rather than replacing them blindly:

```sshconfig
Host ollama
    HostName <current-server-address-or-dns-name>
    User alireza
    IdentityFile <path-to-private-key>
    IdentitiesOnly yes
```

The private key remains on the workstation. Only its corresponding public key is installed in the remote account's `~/.ssh/authorized_keys`. Never commit or copy the private key to this repository or the server.

For a diagnostic connection:

```bash
ssh -v ollama
```

### 3.2 Passwordless sudo

The remote account `alireza` was configured for passwordless sudo. The intended sudoers rule is:

```sudoers
alireza ALL=(ALL:ALL) NOPASSWD: ALL
```

It was verified that `sudo -n` works, including a harmless non-interactive privilege check.

To inspect the live configuration on the server:

```bash
sudo -n -l
sudo -n true
sudo visudo -c
```

The rule is commonly stored in `/etc/sudoers.d/alireza`, with root ownership and restrictive permissions. Verify the actual file before editing it. Use `visudo`, not a plain text editor, for sudoers changes.

**Security implication:** passwordless sudo gives any process running as `alireza` full root-equivalent control. Protect the workstation's SSH private key and restrict who can log in as this account. Do not weaken SSH key protections.

### 3.3 Open WebUI administrator credentials

Open WebUI administrator authentication was tested. During bootstrap, a temporary server-side file was reported at:

```text
/opt/open-webui/admin-initial.json
```

The initial credential must be retrieved privately over the SSH session only if it is still needed. Do not paste it into chat, shell command arguments, logs, or Git.

After setting a new administrator password and verifying a fresh login, remove the bootstrap file on the server:

```bash
sudo rm -f /opt/open-webui/admin-initial.json
```

Confirm that the file no longer exists:

```bash
sudo test ! -e /opt/open-webui/admin-initial.json && echo "bootstrap file removed"
```

The setup report stated that anonymous access and further registration were rejected. Never store the administrator password in this repository.

## 4. Installation and implementation history

### Phase 0 — Ubuntu Server installation

Completed interactively at the physical machine:

1. Downloaded the Ubuntu Server 26.04.1 AMD64 ISO.
2. Created a bootable USB installer from Windows.
3. Booted the ASUS-based PC using its UEFI USB boot option.
4. Selected the standard Ubuntu Server installation, not the minimized option.
5. Left third-party driver selection disabled.
6. Configured the wired Ethernet interface using DHCP.
7. Left the HTTP proxy field empty.
8. Selected the Samsung 970 EVO Plus 500 GB SSD as the whole-disk installation target.
9. Used EFI and ext4 root partitions; LVM and LUKS encryption were not enabled.
10. Created the `alireza` user and set the host name to `ollama`.
11. Skipped Ubuntu Pro.
12. Installed OpenSSH Server and initially allowed password authentication.
13. Selected no optional featured server snaps.
14. Completed installation and verified remote SSH access.

### Phase 1 — Read-only infrastructure assessment

Completed and saved on the server:

`~/ai-server/docs/PHASE-1-ASSESSMENT.md`

Checks included OS/kernel, CPU and virtualization, RAM/swap, storage, graphics, network, internet access, SSH, sudo, installed tools, services, listening ports and firewall.

Results:
- SSH public-key access: PASS.
- Passwordless `sudo -n`: PASS.
- Hardware and OS: confirmed.
- UFW: inactive at assessment time.
- SSH password authentication: enabled at assessment time (warning).
- Ollama website download endpoint returned HTTP 403; an official GitHub release download path was investigated.
- Intel Vulkan runtime/tools were absent, so GPU inference was not verified.

The assessment did not authorize installation until approval was given.

### Phase 2 — Ollama, Docker and Open WebUI

Completed and reported as passed.

**Ollama**
- Installed Ollama 0.40.23.
- Configured and started it as a systemd service.
- Verified API and inference.
- Verified that the model remained available after an Ollama service restart.
- Bound its API to `127.0.0.1:11434`.
- Kept cloud usage disabled in the approved deployment configuration.
- Model storage was configured persistently. Inspect the live service/environment to confirm the exact current model path before changing it.

**Docker**
- Installed Docker Engine 29.10.2.
- Installed containerd 2.4.3.
- Installed Buildx 0.39.1.
- Installed Docker Compose 5.8.1.
- Docker-managed firewall/forwarding changes were explicitly approved after the host firewall and forwarding state were inspected.
- Docker enabled IPv4 forwarding and added its managed packet-filtering rules.
- A fresh SSH connection succeeded after Docker started.
- UFW remained inactive.

**Open WebUI**
- Deployed Open WebUI 0.14.1-slim.
- Bound the web interface to `127.0.0.1:8080`.
- Enabled administrator authentication.
- Verified administrator sign-in and authenticated chat.
- Verified anonymous access and user registration were rejected.
- Verified the administrator account persisted across container recreation.
- Verified access through an SSH tunnel.
- Verified that both Ollama and Open WebUI ports refused connections on the server's LAN addresses.

### Phase 3 — Model, API and quality evaluation

Completed. The following two models were reported installed:

- `qwen2.5:3b` — general-purpose baseline.
- `qwen2.5-coder:3b` — coding comparison.

The model evaluation verified native Ollama chat, NDJSON streaming, OpenAI-compatible chat, model visibility in WebUI, authenticated use, conversation persistence across sign-out/sign-in, anonymous access rejection and SSH tunnel access.

**General model benchmark**
- CPU generation: 16.4–16.9 tokens/second.
- Context: 4,096 tokens.
- First-token latency unloaded: 2.04–2.24 seconds.
- Warm first-token latency: 65–66 ms.
- Approximately 11.7 GiB host memory remained available at the lowest sampled point.
- Swap use: zero.

**Coding comparison**
- Coder model: 4/10 over five prompts.
- General model: 3/10 over the same five prompts.
- Median generation speed was nearly identical: 15.80 versus 15.76 tokens/second.
- Both models failed tested Laravel concurrency, Vue stale-response and SQLite correctness scenarios.

The small sample is directional only; it is not a statistically robust model ranking. Keep the general model as the baseline. Use Coder for drafts that must be reviewed and tested.

**Persian quality warning**
- A 96-token cap truncated one DNS answer.
- Raising the cap allowed completion but did not fix a factual error.
- A follow-up switched mostly to Chinese and stopped normally after 56 tokens.
- Therefore language switching is not explained by output truncation alone.

The proposed `qwen3.5:4b-q4_K_M` Persian/reasoning trial was recommended but was **not downloaded** in the reported Phase 3 work.

## 5. How to open Ollama / Open WebUI in a local browser

Open WebUI is the browser interface. Ollama itself is an inference API and does not provide the ChatGPT-like web UI in this deployment.

### Step 1 — Start the SSH tunnel on the workstation

Run this command in a local terminal on the workstation (not inside the remote SSH shell):

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:3000:127.0.0.1:8080 ollama
```

Keep this terminal open while using the interface. The tunnel forwards local workstation port 3000 to the server's loopback-only WebUI port 8080.

### Step 2 — Open the browser

On the same workstation, open:

[http://127.0.0.1:3000](http://127.0.0.1:3000)

Sign in using the Open WebUI administrator account and its current password.

### Step 3 — Stop the tunnel

When finished, return to the terminal running the tunnel and press `Ctrl+C`.

### Troubleshooting

Check the SSH alias:

```bash
ssh -G ollama
```

Check the server-side services:

```bash
ssh ollama 'sudo systemctl status ollama --no-pager'
ssh ollama 'sudo docker ps'
ssh ollama 'ss -lntp | grep -E "11434|8080"'
```

Expected listeners are loopback-only:
- `127.0.0.1:11434` — Ollama API.
- `127.0.0.1:8080` — Open WebUI.

If local port 3000 is already in use, choose another local port, for example:

```bash
ssh -N -L 127.0.0.1:3001:127.0.0.1:8080 ollama
```

Then open `http://127.0.0.1:3001`.

## 6. API access

The Ollama API is intentionally loopback-only on the server. From the server itself, test:

```bash
curl -fsS http://127.0.0.1:11434/api/version
```

List installed models:

```bash
ollama list
```

A local chat request example:

```bash
curl http://127.0.0.1:11434/api/chat \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen2.5:3b",
    "messages": [
      {"role": "user", "content": "Explain what Ollama does in one paragraph."}
    ],
    "stream": false
  }'
```

For a remote workstation, use an SSH tunnel for the API too, rather than changing the server bind address:

```bash
ssh -N -L 127.0.0.1:11434:127.0.0.1:11434 ollama
```

Then the workstation can call `http://127.0.0.1:11434` while that tunnel remains open. Do not expose this unauthenticated API directly to a LAN or the public internet.

## 7. Current security posture and cautions

| Area | Reported state | Operational guidance |
|---|---|---|
| SSH | Public-key login works; password auth was enabled during assessment | Consider disabling password authentication only after confirming key login in a second session and retaining recovery access |
| Sudo | Passwordless sudo for `alireza` | Treat this account as root-equivalent |
| UFW | Inactive | Do not assume UFW protects Docker-published ports |
| Docker firewall | Docker forwarding and packet-filter rules enabled | Review Docker-managed rules and avoid publishing unnecessary ports |
| Ollama API | Loopback-only | Preserve `127.0.0.1:11434` |
| Open WebUI | Loopback-only and authenticated | Preserve `127.0.0.1:8080`; use SSH tunnel |
| Bootstrap credential file | Temporary file was reported | Remove after password rotation and login verification |
| Secrets in Git | None should be committed | Keep secrets, keys, databases and `.env` files out of Git |

Docker's packet-filtering behavior is documented at:
https://docs.docker.com/engine/network/packet-filtering-firewalls/

## 8. Current limitations and known warnings

1. **CPU-only inference:** Intel UHD 730 Vulkan acceleration remains unverified. Vulkan tools/runtime were absent during assessment; no GPU inference claim should be made.
2. **Persian response quality:** both language switching and factual errors were observed with the small general model.
3. **Coding quality:** the coder model's small benchmark advantage is not enough to trust generated code without review and tests.
4. **Memory:** conversation persistence in Open WebUI was verified, but cross-conversation long-term personal memory has not been implemented or validated.
5. **Knowledge base/RAG:** no organization-wide document or repository RAG pipeline has been implemented.
6. **Remote access:** browser access is currently through an SSH tunnel; no public reverse proxy is configured.
7. **Firewall:** UFW remains inactive. Docker manages its own firewall rules; review this carefully before changing networking or publishing container ports.

## 9. Documentation produced on the server

The following files were reported saved and verified under `~/ai-server/docs/`:

- `PHASE-1-ASSESSMENT.md`
- `PHASE-2-INSTALLATION-REPORT.md`
- `OLLAMA-CONFIGURATION.md`
- `DOCKER-OPEN-WEBUI.md`
- `SECURITY-CONFIGURATION.md`
- `MODEL-BENCHMARK.md`
- `TROUBLESHOOTING.md`
- `PHASE-3-MODEL-EVALUATION.md`
- `PERSIAN-BENCHMARK.md`
- `CODING-BENCHMARK.md`
- `OLLAMA-API-INTEGRATION.md`

Reproducible Phase 3 fixtures, scripts and raw responses were reported under `~/ai-server/phase-3/`.

These server-side files are not automatically synchronized with this GitHub repository. This repository contains the consolidated operational record and should be updated when the server configuration changes.

## 10. Recommended next steps

1. Verify administrator password rotation and remove the bootstrap JSON file.
2. Re-audit SSH password authentication and harden it after confirming key-based recovery access.
3. Back up Open WebUI persistent data and Ollama model data.
4. Design and implement persistent cross-chat memory as a separate, testable subsystem.
5. Evaluate the recommended Persian/reasoning model only after recording a repeatable baseline and confirming disk/RAM headroom.
6. Investigate Intel Vulkan acceleration separately; keep CPU as the known-good fallback.
7. Expand coding benchmarks before selecting a default coding model.
8. Keep service ports loopback-only and use SSH tunnels for remote administration.

## 11. Operational command quick reference

```bash
# Connect to the server
ssh ollama

# Open WebUI from the workstation
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:3000:127.0.0.1:8080 ollama

# Check Ollama service
sudo systemctl status ollama --no-pager

# Check Docker containers
sudo docker ps

# Check Ollama API locally on the server
curl -fsS http://127.0.0.1:11434/api/version

# List installed models
ollama list

# Check disk and memory
df -h
free -h

# Check service listeners
ss -lntp | grep -E '11434|8080'
```

---
**End of report.**