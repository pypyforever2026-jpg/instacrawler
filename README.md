# Instagram Profile Data Crawler

A small, clean Python starter project for collecting recent Instagram profile post metadata from Instagram web endpoints.

This repository is intentionally safe to publish:

- No session IDs, cookies, browser profiles, proxy credentials, or personal account names are committed.
- Account targets are empty by default.
- Scheduling and repeated request policies are not included.
- Runtime secrets are provided by the developer through environment variables.

## What It Does

The crawler reads Instagram usernames, requests recent profile posts, normalizes the response, and saves JSON output locally.

It can capture fields such as:

- Post ID and shortcode
- Caption text
- Post timestamp
- Like and comment counts when available
- Image URLs
- Video URLs when available

## Project Structure

```text
.
├── app/
│   ├── config.py
│   ├── instagram_client.py
│   ├── main.py
│   ├── media.py
│   ├── parser.py
│   └── storage.py
├── accounts.txt
├── accounts.example.txt
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Setup

Use Python 3.10 or newer.

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your local environment file:

```bash
copy .env.example .env
```

Fill in your own values in `.env` if authenticated requests are required:

```env
IG_SESSION_ID=
IG_CSRF_TOKEN=
IG_DS_USER_ID=
IG_COOKIES_JSON={}
IG_DOC_ID=
IG_USER_AGENT=
```

Never commit `.env`.

## Add Accounts

Add one username per line to `accounts.txt`:

```text
instagram
```

The committed `accounts.txt` is empty on purpose. Each developer should add their own targets locally.

You can also pass accounts from the command line:

```bash
python -m app.main --account instagram --account creators
```

## Usage

Run the crawler:

```bash
python -m app.main
```

Request a custom number of recent posts:

```bash
python -m app.main --account instagram --count 6
```

Save raw Instagram responses as well:

```bash
python -m app.main --account instagram --save-raw
```

Output files are written to `output/` by default.

## Notes

Instagram web endpoints can change without notice. If the crawler cannot discover the GraphQL document ID automatically, set `IG_DOC_ID` in `.env`.

Use this project responsibly and respect Instagram's terms, rate limits, and privacy expectations.
# instacrawler
