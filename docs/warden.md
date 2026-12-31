# Warden: approve agents' access from the phone

[Warden](https://github.com/caldrin-dev/warden) lets a coding agent ask for SSH access, and Rod approves it with a passkey on his phone. The agent gets a certificate that expires by itself. It works while the computer is locked.

**1Password comes first.** At the desk, nothing changes: agents use normal SSH and Rod approves the 1Password prompt. Warden is used only when that approval fails or times out, and only for accounts the Warden server offers.

```text
ssh -> 1Password prompt
 ├─ approved: done, Warden is not involved
 └─ failed or timed out -> op-approval-blocked skill
     ├─ Warden offers the access -> request to Rod's phone -> approve -> agent connects
     └─ it doesn't, or not SSH -> ntfy alert, agent waits for Rod
```

Rod gets one alert per failure, not two. After asking, the agent records the alert with `claim`, which keeps the approval watcher's fallback quiet. If he rejects a prompt at the desk within a few seconds, the agent asks in the chat and leaves his phone alone.

It runs on Omarchy and on Apple silicon Macs. The server is not part of this repository.

## What is tracked

| File | Purpose |
| --- | --- |
| `packages/common/warden/.local/bin/warden-setup` | Installs the pinned CLI, creates the signing key, starts its agent and signs in |
| `packages/omarchy/warden/.config/systemd/user/warden-agent.service` | An `ssh-agent` holding only the signing key, at `$XDG_RUNTIME_DIR/warden-agent.sock` |
| `packages/macos/warden/` | The same agent on macOS: the LaunchAgent `local.warden-agent` and its wrapper, at `~/.config/warden/agent.sock` |
| `packages/common/agents/.agents/skills/warden-access/` | How agents check, ask, connect and handle a refusal. Linked for Claude Code and Codex |
| `packages/common/agents/.agents/skills/op-approval-blocked/` | Sends a blocked SSH step to Warden before falling back to an ntfy alert |

Not tracked, because they belong to one machine or describe a private network:

- `~/.config/warden/signing-key`: can ask for access, but cannot grant it. Never copy it to another machine.
- `~/.config/warden/config.toml`: the server address, agent name and audience.
- `~/.local/bin/warden`: the CLI.

## Set up a new machine

Set up the [1Password approval alerts](op-approval.md#install-on-a-machine) first. They cover everything Warden can't.

1. Apply the packages with `./scripts/apply-dotfiles`, then open a new terminal.
2. Run `warden-setup`. It prints the machine's public key.
3. On the Warden server, register the key under a new agent name. One name per machine lets you revoke one without touching the others:

   ```sh
   warden-server agent add <agent> --server <server> --public-key '<public key>'
   ```

   The full command, with the server's address, is under "Add another computer" in `docs/runbooks/warden-add-access.md` in the private `proxmox-configs` repository.

4. Sign in with the audience printed by step 3:

   ```sh
   warden-setup login <server> <agent> <audience>
   ```

   It ends with `warden doctor`, which must report 0 failed. Then `warden list` shows what is on offer.

5. Lock the screen, have an agent connect to an offered machine, let the 1Password prompt fail, and approve the Warden request on the phone.

The phone needs no change. Its passkey and ntfy subscription belong to the server.

### On a Mac

- **It must reach the Warden server**, which is on the home LAN. Away from home, connect to the homelab tailnet. On the work tailnet it can't ask.
- **Work machines aren't covered from a Mac.** `warden list` shows them, but they accept certificates only from the computers they were set up for. The `proxmox-configs` repository lists those in `docs/security.md`.
- **A sleeping Mac can't ask either.** A locked one can, because the signing key is a plain file. Keys in the Secure Enclave and in 1Password refuse to sign while the Mac is locked.
- The agent's errors go to `~/Library/Logs/warden-agent.log`. After editing the plist, run `launchctl bootout gui/$(id -u)/local.warden-agent`, then `warden-setup`.

## Cover something new

Ask an agent on any machine, in any project: "add SSH to `<machine>` to Warden" or "add the `<service>` API key to Warden". After a missed approval, "add the one that just got blocked" is enough. The `warden-access` skill takes it from there. It states what will change and waits for a yes, then finishes with a test approval on the phone.

Warden can cover SSH logins and API keys sent in an HTTPS header. It can't cover website logins, database passwords, `op read`, `op run` or 1Password `.env` files. Work API keys and passwords stay off it. Work machines can be added, limited to the computer the agents run on.

The server's policy and the full procedure are in the private `proxmox-configs` repository. Adding something there covers every machine that uses the same Warden.

## Shut it down in an emergency

In the private `proxmox-configs` repository, run `scripts/warden-kill.sh`. It stops the server, removes Warden from every machine and ends its open sessions. Ordinary 1Password logins keep working. Add `--check` to see what it would remove. `docs/runbooks/warden-emergency.md` there covers what to do from the phone.

## Update

Keep the CLI on the same version as the server. After checking the release's signature, change `version` and both hashes together in `warden-setup`, then run it on each machine. It refuses a download that doesn't match the hash.

## Remove from a machine

1. On the server: `warden-server agent revoke <agent>`.
2. On the machine, stop the agent, then delete `~/.config/warden` and `~/.local/bin/warden`:
   - **Omarchy:** `systemctl --user disable --now warden-agent`
   - **macOS:** `launchctl bootout gui/$(id -u)/local.warden-agent`

Agents go back to ntfy alerts alone as soon as the `warden` command is gone.
