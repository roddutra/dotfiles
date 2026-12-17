# Omarchy Notes

Verified configuration, recovery steps, and lessons from this workstation.

## Restore this workstation

Apply portable dotfiles:

```sh
./scripts/apply-dotfiles
```

Preview link changes first:

```sh
./scripts/apply-dotfiles --dry-run
```

Install curated packages, plugins, and the saved theme:

```sh
./scripts/bootstrap-omarchy --hardware
```

Use `--dry-run` to inspect bootstrap commands. Omit `--hardware` on a machine without the same AMD CPU and NVIDIA GPU profile.

## Configuration ownership

Tracked Omarchy packages live under `packages/omarchy/`:

- `1password/` makes the 1Password autostart wait for the bar's tray. See [Tray icon missing after login](#tray-icon-missing-after-login).
- `agents/`, `claude/` and `codex/` contain Omarchy-only agent skills and their libraries, mirroring the common packages. The first is the `op-approval-blocked` skill. See `docs/op-approval.md`.
- `bambu-studio/` overrides the Bambu Studio launcher to fix a blank Home tab. See [Bambu Studio Home tab is blank](#bambu-studio-home-tab-is-blank).
- `bluetooth-resync/` restarts the shell when its Bluetooth panel misses a power-on. See [Bluetooth shows off after waking](#bluetooth-shows-off-after-waking).
- `claude-desktop/` contains Claude Desktop launch flags, its login autostart entry and a drop-in that makes that autostart wait for the bar's tray. See [Electron apps cannot reach the keyring](#electron-apps-cannot-reach-the-keyring) and [Tray icon missing after login](#tray-icon-missing-after-login).
- `dictation/` contains the word replacements and personal dictionary that Voxtype and Handy share, and the parser both use. See `docs/voxtype.md`.
- `ghostty/` contains the Linux Ghostty configuration.
- `gvfs/` contains the supervised filesystem bridge for network-file playback. See [Network files browse but will not play](#network-files-browse-but-will-not-play).
- `hypr/` contains personal Hyprland overrides.
- `nvim/` contains the Linux-specific Neovim override.
- `omarchy/` contains the dock preference files.
- `podman/` makes rootless containers wait for the network at login. See [Containers have no internet after boot](#containers-have-no-internet-after-boot).
- `op-approval-watcher/` contains the 1Password approval watcher service. See `docs/op-approval.md`.
- `warden/` contains the signing agent service and the `warden-setup` command. See `docs/warden.md`.
- `screen-relay/` runs browser remote desktop sessions, one per monitor. See `docs/screen-relay.md`.
- `sunshine/` contains the Sunshine remote desktop hosts, disabled since 24 November 2026 in favour of screen-relay. See [Remote desktop with Sunshine](#remote-desktop-with-sunshine).
- `voxtype/` contains managed dictation configuration and Groq cleanup commands. See `docs/voxtype.md`.
- `wayvnc/` contains the VNC server Termix uses for remote desktop. See [Remote desktop with wayvnc](#remote-desktop-with-wayvnc).
- `wireplumber/` contains per-device audio rules: the KEF LSX II LT USB sink never suspends, and the Bose speaker connects only on request. See [Bose speaker connects by itself](#bose-speaker-connects-by-itself).

`system/omarchy/` mirrors paths below `/`. `bootstrap-omarchy --hardware` installs those files as root-owned copies; Stow never touches them. After editing one, run the bootstrap again to update the live copy.

The optional Windows VM for Autodesk Fusion, including `system/omarchy/etc/modprobe.d/kvm-virt-on-demand.conf`, is covered in `docs/windows-vm.md`.

Do not edit `/usr/share/omarchy/`. Omarchy owns it and may replace it during updates. Personal configuration belongs under `~/.config/` and is linked from this repository.

Generated monitor files, backups, secrets, downloaded plugins, and downloaded themes are intentionally excluded. Plugins and the theme are restored from `manifests/omarchy/`.

`~/.config/omarchy/sandman.json` is also untracked: its sleep setting changes too often to be worth recording.

`~/.config/omarchy/shell.json` (bar layout, widgets, plugins and idle timings) is copied, not linked. The shell replaces a link with a regular file when it saves, which made `apply-dotfiles` stop with a conflict, and each machine needs its own devices, tray order and timings. `manifests/omarchy/shell.json` is the seed: `bootstrap-omarchy` installs it only when a machine has no `shell.json`. To record a change made on this machine, run `./scripts/omarchy-shell-config export` and review the diff before committing. `apply-dotfiles` prints a notice whenever this machine's `shell.json` differs from the seed.

Export from the machine whose layout new machines should get. Before committing, check the values that belong to one machine rather than to the layout:

- the webcam widget's `device`, such as `/dev/video0`
- tray `order` entries, some of which carry IDs that change between sessions, such as `tray-icon tray app 47890-1`
- monitor widgets (`omarchy.monitor`, `crmne.hyprmoncfg`) and the `idle` timings

When a change suits only the machine it came from, drop that hunk with `git restore -p manifests/omarchy/shell.json` and keep the rest.

## Alt+Tab switcher

`manifests/omarchy/plugins.txt` restores [omalt-tab](https://github.com/Codesmith28/omalt-tab). The seeded `shell.json` enables its overlay, and the tracked Hyprland bindings load the plugin's own shortcuts when it is installed. `socat` supports its socket client; the binding calls the bundled client directly, so no `make prod` step or helper symlinks are needed.

Alt+Tab selects the previously focused window in recent-use order, which may move left on the workspace display. Shift+Alt+Tab reverses that order. With the switcher open, the arrow keys navigate spatially.

## OMP updates blocked by mise

Mise ignores releases younger than 24 hours by default. Override that protection for one OMP update:

```sh
MISE_MINIMUM_RELEASE_AGE=0s omp update
```

The setting applies only to that command. Verify afterward with:

```sh
omp --version
```

## Codex usage panel says Initialize

The AI app's Codex usage widget starts a separate read-only Codex app-server process to retrieve plan and rate-limit data. `Initialize` means that process timed out during its initial RPC. It does not mean Codex authentication is missing.

Local usage charts can still work because they read local Codex and OMP session records. Do not re-authenticate solely because this widget shows `Initialize`.

## Electron apps cannot reach the keyring

Chromium selects its credential backend from `XDG_CURRENT_DESKTOP`. It does not recognise `Hyprland`, so Electron apps fall back to the `basic_text` backend and report encryption as unavailable even when gnome-keyring is running and unlocked. Claude Desktop reports this as `Your sign-in won't be saved on this device.` and asks you to sign in again after every restart (`For your security, sign in again to keep using Claude.`).

Confirm the cause before reinstalling or unlocking anything:

```sh
grep -i "safeStorage\|backend=" ~/.config/Claude/logs/main.log
busctl --user list | grep org.freedesktop.secrets
```

`backend=basic_text` alongside a live `org.freedesktop.secrets` means desktop detection failed, not the keyring.

Force the backend in `~/.config/claude-desktop-flags.conf`, tracked as the `claude-desktop` package. Only the packaged `/usr/bin/claude-desktop` wrapper reads this file. Anything that runs `/usr/lib/claude-desktop/claude-desktop` directly skips it.

The app's "Launch at login" setting is one of those. Turning it on writes `~/.config/autostart/claude-desktop.desktop` with the real binary in `Exec`, so every boot starts without the flag and signs you out. The `claude-desktop` package tracks that entry pointing at the wrapper instead. The app treats an existing entry as "on" and leaves it alone until the setting changes.

Turning the setting off deletes the link, and `apply-dotfiles` restores it. Turning it back on in the app replaces the link with the broken entry, and `apply-dotfiles` then reports a conflict. Delete the file and run `apply-dotfiles` again. Check what boot will run:

```sh
systemctl --user cat 'app-claude\x2ddesktop@autostart.service' | grep ExecStart
```

It must show `/usr/bin/claude-desktop --startup`. Run `systemctl --user daemon-reload` after changing the entry.

Quit the app and relaunch it, then sign in once more. A fixed session logs no `safeStorage` warnings.

Do not use a `~/.local/share/applications/com.anthropic.Claude.desktop` override. Claude Desktop now writes its own entry there (marked `X-Claude-Generated=true`) on every launch and silently drops any added `Exec` flags.

Any Electron application on Hyprland can hit this. Pass the same flag through that app's flags file or desktop entry.

## Zen asks to unlock 1Password separately

The 1Password desktop app only connects to browser binaries on its built-in list. Zen's `/opt/zen-browser-bin/zen-bin`, the ChatGPT desktop app's `/usr/lib/chatgpt/ChatGPT` and Claude Desktop's `/usr/lib/claude-desktop/claude-desktop` are not on it. The extension still works but needs its own unlock. 1Password's browser helper logs each rejection:

```sh
grep -h "isn't a supported browser" ~/.config/1Password/logs/BrowserSupport/*.log | tail -1
```

A rejected app retries about once a minute, and the helper writes a new log file each time and keeps only the latest 1,000, so older entries are lost within a day.

`bootstrap-omarchy` adds `zen-bin`, `ChatGPT` and `claude-desktop` to `/etc/1password/custom_allowed_browsers`. 1Password ignores the file unless root owns it. Run the bootstrap after changing this list: on 3 Nov 2026 the file was missing because the step had been committed but never run. Then quit 1Password from its tray menu, start it again, and restart the browser. Check that the extension shows the app as connected in its settings, or look for `verified successfully` in the helper log.

## Tray icon missing after login

1Password and Claude Desktop are Electron apps, which look for the tray once at launch and never retry. At login, their autostarts can run before the Omarchy shell has started its tray (`org.kde.StatusNotifierWatcher`), so the app runs without an icon. Relaunching the app brings the icon back. Once registered, Electron re-registers on its own when the shell restarts.

Without the tray, Electron falls back to a GTK tray icon that the shell cannot show. Claude Desktop's journal then shows a `gtk_widget_get_scale_factor` assertion within a second of launch:

```sh
journalctl --user -b | grep 'claude-desktop.*gtk_widget_get_scale_factor'
```

Check which apps registered an icon:

```sh
busctl --user get-property org.kde.StatusNotifierWatcher /StatusNotifierWatcher org.kde.StatusNotifierWatcher RegisteredStatusNotifierItems
```

Both apps are Electron and register as `<unique name>/StatusNotifierItem`, such as `:1.110/StatusNotifierItem`. Find the process that owns a unique name with `busctl --user list`.

Both packages add a drop-in to the unit systemd generates from the app's autostart entry:

- `packages/omarchy/1password/` for `app-com.onepassword.OnePassword@autostart.service`
- `packages/omarchy/claude-desktop/` for `app-claude\x2ddesktop@autostart.service`

Each waits up to 30 seconds for the tray, then launches the app whether or not it appeared. The drop-ins leave the autostart entries alone: 1Password rewrites its entry every time it launches, and Claude Desktop rewrites its entry when "Launch at login" changes.

After restoring the dotfiles, run `systemctl --user daemon-reload`. The drop-ins take effect at the next login.

## Bluetooth shows off after waking

Symptom: after a resume, the bar's Bluetooth panel says "Turned off" and its toggle does nothing, but paired devices still connect and play. `bluetoothctl show` reports `Powered: yes`.

Cause: this machine sleeps in S3, which resets every USB device on wake, including the TP-Link (RTL8761BU) dongle. BlueZ removes `hci0` and adds it back while it is still powering up. Quickshell builds the new adapter from that first snapshot (`Powered=false`) and never re-reads it. When BlueZ's power-on signal lands before Quickshell subscribes, the panel keeps the stale value until the shell restarts. The toggle then sends `omarchy-bluetooth-power on` to an adapter that is already on. Upstream reports: [omacom/omarchy#9561](https://github.com/omacom/omarchy/issues/9561) and the open fix [quickshell-mirror/quickshell#1156](https://github.com/quickshell-mirror/quickshell/pull/1156).

Confirm it from the shell's saved debug log. The last line reading `false` while BlueZ says `Powered: yes` is this bug:

```sh
quickshell log -p /usr/share/omarchy/shell -r 'quickshell.dbus.properties.debug=true' | grep 'hci0/org.bluez.Adapter1:Powered to' | tail -1
```

`omarchy restart shell` fixes it by hand and keeps Bluetooth connections. Tray icons, including 1Password's, register again with the new shell.

`bluetooth-shell-resync.service` in `packages/omarchy/bluetooth-resync/` automates that. It watches BlueZ for adapters being added, and checks every adapter once at login. When BlueZ reports an adapter powered but the shell's log still says `false`, it waits for the session to unlock and restarts the shell. It does nothing when Bluetooth was turned off on purpose. It costs one idle `gdbus monitor` and a bash loop. Watch its decisions with `journalctl --user -u bluetooth-shell-resync`.

After restoring the dotfiles, enable it once:

```sh
systemctl --user daemon-reload
systemctl --user enable --now bluetooth-shell-resync.service
```

Remove the package once Omarchy ships a Quickshell with the upstream fix.

## Bose speaker connects by itself

Symptom: after boot or wake, the Bose Revolve SoundLink connects and becomes the default output without being asked.

Cause: Omarchy's `~/.config/wireplumber/wireplumber.conf.d/bluetooth-a2dp-autoconnect.conf` sets `bluez5.auto-connect` for every Bluetooth card, so PipeWire connects A2DP to each paired, trusted device whenever the adapter appears. S3 wake resets the dongle, so that happens after every wake as well as at boot. `bluetoothctl untrust` does not help: `omarchy-bluetooth-device connect` trusts the device again each time the panel connects it.

`packages/omarchy/wireplumber/` adds `bluetooth-bose-revolve-manual-connect.conf`, which sets an empty `bluez5.auto-connect` for the speaker's address only. It must sort after Omarchy's file. Connect from the Bluetooth panel when you want it. To apply the same to another device, copy the rule with that device's `bluez_card.<address>` name and run `systemctl --user restart wireplumber`.

This only stops the PC from starting the connection. If the speaker itself reconnects to its last host when switched on (untested), `bt-agent` accepts it, because it authorises any paired device.

## Shell crashes when the second monitor turns on

Symptom: turning on the Dell P3421W (DP-2) makes the shell crash and restart itself, showing Quickshell's "Quickshell has crashed" dialog. Nothing is lost and the bar comes back on its own.

Cause: an open Omarchy bug, [omacom/omarchy#11824](https://github.com/omacom/omarchy/issues/11824). When a monitor is added, the shell tears down and rebuilds its bar, background and dock windows. Qt then deletes an item whose window is already gone and segfaults in `QQuickItemPrivate::derefWindow`. It started after the 5 Nov 2026 upgrade from Omarchy 4.0.6 to 4.5.0-3, and the first crash here was on 10 Nov. This machine's details are in [this comment](https://github.com/omacom/omarchy/issues/11824#issuecomment-6809796025). Versions when muted:

- omarchy 4.5.0-3
- quickshell 0.3.2.r7.g2b4501a-1
- qt6-base 6.12.0-3
- qt6-declarative 6.12.0-2

Workaround: on 12 Nov 2026, Omarchy's crash notification for the shell was muted with `omarchy-crash-mute '/usr/bin/quickshell'`. The mute is machine state (`~/.local/state/omarchy/toggles/crash-ignore/quickshell`) and is not restored by this repository. It hides only Omarchy's "Process crashed" notification. Quickshell's own dialog still appears: `QS_DISABLE_CRASH_HANDLER` would hide it, but probably also stops the shell restarting itself, so it is left on.

Turning the monitor on before logging in probably avoids the hotplug. This is untested.

Check for a fix after Omarchy or Qt updates:

1. `gh issue view 11824 --repo omacom/omarchy --comments` to see whether it is closed and which release has the fix.
2. `pacman -Q omarchy quickshell qt6-base qt6-declarative` to compare with the versions above.
3. Turn DP-2 off and on, then check `coredumpctl list /usr/bin/quickshell` and `ls -lt ~/.cache/quickshell/crashes/` for new crashes.

Once the hotplug no longer crashes, unmute with `omarchy-crash-mute '/usr/bin/quickshell' off`, confirm with `omarchy-crash-mute`, and remove this section.

## Waking from sleep hangs with no display

Symptom: some wakes never finish. The fans and case lighting come on, but the monitor gets no signal, Caps Lock does nothing and only holding the power button recovers. That boot's journal ends at `PM: suspend entry (deep)`.

Cause: the `hid_kysona` driver for the VXE NordicMouse dongle (`3554:f58a`) asks the mouse for its battery level every 5 seconds from a timer that keeps running across sleep. Some wakes reset the USB controller (`xHC error in resume, USBSTS 0x401, Reinit`). If the timer fires while the dongle is still being reset, the request crashes the controller driver with `BUG: kernel NULL pointer dereference` in `xhci_urb_enqueue`, called from `kysona_battery_timer_tick`. Every USB device then stays stuck and the resume never finishes. Caught on 21 October 2026 on kernel 7.2.8 with the crash log steps below. As of that date, the upstream driver still has no sleep handling.

Fix: `system/omarchy/etc/modprobe.d/no-hid-kysona.conf` blocks the driver, so the dongle uses `hid-generic`. The mouse works the same. Only its battery level is lost, and nothing on this system displays it. The initramfs includes every HID driver, so the boot image must be rebuilt (`sudo limine-update`) for the block to apply from early boot. `bootstrap-omarchy --hardware` does both.

Check the dongle is on `hid-generic`:

```sh
ls /sys/bus/hid/drivers/hid-generic | grep 3554
```

Ruled out along the way: the NVIDIA 615 driver (its sleep handling is the same as 610's) and the TP-Link Wi-Fi adapter (the hang continued with its driver unloaded before sleep).

`/sys/power/pm_trace` can't name the stalling device on this board: after the forced power-off the BIOS resets the clock to 1 January 2021, wiping the trace.

To catch a kernel log instead:

1. Store crash logs in UEFI memory: put `KERNEL_CMDLINE[default]+=" efi_pstore.pstore_disable=0"` in `/etc/limine-entry-tool.d/pstore.conf`, run `sudo limine-update`, enable `systemd-pstore.service` and reboot.
2. Before a test sleep, make the kernel panic and reboot when a task, CPU or driver is stuck: `sudo sysctl kernel.hung_task_panic=1 kernel.softlockup_panic=1 kernel.hardlockup_panic=1 kernel.panic_on_oops=1 kernel.panic=10`. These last until the next reboot. Disarm them after a good wake by setting all five to `0`.
3. After a hang, wait 5 minutes. A reboot on its own means the kernel was alive, and `systemd-pstore` saves the log under `/var/lib/systemd/pstore/`. Its files are readable only by root, and each record is split into parts numbered from the end of the log. Staying frozen means the hang is below the kernel's watchdogs.

## Type Portuguese accents

`packages/omarchy/hypr/.config/hypr/input.lua` maps Right Ctrl as the Compose key. Tap each key in sequence rather than holding them together.

| Character | Sequence |
|---|---|
| `é` | Right Ctrl, `'`, `e` |
| `á` | Right Ctrl, `'`, `a` |
| `ç` | Right Ctrl, `,`, `c` |
| `ã` | Right Ctrl, `~`, `a` |
| `õ` | Right Ctrl, `~`, `o` |
| `ê` | Right Ctrl, `^`, `e` |
| `à` | Right Ctrl, `` ` ``, `a` |

Use Shift with the final letter for capitals. On a US keyboard, `~` is Shift plus backtick and `^` is Shift plus `6`.

## Universal Select All

`SUPER + A` is defined in `~/.config/hypr/bindings.lua`:

- GUI surfaces receive `CTRL + A`.
- Terminal-tagged surfaces receive Ghostty's select-all chord.
- `hl.unbind("SUPER + A")` ensures the personal binding wins if a future Omarchy release assigns the same chord.

Hyprland captures this compositor-level shortcut before the focused application sees `SUPER + A`.

## Bar widgets and system tray items

A system-tray application must publish a StatusNotifierItem over D-Bus. Omarchy can pin, place in the drawer, or hide an item only after the application publishes it.

- Right-click the tray chevron to manage actual tray items.
- Unpin places a tray item in the expandable drawer.
- Hide removes a tray item from the tray.
- A separate Omarchy bar widget cannot be moved into the tray drawer.

## iMessage in the bar (Blip)

[Blip](https://github.com/nixfred/blip) shows iMessage in the bar, with a MacBook as the gateway over SSH. `manifests/omarchy/plugins.txt` installs the plugin and the seeded `shell.json` places its widget, but the bridge is per machine and is not tracked: `~/.config/blip/`, the `~/bin` shims, the `~/.ssh/blip_ed25519` key and the Mac's `~/.blip/`.

On a restored machine, with someone at the Mac to click the Messages Automation prompt:

```sh
~/.config/omarchy/plugins/nixfred.blip/scripts/blip-setup <user>@<mac>.local
omarchy-restart-shell
```

- The host is the Mac's mDNS name rather than its Tailscale name, so Blip works on any tailnet while both machines are on the LAN. The Blip key is therefore not pinned to an address.
- Set `country_code=61` in `~/.config/blip/bridge.conf`; the wizard defaults to `1`.
- The Mac sleeps normally. Keep it awake (caffeinate) while Blip should be online; asleep, the widget shows offline and catches up later.
- `inter-font` is in `packages.txt` because Blip prefers SF Pro, then Inter, and otherwise uses the monospace theme font. It has no setting for other families.

## Network files browse but will not play

On 8 October 2026, `gvfs-daemon.service` was active but `gvfsd-fuse` and its local FUSE mount were absent, matching the earlier playback failure. MPV rejects raw `smb://` URLs; the bridge exposes file-manager mounts as filesystem paths that MPV and VLC can read. The logs did not establish why the helper disappeared, and the package history showed no GVFS upgrade since installation.

`packages/omarchy/gvfs/` gives systemd ownership of the bridge. The daemon drop-in uses [`--no-fuse`](https://man.archlinux.org/man/gvfsd.1.en) to prevent a second, unsupervised helper. `gvfs-fuse.service` runs [`gvfsd-fuse`](https://man.archlinux.org/man/gvfsd-fuse.1.en) in the foreground, restarts it after unexpected exits, and follows GVFS restarts and graphical-session shutdown. `auto_unmount` removes the stale FUSE mount if the helper dies.

After restoring the dotfiles, enable the bridge once:

```sh
systemctl --user daemon-reload
systemctl --user enable --now gvfs-fuse.service
```

The daemon drop-in takes effect on its next start. To apply it immediately, `systemctl --user restart gvfs-daemon.service` disconnects existing GVFS mounts, so reconnect them yourself afterward.

Check the local service without listing or opening any share:

```sh
systemctl --user status gvfs-fuse.service
systemctl --user is-enabled gvfs-fuse.service
findmnt --kernel --types fuse.gvfsd-fuse
```

Verification: a forced helper failure recovered automatically; restarting GVFS restored exactly one helper and one FUSE mount. MPV decoded generated local HEVC media. No Samba share files or directories were accessed, so playback from the private share still needs a user check. This restores the existing file-manager connection workflow without storing credentials or configuring a new network mount.

## Remote desktop with Sunshine

Sunshine (`sunshine-bin` from the AUR) serves this desktop to Moonlight. It's set up for remote desktop work, not gaming. The Omarchy repository's `sunshine` package lagged a security release, and its build fell back to software encoding on this NVIDIA GPU (`Couldn't scale frame: Invalid argument`). The upstream build behind `sunshine-bin` 2026.914.233613 encodes with NVENC.

**Disabled since 24 November 2026.** screen-relay (`docs/screen-relay.md`) replaced it for remote work, so both services are stopped and disabled. The packages, configs, pairings and UFW rules stay in place. To turn Sunshine back on:

```sh
systemctl --user enable --now app-dev.lizardbyte.app.Sunshine.service sunshine-ultrawide.service
```

To turn it off again, disable the packaged unit, then stop the stow-linked one and remove only its enablement link. `systemctl --user disable` would also delete the stow link in `~/.config/systemd/user/`.

```sh
systemctl --user disable --now app-dev.lizardbyte.app.Sunshine.service
systemctl --user stop sunshine-ultrawide.service
rm ~/.config/systemd/user/graphical-session.target.wants/sunshine-ultrawide.service
systemctl --user daemon-reload
```

Sunshine streams one display per process, and apps can't choose a display, so each monitor has its own host:

| Moonlight host | Display | Ports | Service |
| --- | --- | --- | --- |
| `omarchy` | ASUS, DP-1 | default, web UI on 47990 | `app-dev.lizardbyte.app.Sunshine.service` |
| `omarchy-ultrawide` | Dell, DP-2 | base 48089, web UI on 48090 | `sunshine-ultrawide.service` |

`sunshine-ultrawide.service` sets `CONFIGURATION_DIRECTORY`, so that host keeps its config, credentials, pairings and log in `~/.config/sunshine-ultrawide/sunshine/`. Pair each host separately. Both configs carry the same encoder tuning, so keep them in step. Sunshine's web UI rewrites `sunshine.conf` and `apps.json` in place through the stow links, so changes made there show up in git. Credentials, certificates and pairing state stay untracked.

After restoring the dotfiles, enable both hosts and set web UI credentials for each:

```sh
systemctl --user daemon-reload
systemctl --user enable --now app-dev.lizardbyte.app.Sunshine.service sunshine-ultrawide.service
```

Moonlight can connect over Tailscale or the LAN. In Moonlight, add the ultrawide host with its port, for example `<host-ip>:48089`. Sunshine treats `100.64.0.0/10` as LAN, so neither path uses Sunshine's own encryption.

- Tailscale: the `ts-input` chain accepts all traffic on `tailscale0` ahead of UFW. No rule is needed.
- LAN: two UFW rules, both commented `Sunshine from LAN`, allow the streaming ports from the LAN subnet only. They cover TCP 47984, 47989, 48010, 48084, 48089 and 48110, plus UDP 47998-48000 and 48098-48100. These are base-port offsets -5, 0 and +21 over TCP and +9 to +11 over UDP. The web UI ports (base +1) and mDNS stay closed to the LAN, so pair at the PC or over Tailscale, and add hosts by IP.

Recreate the LAN rules after a reinstall, following the scoping in [LAN access and UFW](#lan-access-and-ufw):

```sh
sudo ufw allow in on <lan-interface> from <lan-subnet> to <workstation-ip> port 47984,47989,48010,48084,48089,48110 proto tcp comment 'Sunshine from LAN'
sudo ufw allow in on <lan-interface> from <lan-subnet> to <workstation-ip> port 47998:48000,48098:48100 proto udp comment 'Sunshine from LAN'
```

Both services start when the autologin session reaches `graphical-session.target`. After a reboot, the LUKS passphrase must be typed at the PC before that happens, so a remote reboot leaves Sunshine unreachable.

Capabilities: Sunshine drops all of them after startup (GHSA-fp6g-27w5-489j). The `Failed to gain CAP_SYS_ADMIN` log lines are expected, because only KMS capture needs that capability and both hosts use `wlr` capture.

## Remmina

Remmina (the VNC and RDP client used to reach the Mac before screen-relay) stays installed with its saved connections, but its tray applet no longer starts at login: `~/.config/autostart/remmina-applet.desktop` has `Hidden=true` (untracked, created by Remmina). Open Remmina from the launcher when needed, or set `Hidden=false` to bring the applet back at login.

## Remote desktop with wayvnc

wayvnc (`wayvnc` from `extra`) serves this desktop over VNC to Termix, the browser SSH and remote desktop app in the homelab. screen-relay is the main remote desktop for interactive work; wayvnc exists so Termix can open a screen beside its terminals.

wayvnc captures one output per process, so each monitor has its own service, matching the Sunshine layout:

| Service | Display | Port |
| --- | --- | --- |
| `wayvnc-dp1.service` | ASUS, DP-1 | 5900 |
| `wayvnc-dp2.service` | Dell, DP-2 | 5901 |

wayvnc exits with `No such output` when its monitor is unplugged or disabled. Without a guard, `Restart=on-failure` turned that into a restart every 5 seconds, each one connecting to Hyprland, while the Dell was off. Each service now runs `~/.config/wayvnc/output-ready <output>` as its `ExecCondition`: it checks the connector in `/sys/class/drm/` first, so an unplugged monitor never touches Hyprland, then confirms that Hyprland has the output enabled. When the check fails, systemd skips the start without marking the unit failed. `wayvnc-dp1.timer` and `wayvnc-dp2.timer` retry their service every 30 seconds while it is not running, so a monitor plugged in later gets its VNC session within about 30 seconds.

Both read `~/.config/wayvnc/config`, which turns on PAM login (the package's `/etc/pam.d/wayvnc`, so the login is the normal Linux account) and TLS through VeNCrypt. The self-signed certificate and key stay untracked in `~/.config/wayvnc/`. The config names them by relative path, and each service sets `WorkingDirectory` to that folder. Do not use wayvnc's `use_relative_paths`: it resolves paths from the config's real location inside this repository, and wayvnc then crashes on start after `Failed to enable TLS authentication`.

After restoring the dotfiles, create the TLS pair and start both services and their timers:

```sh
cd ~/.config/wayvnc
(umask 077; openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -keyout tls_key.pem -out tls_cert.pem -days 3650 -subj "/CN=omarchy")
systemctl --user daemon-reload
systemctl --user enable --now wayvnc-dp1.service wayvnc-dp2.service wayvnc-dp1.timer wayvnc-dp2.timer
```

To stop one, use `systemctl --user stop` on both its timer and its service, then delete their links in `~/.config/systemd/user/graphical-session.target.wants/`. `systemctl --user disable` would also delete the Stow links themselves.

- Tailscale: `ts-input` accepts it ahead of UFW, as for Sunshine.
- LAN: one UFW rule, commented `wayvnc from Termix`, allows 5900 and 5901 from the Termix host only, not the whole subnet:

```sh
sudo ufw allow in on <lan-interface> from <termix-host-ip> to <workstation-ip> port 5900,5901 proto tcp comment 'wayvnc from Termix'
```

Like Sunshine, both services and timers start with `graphical-session.target`, so they are unreachable after a reboot until the LUKS passphrase is typed at the PC.

## LAN access and UFW

A coding app accessed from the Mac required an explicit LAN rule because UFW denied incoming traffic by default. Scope any replacement rule to:

- Interface: `<lan-interface>`
- Source subnet: `<lan-subnet>`
- Destination: `<workstation-ip>`
- TCP port: `<application-port>`
- Comment: `<descriptive-rule-name>`

Network addresses and interfaces may change after reinstalling. Confirm the current interface, subnet, host address, listening process, and threat boundary before recreating the rule. Firewall state is documented rather than applied automatically.

### T3 Code from the LAN

T3 Code's server listens on TCP 3773 on all interfaces. Over Tailscale it needs no rule. On the LAN, one UFW rule, commented `t3code LAN`, allows it from the whole subnet rather than a single client IP, because iOS private Wi-Fi addresses change the phone's DHCP lease. Pairing still requires a token.

```sh
sudo ufw allow in on <lan-interface> from <lan-subnet> to <workstation-ip> port 3773 proto tcp comment 't3code LAN'
```

Without it, the iOS app's "Add environment" fails with `/.well-known/t3/environment timed out after 10000ms` on the LAN address while the Tailscale address works.

### SSH to a LAN IP times out with Tailscale running

Before adding a UFW rule, check the listener, firewall, and return route. Replace `<client-lan-ip>` with the Mac or phone's address on the local network:

```sh
ss -ltn '( sport = :22 )'
sudo ufw status verbose
ip -4 route get <client-lan-ip>
ip -4 route show table 52
```

If `sshd` listens on port 22 and UFW already allows or limits `22/tcp`, but `ip route get` selects `tailscale0` instead of the LAN interface, Tailscale may have accepted an advertised subnet route that overlaps the local LAN. The incoming SSH connection reaches this machine, but its replies take the wrong path. A local route in the main table does not override Tailscale's higher-priority policy-routing table.

If this machine does not need advertised Tailscale subnet routes, disable their acceptance for the current Tailscale profile:

```sh
tailscale set --accept-routes=false
ip -4 route get <client-lan-ip>
```

The route should now use the LAN interface. This preference survives disconnects and restarts, but check it again after switching Tailscale profiles or explicitly changing Tailscale settings. Disabling route acceptance also removes access to any other subnet routes advertised to that profile; do not use this fix if those routes are needed.

## Internet drops when switching or disconnecting Tailscale

Symptom: public sites stop resolving after switching to a work tailnet or running `tailscale down`, then recover the moment the personal tailnet reconnects.

Check what the LAN interface and lerd's dnsmasq use as upstream:

```sh
resolvectl dns
cat ~/.local/share/lerd/dnsmasq/lerd.conf
```

If the LAN interface lists `100.100.100.100` or `fd7a:115c:a1e0::53`, or `lerd.conf` has `server=100.100.100.100`, public DNS depends on Tailscale's resolver. That works only on a tailnet whose DNS settings forward public names. A tailnet with split DNS only returns SERVFAIL (`journalctl -u tailscaled` logs `no upstream resolvers set`), and with Tailscale down the address is unreachable.

Cause: lerd's DNS repair (watcher log `DNS resolution broken, repairing`, or `lerd dns:repair`) takes the first nameservers in `/run/systemd/resolve/resolv.conf` as the upstream. While MagicDNS is active, those are Tailscale's.

Fix: pin lerd's upstream to the LAN resolvers in `~/.config/lerd/config.yaml`, then re-apply:

```yaml
dns:
    upstream:
        - <lan-dns-1>
        - <lan-dns-2>
```

```sh
lerd dns:repair --no-pull
```

Both the repair and lerd's NetworkManager dispatcher prefer `dns.upstream` over detection, so a later repair keeps the LAN resolvers. Verify by switching tailnets and running `tailscale down`: `getent ahostsv4 google.com.au` and `lerd.test` should still resolve.

`lerd dns:repair` re-runs lerd's whole installer, which rewrites tracked files in this repository: it appends an absolute-path `PATH` line to `packages/omarchy/bash/.bashrc` and strips the quotes from the lerd skill's `description`, which makes its frontmatter invalid YAML. Revert both afterwards:

```sh
git checkout -- packages/omarchy/bash/.bashrc packages/common/agents/.agents/skills/lerd/SKILL.md
```

## Tailnet names fail to resolve after boot

Symptom: after a reboot, the Tailscale widget shows the tailnet connected, but `*.ts.net` hosts give "Server Not Found" until Tailscale is disconnected and reconnected.

Check the DNS on `tailscale0`:

```sh
resolvectl status tailscale0
```

Healthy: `100.100.100.100` with `~ts.net` and the tailnet search domain. Broken: `127.0.0.1:5300` with `~test ~.`.

Cause: NetworkManager adopts `tailscale0` as an externally managed device and sends dispatcher hooks an `up` event for it. Lerd's `/etc/NetworkManager/dispatcher.d/99-lerd-dns` then points that interface's DNS at lerd's dnsmasq, about a second after tailscaled sets MagicDNS. A reconnect works because tailscaled pushes its DNS again without a new `up` event.

Fix: `system/omarchy/etc/NetworkManager/conf.d/tailscale-unmanaged.conf`, installed by `scripts/bootstrap-omarchy`, marks `tailscale0` unmanaged, so no dispatcher hook sees it. It uses `unmanaged-devices+=` because lerd's `lerd-dns-link.conf` sets the same key for `lerd0`, and a plain `=` would replace that entry. Lerd rewrites the dispatcher hook on install and repair, but not this file.

Verify:

```sh
NetworkManager --print-config | grep unmanaged-devices   # lists lerd0 and tailscale0
nmcli device status                                       # tailscale0 and lerd0 unmanaged
```

## Containers have no internet after boot

Symptom: after a reboot, Lerd sites load but anything that leaves the machine fails. Laravel throws `could not translate host name "....neon.tech" to address: Try again`, and inside a container `getent hosts google.com` returns nothing while container names such as `lerd-postgres-pgvector` still resolve. `journalctl --user -b | grep aardvark-dns` shows `dns request failed: io error: Network is unreachable`.

Confirm it is the container network rather than DNS:

```sh
podman unshare --rootless-netns ip -br addr
podman unshare --rootless-netns ip route
```

A healthy namespace lists `enp5s0` (or the Wi-Fi interface) with the LAN address and a `default` route. A broken one shows only `lo`, `podman1` and VMware's `vmnet1`, with no default route.

Cause: rootless Podman (pasta) builds one shared network namespace when the first container starts, copying the host's interfaces and routes at that moment. It never picks up a route that appears later. Podman's `podman-user-wait-network-online.service` exists to hold containers back until the network is up, but it polls `network-online.target`, which never activates on Omarchy because `NetworkManager-wait-online.service` is masked. Lerd works around the resulting 90-second stall by writing `10-lerd-no-network-wait.conf`, which replaces the wait with `/bin/true`. The Lerd containers then start at login before DHCP finishes (on 13 Nov 2026 the namespace was built at 20.2 s and `enp5s0` got its IPv4 route at 24.2 s), and stay offline.

Fix: `packages/omarchy/podman/` adds `20-wait-for-default-route.conf`. It sorts after Lerd's drop-in, so its `ExecStart` wins, and it waits up to 30 seconds for an IPv4 default route, then lets the containers start whether or not one appeared. `lerd start` rewrites only its own `10-` file, so the override survives Lerd updates. After restoring the dotfiles, run `systemctl --user daemon-reload`; it takes effect at the next login.

Check the override is active:

```sh
systemctl --user cat podman-user-wait-network-online.service | grep ExecStart
```

The last `ExecStart` must be the `timeout 30` line.

Recover a broken session without rebooting. The namespace is only rebuilt once every container has stopped, so restarting one container is not enough:

```sh
lerd stop
podman ps -q   # must print nothing
lerd start
```

`lerd stop` also stops other projects' workers (such as another site's queue or SSR), so start those again afterwards.

## Bambu Studio Home tab is blank

The Home tab (recent projects, MakerWorld, Print History) is a WebKitGTK page. After the 18 Oct 2026 update to WebKitGTK 2.54.1 and NVIDIA 615, it rendered as a blank white page while the other tabs kept working. Turning off WebKit's DMA-BUF renderer fixes it:

```sh
WEBKIT_DISABLE_DMABUF_RENDERER=1 bambu-studio
```

`packages/omarchy/bambu-studio/` stows a `~/.local/share/applications/BambuStudio.desktop` copy of the packaged entry with that variable added. It covers the app launcher and opening `.3mf`/`.stl` files or MakerWorld links. Running `bambu-studio` from a terminal skips it.

The override is a full copy, so compare it with `/usr/share/applications/BambuStudio.desktop` after a package update changes the icon, MIME types or command. If the variable stops helping, try `WEBKIT_DISABLE_COMPOSITING_MODE=1` instead.

## Symbols render as boxes in Ghostty

When JetBrains Mono lacks a symbol, Ghostty falls back to its built-in monochrome Noto Emoji. That font draws some symbols as boxed or heavy shapes that spill over the next cell. Claude Code shows three of them:

- `⏺` (U+23FA): message bullet, sent only by Claude Code running on macOS, so it appears in SSH and remote Herdr sessions to a Mac.
- `⏸` (U+23F8): plan mode indicator, on every platform.
- `✳` (U+2733): spinner frame, sent only when `TERM=xterm-ghostty`.

`packages/omarchy/ghostty/.config/ghostty/config` maps these to Noto Sans Symbols 2 with `font-codepoint-map`. Herdr and SSH do not change these symbols; the same text renders the same way in a local Ghostty pane.

Check which font draws a symbol:

```sh
ghostty +show-face --cp=0x23fa
```

Only map symbols that tools print without the emoji selector VS16. A mapped codepoint followed by VS16 (`❤️`, `✔️`) renders as a replacement mark instead of a colour emoji, so a blanket mapping of every Noto Emoji fallback breaks emoji in ordinary text. Reload Ghostty with `pkill -USR2 -x ghostty` after editing the map.

## Hyprland checks

Hyprland normally reloads after configuration changes. Validate explicitly:

```sh
hyprctl reload
hyprctl configerrors
```

A successful reload with empty `configerrors` is the required check.

## Useful Omarchy commands

```sh
omarchy commands
omarchy version
omarchy debug --no-sudo --print
omarchy restart shell
omarchy restart terminal
```

Use `omarchy debug` with `--no-sudo --print` so it cannot block on an interactive privilege prompt.
