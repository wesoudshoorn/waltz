#!/usr/bin/env bash
# One-time import of the clean source ZIP or local main branch.
set -euo pipefail
cd "$(dirname "$0")/.."

owner=wesoudshoorn
repo="$owner/waltz-work"
url="https://github.com/$repo.git"
export GH_HOST=github.com GH_PROMPT_DISABLED=1 GIT_TERMINAL_PROMPT=0

fail() { printf '%s\n' "$*" >&2; exit 1; }
for program in git gh; do
  command -v "$program" >/dev/null || fail "Install $program first."
done
gh auth status --hostname github.com >/dev/null 2>&1 ||
  fail 'Sign in with gh auth login --hostname github.com --scopes workflow, then rerun this script.'
[[ "$(gh api user --jq .login)" == "$owner" ]] ||
  fail "Switch accounts with gh auth switch --hostname github.com --user $owner."

[[ -f dist/index.html && -f wrangler.jsonc && -f .github/workflows/check.yml ]] ||
  fail 'Extract the whole project, including hidden files, before publishing.'
[[ -z "${GIT_DIR:-}${GIT_WORK_TREE:-}${GIT_INDEX_FILE:-}" ]] ||
  fail 'Run from a normal shell without Git directory or index overrides.'

if [[ ! -e .git ]]; then
  if git rev-parse --show-toplevel >/dev/null 2>&1; then
    fail 'Extract the project outside any other repository.'
  fi
  git init -b main
fi
[[ "$(git rev-parse --show-toplevel)" == "$(pwd -P)" ]] || fail 'Unexpected Git root.'
[[ "$(git symbolic-ref --short HEAD)" == main ]] || fail 'Switch to the local main branch first.'

if ! git remote | grep -qx origin; then
  git remote add origin "$url"
fi
[[ "$(git remote get-url --all origin)" == "$url" &&
   "$(git remote get-url --push --all origin)" == "$url" ]] ||
  fail 'The fetch or push URL for origin points elsewhere. No changes were pushed.'

if ! git rev-parse --quiet --verify HEAD >/dev/null; then
  [[ -z "$(git for-each-ref)" && -z "$(git ls-files)" ]] ||
    fail 'Expected an empty repository or a committed main branch.'
  git add -- .github README.md development-display development-v07 dist posters.cjs scripts typeproof.py wrangler.jsonc
  if [[ -f .gitignore ]]; then git add -- .gitignore; fi
  git -c user.name="$owner" -c user.email="$owner@users.noreply.github.com" \
    commit -q -m 'Import Waltz Works site, typeface and film'
fi
[[ -z "$(git status --porcelain)" ]] || fail 'Commit or set aside local changes first.'

# Only create on a confirmed 404. A private, empty repo can be reused after an interrupted upload.
visibility() { gh api "repos/$repo" --jq 'select(.private == true) | .full_name'; }
if ! target=$(visibility 2>&1); then
  [[ "$target" == *'(HTTP 404)'* ]] || fail 'Could not verify access to the destination on GitHub.'
  gh repo create "$repo" --private
  target=$(visibility)
fi
[[ "$target" == "$repo" ]] || fail "Expected a private repository named $repo."

# Use the same signed-in gh account without modifying global Git settings.
github_git() {
  git -c credential.helper= -c 'credential.helper=!gh auth git-credential' \
      -c push.followTags=false -c remote.origin.mirror=false "$@"
}
refs=$(github_git ls-remote origin)
[[ -z "$refs" ]] || fail "The remote already contains refs. No changes were pushed."
github_git push --set-upstream origin refs/heads/main:refs/heads/main
printf 'Published https://github.com/%s\n' "$repo"
