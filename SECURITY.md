# Security Policy

## Supported versions

The project does not publish a formal support window for release versions. Please report issues against the latest published Socksicle release when possible; older releases and development builds may not receive fixes.

## Reporting a vulnerability

Please do not disclose suspected vulnerabilities in a public issue, discussion, or pull request.

1. If GitHub's **Report a vulnerability** option is available for this repository, use it to submit a private report: [Report a vulnerability](https://github.com/Socksicle/desktop/security/advisories/new).
2. If private reporting is unavailable, open a [new issue](https://github.com/Socksicle/desktop/issues/new) containing only a request for a private reporting channel. Do not include exploit details or sensitive data in that public issue.

Include the affected Socksicle version and platform, the impact, steps to reproduce, and a minimal proof of concept where safe. Redact credentials, subscription URLs or tokens, IP addresses, and other personal data. Do not test against systems or accounts you do not own or have explicit permission to assess.

The maintainers will review reports and coordinate a fix and disclosure where feasible. This project does not currently publish a response-time or remediation-time guarantee. Please allow maintainers a reasonable opportunity to investigate before sharing details publicly.

## Local data considerations

Socksicle stores configuration and subscription data on the local machine. Some credential fields are encrypted using AES-GCM, but the key is bundled with the application, so this is not protection against a person who can access the application files or the same user account. Profile exports may contain credentials in plaintext. Treat config files, exports, logs, and subscription URLs as sensitive, and redact them before sharing diagnostic information.

## TUN Kill Switch

The switch in **Settings → Experiments** is off by default. It takes effect on the next protected connection, not when you click the setting. Linux needs root and nftables; Windows needs administrator rights and the packaged WFP helper. A failed installation stops the connection. Do not assume that other applications are protected if Socksicle reports a firewall error.

Socksicle authorizes the first physical proxy hop only. For a hostname it temporarily permits authenticated HTTPS DNS to Cloudflare at `1.1.1.1:443` to resolve that name; it then removes the bootstrap permission and pins one returned address. There is no system DNS fallback. Use an explicit IP for a private or IPv6-only bootstrap network. Direct split rules, LAN sharing and Xray bridge profiles are incompatible; ordinary LAN/torrent bypasses are suppressed for the guarded session.

Engine failures, retry exhaustion and app exit leave the OS guard in place. To release it intentionally, disconnect or use the recovery control in **Settings → Experiments** as administrator. A new session never automatically deletes old firewall rules or restores global firewall policies. If an old-version policy is reported, have an administrator review its original state rather than resetting the system firewall.

This guard covers ordinary routed host IPv4/IPv6 traffic, not privileged programs capable of changing the firewall, raw link-layer traffic, independent network namespaces/virtual switches, or boot-time protection. Blocking forwarding can interrupt container or hotspot networking. [Windows packaging and verification](packaging/windows/KillSwitch.md) describes the additional release checks for that platform.
