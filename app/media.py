from __future__ import annotations

import html
import re
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse


def decode_dash_manifest(value: str) -> str:
    return html.unescape(value.replace("\\u003c", "<").replace("\\u003e", ">")).strip()


def clean_media_url(url: str) -> str:
    parsed = urlparse(url)
    query = [
        (key, value)
        for key, value in parse_qsl(parsed.query, keep_blank_values=True)
        if key not in {"bytestart", "byteend"}
    ]
    cleaned_query = urlencode(query, doseq=True)
    return urlunparse(
        (
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            cleaned_query,
            parsed.fragment,
        )
    )


def extract_dash_urls(video_dash_manifest: str) -> dict[str, object]:
    xml_text = decode_dash_manifest(video_dash_manifest)
    base_urls = re.findall(r"<BaseURL>(.*?)</BaseURL>", xml_text, flags=re.DOTALL | re.IGNORECASE)

    video_urls: list[str] = []
    audio_urls: list[str] = []

    for url in base_urls:
        cleaned_url = clean_media_url(url)
        if "/v/t16/" in cleaned_url or "strext=1" in cleaned_url:
            audio_urls.append(cleaned_url)
        else:
            video_urls.append(cleaned_url)

    videos = {}
    for index, url in enumerate(video_urls):
        videos[f"source_{index + 1}"] = url

    return {
        "video_urls": videos,
        "audio_url": audio_urls[0] if audio_urls else None,
    }

