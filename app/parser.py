from __future__ import annotations

from typing import Any

from app.media import extract_dash_urls


def get_timeline_edges(response_data: dict[str, Any]) -> list[dict[str, Any]]:
    connection = (
        response_data.get("data", {})
        .get("xdt_api__v1__feed__user_timeline_graphql_connection", {})
    )
    edges = connection.get("edges", [])
    return edges if isinstance(edges, list) else []


def normalize_post(node: dict[str, Any]) -> dict[str, Any]:
    caption = node.get("caption")
    media_items = node.get("carousel_media") or [node]

    return {
        "id": node.get("id"),
        "code": node.get("code"),
        "shortcode_url": (
            f"https://www.instagram.com/p/{node.get('code')}/"
            if node.get("code")
            else None
        ),
        "caption": caption.get("text", "") if isinstance(caption, dict) else "",
        "taken_at": node.get("taken_at"),
        "like_count": node.get("like_count"),
        "comment_count": node.get("comment_count"),
        "media": [normalize_media_item(item) for item in media_items],
    }


def normalize_media_item(item: dict[str, Any]) -> dict[str, Any]:
    image_url = (
        item.get("image_versions2", {})
        .get("candidates", [{}])[0]
        .get("url")
    )

    if item.get("video_versions"):
        return {
            "type": "video",
            "thumbnail_url": image_url,
            "video_urls": {
                f"{video.get('height')}p": video.get("url")
                for video in item.get("video_versions", [])
                if video.get("url")
            },
            "audio_url": None,
        }

    if item.get("video_dash_manifest"):
        dash_data = extract_dash_urls(item["video_dash_manifest"])
        return {
            "type": "video",
            "thumbnail_url": image_url,
            **dash_data,
        }

    return {
        "type": "image",
        "image_url": image_url,
    }


def normalize_profile_response(username: str, response_data: dict[str, Any]) -> dict[str, Any]:
    posts = []
    for edge in get_timeline_edges(response_data):
        node = edge.get("node")
        if isinstance(node, dict):
            posts.append(normalize_post(node))

    return {
        "username": username,
        "posts": posts,
        "post_count": len(posts),
    }

