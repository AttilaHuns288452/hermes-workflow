#!/usr/bin/env bash
# Read-only profile parity sweep for this Hermes install.
# Prints one key=value line per check; writes nothing.
# Usage: bash profile_parity_sweep.sh [HERMES_HOME]
set -uo pipefail
H="${1:-${HERMES_HOME:-$HOME/.hermes}}"

count_list() {
  python3 -c 'import json,sys
d=json.load(sys.stdin)
print(len(d) if isinstance(d,list) else 1 if d else 0)' 2>/dev/null || echo '?'
}

root_mode="$(env -u HERMES_HOME hermes config get approvals.mode --json 2>/dev/null | tr -d '"')"
root_deny="$(env -u HERMES_HOME hermes config get approvals.deny --json 2>/dev/null | count_list)"
printf 'root approvals_mode=%s approvals_deny=%s\n' "$root_mode" "$root_deny"

for d in "$H"/profiles/*/; do
  [ -d "$d" ] || continue
  p="$(basename "$d")"
  mode="$(HERMES_HOME="${d%/}" hermes config get approvals.mode --json 2>/dev/null | tr -d '"')"
  deny="$(HERMES_HOME="${d%/}" hermes config get approvals.deny --json 2>/dev/null | count_list)"
  trust="$(grep -c 'trust:' "${d}config.yaml" 2>/dev/null || true)"
  printf 'profile %s approvals_mode=%s approvals_deny=%s mcp_trust_keys=%s\n' "$p" "${mode:-?}" "${deny:-?}" "${trust:-0}"

done

invalid_skill_copies="$(grep -rl 'requires_toolsets: \[terminal, files\]' "$H"/profiles/*/skills --include=SKILL.md 2>/dev/null | wc -l)"
printf 'invalid_research_skill_copies=%s\n' "$invalid_skill_copies"

soul_world_writable="$(find "$H" -maxdepth 3 -name SOUL.md -printf '%m\n' 2>/dev/null | grep -c '^777$' || true)"
printf 'soul_world_writable=%s\n' "$soul_world_writable"
