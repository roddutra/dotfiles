---
name: warden-access
description: Ask Rod's phone for SSH access through Warden after a 1Password approval for SSH failed or timed out. Load it when the `op-approval-blocked` skill says to, or when Rod asks for Warden by name. Never load it first for ordinary SSH; 1Password comes first, because Rod is usually at the desk to approve it. Not for git hosting such as GitHub, or the `op` CLI.
---

# SSH access through Warden

Warden gives an agent a short-lived SSH certificate after Rod approves the request on his phone. It is the second choice: **always try normal SSH with 1Password first**, and come here only when that approval was not given.

## 1. See whether Warden covers it

```sh
warden list      # targets and accounts on offer; asks no one
warden status    # live grants and pending requests; asks no one
```

Target names can differ from SSH aliases. Compare the address with `ssh -G <alias> | grep '^hostname'`.

If no offered account can do the work, go back to `op-approval-blocked` and carry on from its `notify` step.

Reuse a live grant only if your own request in this session created it.

## 2. Ask

```sh
warden request ssh <target> --user <user> --for 15m --session "<project>" --goal "<what and why>"
```

- **Run it in the background.** It waits up to 10 minutes for Rod, and the approval is lost if the command is killed.
- Don't pipe it. It prints a fingerprint in words: tell Rod the words, so he can compare them on his phone.
- Ask right before you need it, for the shortest time that covers the work, at most 1 hour.
- The goal is all Rod sees when deciding. State what you will do and why, truthfully, in one line with nothing secret.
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
```

For `scp`, `rsync` and similar, write the settings to a temporary file just before connecting, then pass it with `-F`:

```sh
warden ssh-config <target> > "$file"
scp -F "$file" <local> <target>:<path>
```

Never include that output in `~/.ssh/config`.

When the work is done, run `warden revoke <grant>` for the grant you created. Close any open session too, because expiry and revocation stop new logins only.

## 4. When you don't get access

| `warden request` exit code | Meaning | Do |
| --- | --- | --- |
| 2 | Rod denied it | Stop that step and ask him what to change |
| 3 | It expired unanswered | Report the step as blocked and continue with independent work. Ask again only when Rod says so |
| 6 | It was cancelled | Ask again only if you still need it |
| 1 | Error | Read the message. It may be another session's pending request |

**A denied or expired request is final for that step.** Don't reach the same machine through 1Password, another account, another host or a deployment tool instead. Rod has already been alerted, so don't run `notify` either. Retry, through 1Password or Warden, only when he says so in the chat.
