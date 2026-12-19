# Network request for Open WebUI

Please prepare browser access for authorized users at `https://81.91.156.150/`. **Keep both rules disabled pending separate approval for each stage.** Nginx currently serves LAN users only. Both listeners require reconfiguration before public validation or access.

## Network preparation

1. Identify the internet gateway. If MikroTik only switches traffic, configure NAT on the upstream router. Confirm that the owner-supplied IP `81.91.156.150` is assigned to this connection and is static. Check for upstream NAT, ISP restrictions and existing use of TCP 80 and 443. Report conflicts before changing anything.
2. Reserve `192.168.11.109` for the Ubuntu server in DHCP. Its current gateway is `192.168.11.1`.
3. Back up the router configuration. Prepare a WAN destination NAT rule from `81.91.156.150:443/TCP` to `192.168.11.109:443/TCP` and a matching forward-chain permission. Restrict sources to approved client IP ranges when available. Preserve existing management access. Do not forward SSH, WebUI port `8080` or Ollama port `11434`.
4. Report whether TCP 80 and 443 are available, any source restrictions and the planned activation time.

## Proposed certificate validation

For [Let’s Encrypt HTTP-01](https://letsencrypt.org/docs/challenge-types/), prepare a separate TCP rule from `81.91.156.150:80` to `192.168.11.109:80`. Enable it only after approval and confirmation that for the public IP Nginx serves only `/.well-known/acme-challenge/` and rejects all other public HTTP requests. Preserve the LAN redirect. Keep TCP 443 disabled during validation. Port 80 must remain reachable for automatic renewals if this method is used. If unavailable, report the conflict before proceeding.

## Activation and rollback

After trusted HTTPS is ready and publication is approved, enable the TCP 443 rule and test from a mobile network with Wi-Fi off. Confirm the browser trusts the certificate for the public IP, WebUI requires sign-in and an authorized user can receive a chat response. Report the result.

If the test fails or existing access is affected, disable the new rules and verify existing services still work.
