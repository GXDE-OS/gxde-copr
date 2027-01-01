#!/usr/bin/env sh
# Copyright (C) 2026 CharOfString <root@charofstring.cc>
# SPDX-License-Identifier: GPL-3.0-or-later
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
# -----------------------------------------------------------------------------
# Initialize copied .husky hooks, git push config and the `git fpa` / `git ats`
# aliases for the current repository.

set -eu

_log() {
  level="$1"
  color="$2"
  fd="$3"
  component="$4"
  shift 4

  use_color=0
  if [ -z "${NO_COLOR:-}" ]; then
    if [ "${FORCE_COLOR:-0}" = "1" ] || { [ "$fd" = "1" ] && [ -t 1 ]; } || { [ "$fd" = "2" ] && [ -t 2 ]; }; then
      use_color=1
    fi
  fi

  if [ "$use_color" = "1" ]; then
    if [ "$level" = "OK" ]; then
      tag=$(printf ' \033[%sm%s\033[0m ' "$color" "$level")
    else
      tag=$(printf '\033[%sm%s\033[0m' "$color" "$level")
    fi
  else
    if [ "$level" = "OK" ]; then
      tag=" OK "
    else
      tag="$level"
    fi
  fi

  if [ "$fd" = "2" ]; then
    printf '[%s] %s: %s\n' "$tag" "$component" "$*" >&2
  else
    printf '[%s] %s: %s\n' "$tag" "$component" "$*"
  fi
}

log_info()  { _log "INFO"  "1;34" 1 "$@"; }
log_ok()    { _log "OK"    "1;32" 1 "$@"; }
log_warn()  { _log "WARN"  "1;33" 2 "$@"; }
log_error() { _log "ERROR" "1;31" 2 "$@"; }

if ! repo_root=$(git rev-parse --show-toplevel 2>/dev/null); then
  log_error HuskySetup "Current directory is not inside a Git repository"
  exit 1
fi

husky_dir="${repo_root}/.husky"
if [ ! -d "$husky_dir" ]; then
  log_error HuskySetup "Directory '${husky_dir}' not found"
  exit 1
fi

if [ -d "${husky_dir}/_" ] && [ -f "${husky_dir}/_/h" ]; then
  hooks_path=".husky/_"
else
  hooks_path=".husky"
  log_warn HuskySetup "'.husky/_' not found, falling back to 'core.hooksPath = .husky'"
fi

log_info HuskySetup "Ensuring hook scripts are executable..."
for f in "${husky_dir}"/*; do
  [ -f "$f" ] && chmod +x "$f"
done
if [ "$hooks_path" = ".husky/_" ]; then
  for f in "${husky_dir}/_"/*; do
    [ -f "$f" ] || continue
    case "$(basename "$f")" in
      .gitignore|husky.sh) continue ;;
    esac
    chmod +x "$f"
  done
fi

git -C "$repo_root" config core.hooksPath "$hooks_path"
log_ok HuskySetup "Set 'core.hooksPath = ${hooks_path}'"

git -C "$repo_root" config push.autoSetupRemote true
log_ok HuskySetup "Set 'push.autoSetupRemote = true'"

git -C "$repo_root" config alias.fpa '!.husky/fpa'
log_ok HuskySetup "Registered 'git fpa' (force-push with lease to all remotes)"

git -C "$repo_root" config alias.ats '!.husky/ats'
log_ok HuskySetup "Registered 'git ats' (add a tag and push it with the branch to all remotes)"

log_ok HuskySetup "Husky setup complete"
