#!/usr/bin/env bash
# Compatible with bash and zsh. Source it to configure the current agent shell:
#   source scripts/agent-git-setup.sh
# Then commit and publish as the GitHub App identity:
#   git commit -m "type(scope): summary"
#   agent_push
#   agent_pr --title "type(scope): summary" --body "..."

_AGENT_RETURN="exit"
if [ -n "${ZSH_EVAL_CONTEXT:-}" ]; then
  case "$ZSH_EVAL_CONTEXT" in *:file*) _AGENT_RETURN="return" ;; esac
elif (return 0 2>/dev/null); then
  _AGENT_RETURN="return"
fi

_agent_fail() {
  printf 'ERROR: %s\n' "$1" >&2
  return 1
}

if ! _agent_root="$(git rev-parse --show-toplevel 2>/dev/null)"; then
  _agent_fail "Not inside a git repository."
  $_AGENT_RETURN 1
fi

if [ -n "${BASH_SOURCE:-}" ]; then
  _agent_source="${BASH_SOURCE[0]}"
elif [ -n "${ZSH_VERSION:-}" ]; then
  eval '_agent_source="${(%):-%x}"'
else
  _agent_source="$0"
fi

case "$_agent_source" in
  /*) ;;
  *) _agent_source="$PWD/$_agent_source" ;;
esac

if [ -L "$_agent_source" ]; then
  _agent_resolved="$(readlink -f "$_agent_source" 2>/dev/null || true)"
  if [ -n "$_agent_resolved" ]; then
    _agent_source="$_agent_resolved"
  fi
fi

_agent_script_dir="$(cd "$(dirname "$_agent_source")" 2>/dev/null && pwd)"

if [ -f "$_agent_script_dir/gh_token.py" ]; then
  _agent_token_helper="$_agent_script_dir/gh_token.py"
elif [ -f "$_agent_root/scripts/gh_token.py" ]; then
  _agent_token_helper="$_agent_root/scripts/gh_token.py"
else
  _agent_fail "gh_token.py helper not found next to this script or under scripts/."
  $_AGENT_RETURN 1
fi

_agent_env_file="${AGENT_ENV_FILE:-}"
if [ -z "$_agent_env_file" ]; then
  _agent_common_dir="$(git rev-parse --git-common-dir 2>/dev/null || true)"
  if [ -n "$_agent_common_dir" ]; then
    case "$_agent_common_dir" in
      /*) ;;
      *) _agent_common_dir="$PWD/$_agent_common_dir" ;;
    esac
    _agent_main_root="$(cd "$_agent_common_dir/.." 2>/dev/null && pwd -P)"
    if [ -n "$_agent_main_root" ] && [ -f "$_agent_main_root/.env" ]; then
      _agent_env_file="$_agent_main_root/.env"
    fi
  fi
  if [ -z "$_agent_env_file" ] && [ -f "$_agent_root/.env" ]; then
    _agent_env_file="$_agent_root/.env"
  fi
fi

if [ -n "$_agent_env_file" ] && [ -f "$_agent_env_file" ]; then
  while IFS= read -r _agent_line || [ -n "$_agent_line" ]; do
    case "$_agent_line" in
      ""|\#*) continue ;;
    esac
    _agent_line="${_agent_line#export }"
    _agent_key="${_agent_line%%=*}"
    case "$_agent_key" in
      GH_APP_ID|GH_INSTALLATION_ID|GH_APP_PEM_PATH|GH_APP_SLUG) ;;
      *) continue ;;
    esac
    eval "_agent_present=\${${_agent_key}+set}"
    [ -n "$_agent_present" ] && continue
    _agent_value="${_agent_line#*=}"
    case "$_agent_value" in
      \"*\") _agent_value="${_agent_value#\"}"; _agent_value="${_agent_value%\"}" ;;
      \'*\') _agent_value="${_agent_value#\'}"; _agent_value="${_agent_value%\'}" ;;
    esac
    export "${_agent_key}=${_agent_value}"
  done < "$_agent_env_file"
fi

for _agent_var in GH_APP_ID GH_INSTALLATION_ID GH_APP_PEM_PATH GH_APP_SLUG; do
  eval "_agent_value=\${${_agent_var}:-}"
  if [ -z "$_agent_value" ]; then
    _agent_fail "Set ${_agent_var} in the environment or ${_agent_env_file:-.env}."
    $_AGENT_RETURN 1
  fi
done

case "$GH_APP_PEM_PATH" in
  "~/"*) _agent_pem="$HOME/${GH_APP_PEM_PATH#\~/}" ;;
  *) _agent_pem="$GH_APP_PEM_PATH" ;;
esac

if [ ! -f "$_agent_pem" ]; then
  _agent_fail "PEM file not found at $GH_APP_PEM_PATH"
  $_AGENT_RETURN 1
fi

export GH_APP_PEM_PATH="$_agent_pem"
chmod 600 "$GH_APP_PEM_PATH" 2>/dev/null || true

if ! command -v uv >/dev/null 2>&1; then
  _agent_fail "uv is required to mint the GitHub App token."
  $_AGENT_RETURN 1
fi

if ! _agent_bot_token="$(
  cd "$_agent_root" &&
    uv run --quiet --no-project \
      --with pyjwt --with cryptography --with requests --with python-dotenv \
      python "$_agent_token_helper"
)"; then
  _agent_fail "Failed to mint GitHub App installation token."
  $_AGENT_RETURN 1
fi

case "$_agent_bot_token" in
  ghs_*) ;;
  *)
    _agent_fail "Unexpected token format returned."
    $_AGENT_RETURN 1
    ;;
esac

export GH_TOKEN="$_agent_bot_token"
export GIT_AUTHOR_NAME="${GH_APP_SLUG}[bot]"
export GIT_AUTHOR_EMAIL="${GH_APP_ID}+${GH_APP_SLUG}[bot]@users.noreply.github.com"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME"
export GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"

git config --local user.name "$GIT_AUTHOR_NAME"
git config --local user.email "$GIT_AUTHOR_EMAIL"

_agent_origin_url="$(git remote get-url origin 2>/dev/null || true)"
if [ -n "$_agent_origin_url" ]; then
  AGENT_REPO_PATH="$(printf '%s' "$_agent_origin_url" | sed -E 's#^(git@github\.com:|ssh://git@github\.com/|https://github\.com/)##; s#\.git$##')"
  export AGENT_REPO_PATH
fi

agent_push() {
  local branch
  branch="${1:-$(git branch --show-current)}"
  if [ -z "$branch" ]; then
    printf 'ERROR: Detached HEAD or empty branch name.\n' >&2
    return 1
  fi
  case "$branch" in
    main|master)
      printf 'ERROR: Refusing to push directly to trunk (%s); VCS-17 forbids it.\n' "$branch" >&2
      return 1
      ;;
  esac
  if [ -z "${AGENT_REPO_PATH:-}" ]; then
    printf 'ERROR: Could not determine owner/repo from origin remote.\n' >&2
    return 1
  fi
  git push "https://x-access-token:${GH_TOKEN}@github.com/${AGENT_REPO_PATH}.git" "HEAD:${branch}"
}

agent_pr() {
  local branch
  branch="$(git branch --show-current)"
  if [ -z "$branch" ]; then
    printf 'ERROR: Detached HEAD or empty branch name.\n' >&2
    return 1
  fi
  GH_TOKEN="$GH_TOKEN" gh pr create --head "$branch" "$@"
}

printf 'Agent git identity ready: %s\n' "$GIT_AUTHOR_NAME"
printf '  Token active (GH_TOKEN=ghs_***), repo=%s\n' "${AGENT_REPO_PATH:-unknown}"
printf '  Use: git commit ... && agent_push && agent_pr --title "..." --body "..."\n'

unset _AGENT_RETURN _agent_root _agent_source _agent_resolved _agent_script_dir
unset _agent_token_helper _agent_env_file _agent_common_dir _agent_main_root
unset _agent_line _agent_key _agent_present _agent_value _agent_var _agent_pem
unset _agent_bot_token _agent_origin_url
unset -f _agent_fail
