from __future__ import annotations

import json
import re
import time
from typing import Any

import requests

from app.config import InstagramConfig


class InstagramRequestError(RuntimeError):
    pass


class InstagramClient:
    graphql_url = "https://www.instagram.com/graphql/query"
    profile_url = "https://www.instagram.com/{username}/"

    def __init__(self, config: InstagramConfig):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update(self._base_headers())
        self._apply_config_cookies()

    def fetch_profile_posts(self, username: str, count: int = 12) -> dict[str, Any]:
        tokens = self._load_dynamic_tokens(username)

        headers = {
            "accept": "*/*",
            "content-type": "application/x-www-form-urlencoded",
            "origin": "https://www.instagram.com",
            "referer": self.profile_url.format(username=username),
            "x-csrftoken": tokens.get("csrftoken") or "",
            "x-fb-lsd": tokens.get("x-fb-lsd") or "",
            "x-ig-app-id": "936619743392459",
            "x-root-field-name": "xdt_api__v1__feed__user_timeline_graphql_connection",
        }

        payload = {
            "lsd": tokens.get("x-fb-lsd") or "",
            "fb_api_req_friendly_name": "PolarisProfilePostsQuery",
            "variables": json.dumps(
                {
                    "data": {
                        "count": count,
                        "include_reel_media_seen_timestamp": True,
                        "include_relationship_info": True,
                        "latest_besties_reel_media": True,
                        "latest_reel_media": True,
                    },
                    "username": username,
                    "__relay_internal__pv__PolarisIsLoggedInrelayprovider": bool(
                        self.config.session_id
                    ),
                }
            ),
            "doc_id": tokens.get("doc_id") or self.config.doc_id or "",
        }

        if not payload["doc_id"]:
            raise InstagramRequestError(
                "Could not discover a GraphQL doc_id. Set IG_DOC_ID in your .env file."
            )

        response = self._request("post", self.graphql_url, headers=headers, data=payload)
        return response.json()

    def _base_headers(self) -> dict[str, str]:
        return {
            "User-Agent": self.config.user_agent,
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://www.instagram.com/",
        }

    def _apply_config_cookies(self) -> None:
        cookies = dict(self.config.extra_cookies)

        if self.config.session_id:
            cookies["sessionid"] = self.config.session_id
        if self.config.csrf_token:
            cookies["csrftoken"] = self.config.csrf_token
        if self.config.ds_user_id:
            cookies["ds_user_id"] = self.config.ds_user_id

        for key, value in cookies.items():
            self.session.cookies.set(key, value, domain=".instagram.com")

    def _load_dynamic_tokens(self, username: str) -> dict[str, str | None]:
        response = self._request("get", self.profile_url.format(username=username))
        html = response.text

        csrf_token = self.config.csrf_token or self.session.cookies.get("csrftoken")
        lsd_match = re.search(r'"LSD",\[\],{"token":"(.*?)"}', html)
        static_script_url = self._find_static_script_url(html)
        doc_id = self.config.doc_id

        if static_script_url and not doc_id:
            doc_id = self._discover_doc_id(static_script_url)

        return {
            "csrftoken": csrf_token,
            "x-fb-lsd": lsd_match.group(1) if lsd_match else None,
            "doc_id": doc_id,
        }

    def _find_static_script_url(self, html: str) -> str | None:
        pattern = r'src="(https://static\.cdninstagram\.com/rsrc\.php[^"]*)"'
        matches = re.findall(pattern, html)
        return matches[2] if len(matches) > 2 else (matches[0] if matches else None)

    def _discover_doc_id(self, script_url: str) -> str | None:
        response = self._request("get", script_url)
        pattern = (
            r'__d\("PolarisProfilePostsQuery_instagramRelayOperation",\s*\[\],'
            r'\s*\(function\([^)]*\)\s*{\s*?[a-zA-Z_$][a-zA-Z0-9_$]*'
            r'\.exports\s*=\s*"(\d+)"'
        )
        match = re.search(pattern, response.text, re.DOTALL)
        return match.group(1) if match else None

    def _request(self, method: str, url: str, **kwargs: Any) -> requests.Response:
        last_error: Exception | None = None

        for attempt in range(1, self.config.max_retries + 1):
            try:
                response = self.session.request(
                    method,
                    url,
                    timeout=self.config.timeout,
                    **kwargs,
                )
                if response.status_code == 429:
                    time.sleep(min(60, attempt * 10))
                    continue
                response.raise_for_status()
                return response
            except requests.RequestException as exc:
                last_error = exc
                time.sleep(attempt)

        raise InstagramRequestError(f"Request failed for {url}") from last_error

