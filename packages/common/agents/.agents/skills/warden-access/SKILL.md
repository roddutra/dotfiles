---
name: warden-access
description: "Two jobs. (1) Ask Rod's phone for access through Warden after a 1Password approval failed or timed out: load it when the `op-approval-blocked` skill says to, or when Rod asks for Warden by name. Never load it first for ordinary SSH; 1Password comes first, because Rod is usually at the desk to approve it. (2) Add, change or remove what Warden covers: load it when Rod asks to add a machine, SSH login, API key or credential to Warden, to have something covered for remote or phone approval, or asks what Warden can cover."
---

# Access through Warden

To add, change or remove what Warden covers, go to [Add something to Warden](#add-something-to-warden).

Warden gives an agent a short-lived SSH certificate, or makes HTTPS calls with an API key the agent never sees, after Rod approves the request on his phone. It is the second choice: **always try 1Password first**, and come here only when that approval was not given.

## 1. See whether Warden covers it

```sh
warden list      # machines, accounts and API keys on offer; asks no one
warden status    # live grants and pending requests; asks no one
```

Target names can differ from SSH aliases. Compare the address with `ssh -G <alias> | grep '^hostname'`.

`warden list` shows the same machines on every computer, but **work machines accept Warden only from the computers they were set up for**. On a Mac, treat them as not covered unless `docs/security.md` in `proxmox-configs` lists that Mac.

If nothing on offer can do the work, go back to `op-approval-blocked` and carry on from its `notify` step. Tell Rod in the chat that Warden doesn't cover it, and that he can ask you to add it.

Reuse a live grant only if your own request in this session created it.

## 2. Ask

```sh
warden request ssh <target> --user <user> --for 15m --session "<project>" --goal "<what and why>"
warden request api <key> --for 15m --session "<project>" --goal "<what and why>"
```

An `api` request is read-only unless you name more, such as `--methods POST`.

- **Run it in the background.** It waits up to 10 minutes for Rod, and the approval is lost if the command is killed.
- Don't pipe it. It prints a fingerprint in words: tell Rod the words, so he can compare them on his phone.
- Ask right before you need it, for the shortest time that covers the work, at most 1 hour.
- The goal is all Rod sees when deciding. State what you will do and why, truthfully, in one line with nothing secret.
- Ask for the machine you need, not the virtualisation host it runs on, when both are offered. An approval for the host reaches everything on it.
- Never ask Rod to choose "Always approve".
- A computer can have one open request at a time. If another session's request is pending, do other work and try again after it ends. Don't cancel it.

Once it prints the fingerprint, record that Rod has been alerted. This stops the approval watcher sending him a second alert for the same failure. Ignore its output:

```sh
~/.agents/lib/op-approval/claim take --source skill
```

Tell Rod in the chat what is waiting on his phone, then carry on with independent work.

## 3. Connect

```sh
warden ssh <target> -- <command>
warden http <key> GET <url>      # Warden adds the key itself
```

For `scp`, `rsync` and similar, write the settings to a temporary file just before connecting, then pass it with `-F`:

```sh
warden ssh-config <target> > "$file"
scp -F "$file" <local> <target>:<path>
```

Never include that output in `~/.ssh/config`.

If this computer can't reach the machine directly but another offered machine can, request both, one after the other, and tell Rod why there are two. Then add `-o ProxyCommand='warden ssh <other> -- nc %h %p'` to the `ssh -F` or `scp -F` command. Warden allows no port or agent forwarding, so `-J` doesn't work.

When the work is done, run `warden revoke <grant>` for the grant you created. Close any open session too, because expiry and revocation stop new logins only.

## 4. When you don't get access

| `warden request` exit code | Meaning | Do |
| --- | --- | --- |
| 2 | Rod denied it | Stop that step and ask him what to change |
| 3 | It expired unanswered | Report the step as blocked and continue with independent work. Ask again only when Rod says so |
| 6 | It was cancelled | Ask again only if you still need it |
| 1 | Error | Read the message. It may be another session's pending request |

**A denied or expired request is final for that step.** Don't reach the same machine through 1Password, another account, another host or a deployment tool instead. Rod has already been alerted, so don't run `notify` either. Retry, through 1Password or Warden, only when he says so in the chat.

## Add something to Warden

The server, its policy and the full procedure live in Rod's private `proxmox-configs` repository, in `docs/runbooks/warden-add-access.md`. **Follow that runbook; don't improvise from this summary.**

1. **Find the repository.** Look for a `proxmox-configs` clone under `~/Projects` and `~/Developer`. If there is none, clone `roddutra/proxmox-configs` with `gh`. Pull first, read its `AGENTS.md`, and leave any uncommitted work there alone.
2. **Check Warden can cover it.** It can cover SSH to Rod's own machines and, under the runbook's extra rules, his work machines. It can also cover personal API keys sent in an HTTPS header. It can't cover website logins, database passwords, `op read`, `op run`, 1Password `.env` files or Git over SSH. Work API keys and passwords never go on this Warden, even though work machines can. If it can't be covered, tell Rod plainly and stop.
3. **Say what will change** (the machine and account, or the key, its address and its methods), the risk and how to undo it. Wait for Rod's yes to that specific item.
4. **Follow the runbook** through to its test, where Rod approves a real request on his phone, and its documentation step.

**Shutting it all down.** If Rod wants a kill switch, or thinks Warden, its key or an agent is compromised, point him to `docs/runbooks/warden-emergency.md` in that repository. `scripts/warden-kill.sh` there removes Warden from every machine. Run it only when he tells you to; `--check` changes nothing and is safe at any time.

If Rod says "add the one that just got blocked", take the machine and account, or the API, from the command that failed.
