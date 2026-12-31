# Agent Browser Chrome for Testing profile
# export AGENT_BROWSER_PROFILE="$HOME/.agent-browser/profiles/dev"

# Laravel Cloud CLI (composer global bin)
export PATH="$HOME/.composer/vendor/bin:$PATH"

# Commands installed by these dotfiles and by warden-setup. Set here so the
# non-interactive shells that coding agents use find them too.
case ":$PATH:" in
  *":$HOME/.local/bin:"*) ;;
  *) export PATH="$HOME/.local/bin:$PATH" ;;
esac
