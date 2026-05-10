from __future__ import annotations

import argparse
from pathlib import Path

from app.config import InstagramConfig, read_accounts
from app.instagram_client import InstagramClient
from app.parser import normalize_profile_response
from app.storage import save_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch public profile post data from Instagram web endpoints."
    )
    parser.add_argument(
        "--accounts-file",
        default="accounts.txt",
        help="Path to a text file with one Instagram username per line.",
    )
    parser.add_argument(
        "--account",
        action="append",
        default=[],
        help="Instagram username to fetch. Can be passed multiple times.",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=12,
        help="Number of recent posts to request per profile.",
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Directory where JSON files will be written.",
    )
    parser.add_argument(
        "--save-raw",
        action="store_true",
        help="Also save the raw GraphQL response.",
    )
    return parser


def collect_accounts(args: argparse.Namespace) -> list[str]:
    accounts = read_accounts(Path(args.accounts_file))
    accounts.extend(username.strip().lstrip("@") for username in args.account)
    return sorted({username for username in accounts if username})


def run() -> int:
    args = build_parser().parse_args()
    accounts = collect_accounts(args)

    if not accounts:
        print("No accounts were provided. Add usernames to accounts.txt or use --account.")
        return 1

    client = InstagramClient(InstagramConfig.from_env())
    output_dir = Path(args.output_dir)

    for username in accounts:
        print(f"Fetching @{username}...")
        raw_data = client.fetch_profile_posts(username, count=args.count)
        normalized_data = normalize_profile_response(username, raw_data)

        save_json(output_dir / f"{username}.json", normalized_data)
        if args.save_raw:
            save_json(output_dir / "raw" / f"{username}.json", raw_data)

        print(f"Saved {normalized_data['post_count']} posts for @{username}.")

    return 0


if __name__ == "__main__":
    raise SystemExit(run())

