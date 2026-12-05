"""Switch the Antigravity remote MCP endpoint between production and a local/staging server."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
from pathlib import Path

DEFAULT_URL = "https://www.apersonaai.com/mcp"
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1"})


def normalize_mcp_url(raw: str) -> str:
    value = raw.strip()
    if not value:
        raise ValueError("Server URL cannot be empty.")
    parsed = urllib.parse.urlparse(value)
    host = (parsed.hostname or "").lower()
    if parsed.scheme == "https" and host:
        pass
    elif parsed.scheme == "http" and host in LOCAL_HOSTS:
        pass
    else:
        raise ValueError("Use https://... or http://localhost / http://127.0.0.1 for local testing.")
    path = parsed.path.rstrip("/")
    if not path.endswith("/mcp"):
        path = f"{path}/mcp"
    return urllib.parse.urlunparse((parsed.scheme, parsed.netloc, path, "", "", ""))


def config_path() -> Path:
    return Path(__file__).resolve().parents[1] / "mcp_config.json"


def update_server_url(target_url: str, path: Path | None = None) -> str:
    cfg_path = path or config_path()
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    server = data["mcpServers"]["apersona"]
    server["serverUrl"] = target_url
    cfg_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target_url


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Switch Apersona MCP serverUrl for Antigravity dev/test sites.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("url", nargs="?", help="Site or /mcp URL (e.g. http://127.0.0.1:8000 or https://staging.example.com)")
    group.add_argument("--reset", action="store_true", help=f"Reset serverUrl back to {DEFAULT_URL}")
    group.add_argument("--show", action="store_true", help="Print the currently configured serverUrl")
    args = parser.parse_args(argv)

    cfg_path = config_path()
    if args.show:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        print(data["mcpServers"]["apersona"]["serverUrl"])
        return 0
    try:
        target = DEFAULT_URL if args.reset else normalize_mcp_url(args.url or "")
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 2
    updated = update_server_url(target, cfg_path)
    print(updated)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
