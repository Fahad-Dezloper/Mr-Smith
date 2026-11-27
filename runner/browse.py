"""The only tool a test agent gets: drive its own browser tab.

Accessibility-tree harness (like Claude Code + Playwright MCP):
  browse.py snapshot
  browse.py click <ref>            e.g. click e12
  browse.py type <ref> <text...>
  browse.py select <ref> <option label...>

Screenshot harness (like computer-use agents: Operator, ChatGPT agent, Gemini):
  browse.py screenshot             saves a PNG and prints its path (open it with Read)
  browse.py click <x> <y>          pixel coordinates in that screenshot
  browse.py type <text...>         types into the focused element
  browse.py key <Key>              Enter, Tab, Escape, ArrowDown, ...
  browse.py scroll <dy>            positive = down

The session comes from the AGENT_SESSION env var set by the runner, so an
agent can only touch its own tab.
"""
import json
import os
import socket
import sys


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    msg = {"session": os.environ.get("AGENT_SESSION", ""), "cmd": sys.argv[1], "args": sys.argv[2:]}
    port = int(os.environ.get("AGENT_BROWSE_PORT", "47111"))
    with socket.create_connection(("127.0.0.1", port), timeout=60) as s:
        s.sendall((json.dumps(msg) + "\n").encode())
        data = b""
        while chunk := s.recv(65536):
            data += chunk
    print(data.decode())


if __name__ == "__main__":
    main()
