# Windows Kill Switch backend

Build from an x64 Visual Studio Developer PowerShell with the desktop C++ workload and Windows SDK:

```powershell
.\packaging\windows\build-kill-switch.ps1
```

This builds `socksicle-wfp.dll` next to `main.py` for development. For release builds pass `-Destination dist/Socksicle.dist` after compiling the standalone application and before staging installers or portable ZIPs. Include the DLL alongside `Socksicle.exe` in all full Windows distributions. The DLL is part of the immutable OTA runtime fingerprint, not the delta payload. Upgrading a build without this DLL requires the full installer or portable package. Source distributions without the DLL cannot activate the Kill Switch. Developer builds using Python require literal proxy addresses for protected connections; only the packaged executable gets the temporary HTTPS DNS bootstrap permission.

The DLL maintains an owned persistent WFP provider and sublayer. Removing its rules does not change Windows Firewall profile defaults or other applications' WFP filters. A normal app exit is handled by the connection manager. After a crash, reopen the same version with administrator rights and explicitly release the policy in the app. Do not reset the system firewall. In a disposable test VM only, targeted recovery is also available with `python -c "from utils.killswitch_windows import remove; remove()"` from the developer build as administrator.

Before shipping, test on a disposable Windows VM with console access and capture on a separate peer: previously established IPv4 and IPv6 TCP flows, UDP and DNS outside TUN, exact endpoint scoping against a different executable, TUN traffic, DHCP/IPv6 neighbor discovery, adapter recreation, failed replacements, process termination/crash and explicit release. Persistent filtering across application crashes is not a boot-time protection guarantee. Virtual switches, kernel-injected packets, system firewall overrides and boot/BFE transitions require separate testing; this backend does not claim coverage of non-host networking.

## Disposable Hyper-V two-VM check

1. On the Hyper-V host create a **Private** switch and attach just two disposable VMs to it. Verify the switch type on the host with Get-VMSwitch. Do not use the Default Switch, NAT, bridge, Internet Connection Sharing, or attach a second NIC. Use the VM console, not a network login. Checkpoint the test guest before arming.
2. Configure the Windows guest named SOCKSICLE-WFP with static 192.0.2.10/24 and fd53:4f43:4b53::10/64. Do not configure gateways or DNS, and disable IPv6 Router Discovery on the lab interface. Set the allow-run marker only in this guest: Socksicle-WFP-Disposable-Lab.txt at the root of its system drive, with exact content HYPER-V-PRIVATE-SOCKSICLE-WFP-V1. The marker attests to the separate host-side private-switch check; the guest cannot inspect switch type itself.
3. Configure the peer addresses 192.0.2.20/24 and fd53:4f43:4b53::20/64 with no gateway. Allow only peer TCP/UDP 5050 and UDP 53 on its lab interface. As a user who can bind port 53 on the disposable peer, run python packaging/windows/check-kill-switch-lab.py peer-private-hyperv.
4. Build the Windows DLL, then from an elevated guest console at the repository root run python packaging/windows/check-kill-switch-lab.py guest-private-hyperv. This refuses a non-Hyper-V or incorrectly configured guest, another live NIC, default routes, and existing Socksicle rules. Keep the console open and the network isolated; packet capture on the peer can independently corroborate the receipt ledger.
5. The harness stops the policy-owning process, verifies peer-side non-receipt of forbidden traffic while the filter remains, and removes only its owned policy on exit. If forcibly interrupted after arming, use the targeted console recovery command above or discard the checkpointed VM.

The harness exercises IPv4 and IPv6 DNS wire queries, existing TCP/UDP sockets, exact program scoping, failed replacement before commit, persistence after forced process termination and explicit release. It does not start sing-box/Wintun, validate a genuinely configured tunnel route, emulate BFE restart/reboot, or trigger real TLS DNS bootstrap and DHCP. Those are separate native test cases, not supported by this harness.
