#!/usr/bin/env bash
# Local equivalent of the exception-ledger gate: schema-validate entries when any
# exist (ajv-cli parses the YAML directly), then always apply the expiry rules.
set -u
shopt -s nullglob

entries=(.exceptions/*.yaml .exceptions/*.yml)
rc=0

if [ "${#entries[@]}" -gt 0 ]; then
  ajv_args=(validate --spec=draft2020 --strict=false -s .github/schemas/exception-ledger.schema.json -c ajv-formats)
  for entry in "${entries[@]}"; do
    ajv_args+=(-d "$entry")
  done
  npx --no-install ajv-cli "${ajv_args[@]}" || rc=1
else
  printf '.exceptions: no exception entries; schema validation skipped\n'
fi

python3 .github/scripts/check-ledger.py || rc=1
exit "$rc"
