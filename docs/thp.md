# What the server-list ping measures

The group and startup checks use the same path. There is no second button.
With **THP** selected and an empty **Probe URL**, the old endpoint measurement
remains useful: it times opening TCP to the node itself. It cannot authenticate
that node or measure UDP, QUIC or AWG.

```text
Empty Probe URL                        Configured HTTPS Probe URL
┌──────┐   TCP   ┌───────────┐         ┌──────┐   selected    ┌───────────────┐
│ App  ├────────►│ Node port │         │ App  ├───profile────►│ Test TLS host │
└──────┘         └───────────┘         └──────┘               └───────────────┘
  Median successful handshakes              CONNECT → validate TLS certificate
```

Set the existing URL field to an HTTPS endpoint you are authorized to test.
Only the host and port matter for the list. No HTTP request is sent by the
profile probe. The separate active SOCKS status still checks the configured
path with HTTPS HEAD and expects status 204.
A number includes time to open a stream through the selected profile and
complete TLS, including cold connection setup when needed. It is not ICMP,
native QUIC RTT, a throughput test or evidence about other destinations.
A dash means no valid measurement; an unavailable result means the attempted
check failed or timed out. Hover for the exact reason.

| Profile | Isolated check |
| --- | --- |
| sing-box, including Hysteria2 and TUIC | Temporary, authenticated loopback SOCKS with a single selected outbound. |
| Xray / Xray bridge | Temporary Xray with the original profile as its only outbound; it does not touch the live bridge. |
| AmneziaWG | Not measured by this implementation. The installed native engines manage system interfaces and routes. Starting the same peer separately can also affect its live remote endpoint. |

The probe does not alter TUN, system proxy, firewall, active selector or OS
routes. It does not open a second native tunnel or fall back to Direct. It
declines to start while Kill Switch or a configured routing/DNS policy
prevents an isolated test. Configurations containing credentials are sent
over stdin, not written to a file or passed as command-line arguments.
