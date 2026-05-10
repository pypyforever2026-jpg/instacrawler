from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/123.0.0.0 Safari/537.36"
)


def load_env_file(path: Path) -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def read_accounts(path: Path) -> list[str]:
    if not path.exists():
        return []

    accounts = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        username = raw_line.strip().lstrip("@")
        if username and not username.startswith("#"):
            accounts.append(username)
    return accounts


def parse_cookie_json(value: str) -> dict[str, str]:
    if not value:
        return {}

    try:
        data = json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError("IG_COOKIES_JSON must be a valid JSON object.") from exc

    if not isinstance(data, dict):
        raise ValueError("IG_COOKIES_JSON must be a JSON object.")

    return {str(key): str(item) for key, item in data.items() if item is not None}


@dataclass(frozen=True)
class InstagramConfig:
    session_id: str | None = None
    csrf_token: str | None = None
    ds_user_id: str | None = None
    extra_cookies: dict[str, str] = field(default_factory=dict)
    doc_id: str | None = None
    user_agent: str = DEFAULT_USER_AGENT
    timeout: int = 30
    max_retries: int = 3

    @classmethod
    def from_env(cls) -> "InstagramConfig":
        load_env_file(Path(".env"))

        return cls(
            session_id=os.getenv("IG_SESSION_ID") or None,
            csrf_token=os.getenv("IG_CSRF_TOKEN") or None,
            ds_user_id=os.getenv("IG_DS_USER_ID") or None,
            extra_cookies=parse_cookie_json(os.getenv("IG_COOKIES_JSON", "{}")),
            doc_id=os.getenv("IG_DOC_ID") or None,
            user_agent=os.getenv("IG_USER_AGENT") or DEFAULT_USER_AGENT,
        )

