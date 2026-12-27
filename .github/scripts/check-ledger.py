import datetime
import glob
import sys

import yaml


def check():
    today = datetime.date.today()
    failures = []
    for path in sorted(
        glob.glob(".exceptions/*.yaml") + glob.glob(".exceptions/*.yml")
    ):
        try:
            with open(path, encoding="utf-8") as stream:
                entry = yaml.safe_load(stream) or {}
        except yaml.YAMLError as err:
            detail = str(err).splitlines()[0] if str(err) else "unparseable YAML"
            print(f"{path}: yaml: fix the YAML syntax so the entry parses ({detail})")
            failures.append(path)
            continue
        if not isinstance(entry, dict):
            print(
                f"{path}: entry: use a YAML mapping of the fields documented "
                f"in .exceptions/README.md"
            )
            failures.append(path)
            continue

        status = entry.get("status")
        expires = entry.get("expires")
        if expires is not None and not isinstance(expires, str):
            print(
                f'{path}: expires: quote the date as an ISO-8601 "YYYY-MM-DD" '
                f"string (YAML parsed it as {type(expires).__name__})"
            )
            failures.append(path)
            continue

        # Only an approved, unexpired entry waives a gate. Revoked and expired-status
        # entries are recorded history: they never waive and never fail on their own.
        if status == "approved" and expires:
            try:
                expiry = datetime.date.fromisoformat(expires)
            except ValueError:
                print(
                    f'{path}: expires: use a valid ISO-8601 date "YYYY-MM-DD", '
                    f"found {expires!r}"
                )
                failures.append(path)
                continue
            if expiry < today:
                print(
                    f"{path}: approved exception expired on {expires}; gate "
                    f"blocks again; fix the deviation or record a replacement "
                    f"entry for maintainer approval"
                )
                failures.append(path)

    if failures:
        print(
            f"{len(failures)} ledger finding(s); see .exceptions/README.md "
            f"for the required format"
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(check())
