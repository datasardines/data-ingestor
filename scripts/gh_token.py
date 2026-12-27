# Running via uv required. Run with:
#
# uv run --with pyjwt --with cryptography --with requests --with python-dotenv
import os
import time
from pathlib import Path

import jwt  # ty: ignore[import-not-found]
import requests  # ty: ignore[import-not-found]
from dotenv import load_dotenv  # ty: ignore[import-not-found]

load_dotenv()

APP_ID = os.environ["GH_APP_ID"]
INSTALLATION_ID = os.environ["GH_INSTALLATION_ID"]
PEM_PATH = Path(os.environ["GH_APP_PEM_PATH"]).expanduser().resolve()

with open(PEM_PATH, "r") as f:
    private_key = f.read()

now = int(time.time())
payload = {
    "iat": now - 60,        # Backdate 60s for clock drift
    "exp": now + (9 * 60),  # Max 10 minutes
    "iss": APP_ID,
}

app_jwt = jwt.encode(payload, private_key, algorithm="RS256")

resp = requests.post(
    f"https://api.github.com/app/installations/{INSTALLATION_ID}/access_tokens",
    headers={
        "Authorization": f"Bearer {app_jwt}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    },
    timeout=15,
)
resp.raise_for_status()
print(resp.json()["token"])
