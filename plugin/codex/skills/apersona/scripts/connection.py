"""Local diagnostic only. Never send a task, return configuration or initiate login."""

import json
import subprocess


def check():
    try:
        result = subprocess.run(
            ["codex", "mcp", "list", "--json"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=8,
        )
        servers = json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return "unknown"
    if not isinstance(servers, list) or not all(isinstance(s, dict) for s in servers):
        return "unknown"
    matches = [s for s in servers if s.get("name") == "apersona"]
    if not matches:
        return "not_listed"
    if len(matches) != 1:
        return "unknown"
    server = matches[0]
    if server.get("enabled") is False:
        return "disabled"
    transport = server.get("transport")
    if server.get("enabled") is not True or not isinstance(transport, dict):
        return "unknown"
    if transport.get("type") != "streamable_http" or transport.get("url") != "https://www.apersonaai.com/mcp":
        return "unknown"
    return (
        {"o_auth": "cli_oauth", "not_logged_in": "cli_signed_out"}.get(server.get("auth_status"), "unknown")
        if isinstance(server.get("auth_status"), str)
        else "unknown"
    )


if __name__ == "__main__":
    print(check())
