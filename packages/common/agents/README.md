# Shared agent configuration

The `agents` package links `.agents/` into `~/.agents/`. `AGENTS.md` is the canonical global instruction file. Claude Code reads the same instructions through `packages/common/claude/.claude/CLAUDE.md`.

Codex and Pi read it through links too: `packages/common/codex/.codex/AGENTS.md` and `packages/common/pi/.pi/agent/AGENTS.md`. OMP loads `~/.agents/AGENTS.md` by itself, so a link would load the rules twice. OpenCode is not linked: by its docs it falls back to `~/.claude/CLAUDE.md`. lerd writes through these links; see the lerd check in `docs/op-approval.md`.

Shared skills live in `.agents/skills/`. The dedicated Codex and Claude packages expose them as whole-directory symlinks. Codex requires this layout because it ignores a symlinked `SKILL.md` file inside a real skill directory. Grok reads the canonical directories through `[skills].paths` in `packages/common/grok/.grok/config.toml`.

Skills that invoke the Claude Code CLI, including `claude-reviewer`, `delegate-to-claude`, and workflows built on them, are `.agents`-only, as is `codex-delegation-policy` (its Claude counterpart is `claude-delegation-policy` in the Claude package). Never link them into `.claude/skills/`: Claude Code would discover skills that delegate back to itself. Their shared wrapper library lives in `.agents/lib/`, outside the skill discovery directory.

This maintainer file is excluded through `.stow-local-ignore`.

## Persona panel

The `persona-panel` skill (`.agents/skills/persona-panel/`) was extended on the branch `persona-panel-expansion`, merged to `main` in pull request 3. What is built, what is not built and what is not tested is under "Implementation status" in `docs/specs/persona-panel-expansion.md`. Interview studies, a third study type, debrief interviews with finished review and usability runs, and the HTML report kit for the visual summary page that ends every study are built on the branch `persona-panel-interviews`: what is verified, what is tested on fake CLIs only and what is left is under "Implementation status" in `docs/specs/persona-panel-interviews.md`. Its tests are in `tests/test_persona_panel.py`.

## 1Password approval alerts

`op-approval-blocked` and its library `.agents/lib/op-approval/` run on Omarchy and macOS. The library's per-OS parts are in `.agents/lib/op-approval/platform/`, and the watchers that share it live in `packages/{common,omarchy,macos}/op-approval-watcher`. See `docs/op-approval.md`.

## Warden

`warden-access` tells agents how to ask for SSH access through Warden after a 1Password approval was missed, and how to add something new to it. `op-approval-blocked` sends them there. Warden itself is set up by `packages/{common,omarchy,macos}/warden`. See `docs/warden.md`.

## Video production

`video-production` is self-contained: it needs no other skill. It reads keys and preferences from `~/.config/video-production/config.env`, which is per machine and not in this repository. The HyperFrames and Remotion agent docs are not vendored here, because they are large, change weekly and the Remotion set has no redistribution licence. `scripts/engines.py install` fetches them into `~/.local/share/video-production/engines` on each machine. Its key-handling tests are in `tests/test_video_production_keys.py`.

## Third-party skills

Do not copy third-party skills manually. Import them from this package directory with the `skills` CLI so `skills-lock.json` records the upstream source:

```sh
cd packages/common/agents
npx skills add <source> --skill <name> --agent codex --yes
```

Update a tracked skill from the same directory:

```sh
npx skills update <name> --project --yes
```

Shared-agent installs belong in `.agents/skills/`. Remove agent-specific directories generated inside this package. Add links through the existing dedicated packages instead, such as `packages/common/claude/.claude/skills/` for Claude Code.

`test-audit` is imported from OpenClaw. Its validation and PR commands in `SKILL.md` and default-branch references in `CAMPAIGN.md` are adapted to work across repositories; reapply those local changes after `npx skills update test-audit --project --yes`.

## Herdr

The Herdr binary manages its skill and integration hooks. They remain untracked because updates rewrite them.

Install or refresh them from the repository root:

```sh
herdr integration
mkdir -p packages/common/agents/.agents/skills/herdr
herdr --skill > packages/common/agents/.agents/skills/herdr/SKILL.md
ln -sfn ../../../agents/.agents/skills/herdr packages/common/claude/.claude/skills/herdr
./scripts/apply-dotfiles
```

Repeat the `herdr --skill` command after `herdr update`. See <https://herdr.dev/docs/agent-skill/>.
