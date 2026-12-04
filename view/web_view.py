import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from dataStructers.doublylinkedlist import LinkedList
from controllers.packageManager import PackageManager
from exceptions.exceptions import PackageManagerError, InvalidCommandError


class WebView:
    def __init__(self, manager: PackageManager, host="127.0.0.1", port=8000):
        self.manager = manager
        self.host = host
        self.port = port
        self.pending = None

    def get_state(self):
        registry_data = {}
        for pkg in self.manager.registry.packages:
            deps = []
            for d in pkg.dependencies:
                deps.append(d)
            registry_data[pkg.name] = deps

        installed_data = {}
        for pkg in self.manager.list_installed():
            installed_data[pkg.name] = "direct" if pkg.is_direct else "dependency"

        history_data = []
        for cmd in self.manager.get_history():
            history_data.append(cmd)

        return {
            "registry": registry_data,
            "installed": installed_data,
            "history": history_data,
            "waiting_confirm": self.pending is not None,
        }

    def execute_command(self, raw_line: str):
        line = raw_line.strip()
        if not line:
            return {"output": "", "animation": None, "state": self.get_state()}

        if self.pending is not None:
            return self._handle_confirm(line.lower())

        parts = line.split()
        cmd = parts[0].lower()

        try:
            if cmd == "help":
                out = (
                    "Commands: install <pkg>, remove <pkg>, list, history, help"
                )
                return {"output": out, "animation": None, "state": self.get_state()}

            if cmd == "list":
                installed = self.manager.list_installed()
                if installed.is_empty():
                    out = "No packages installed."
                else:
                    lines = []
                    for pkg in installed:
                        tag = "direct" if pkg.is_direct else "dependency"
                        lines.append(f"- {pkg.name} ({tag})")
                    out = "\n".join(lines)
                return {"output": out, "animation": None, "state": self.get_state()}

            if cmd == "history":
                history = self.manager.get_history()
                if history.is_empty():
                    out = "No command history."
                else:
                    out = "\n".join(history)
                return {"output": out, "animation": None, "state": self.get_state()}

            if cmd == "install":
                if len(parts) != 2:
                    raise InvalidCommandError("Usage: install <package>")
                pkg_name = parts[1]
                requested = LinkedList[str]()
                requested.append(pkg_name)
                to_install, already = self.manager.preview_install(requested)

                self.pending = {
                    "type": "install",
                    "requested": requested,
                    "to_install": to_install,
                    "raw": line,
                }
                new_str = ", ".join(to_install) if not to_install.is_empty() else "None"
                old_str = ", ".join(already) if not already.is_empty() else "None"
                out = (
                    f"Install preview:\n"
                    f"  New: {new_str}\n"
                    f"  Already installed: {old_str}\n"
                    f"Proceed? (y/n)"
                )
                return {"output": out, "animation": None, "state": self.get_state()}

            if cmd == "remove":
                if len(parts) != 2:
                    raise InvalidCommandError("Usage: remove <package>")
                pkg_name = parts[1]
                to_remove, remaining = self.manager.preview_remove(pkg_name)

                self.pending = {
                    "type": "remove",
                    "to_remove": to_remove,
                    "raw": line,
                }
                rem_str = ", ".join(to_remove) if not to_remove.is_empty() else "None"
                stay_str = ", ".join(remaining) if not remaining.is_empty() else "None"
                out = (
                    f"Remove preview:\n"
                    f"  To remove: {rem_str}\n"
                    f"  Remaining: {stay_str}\n"
                    f"Proceed? (y/n)"
                )
                return {"output": out, "animation": None, "state": self.get_state()}

            raise InvalidCommandError(f"Unknown command: '{cmd}'")

        except PackageManagerError as err:
            return {"output": f"Error: {err}", "animation": None, "state": self.get_state()}

    def _handle_confirm(self, answer: str):
        if answer not in ("y", "n"):
            return {
                "output": "Please type 'y' or 'n'.",
                "animation": None,
                "state": self.get_state(),
            }

        action = self.pending
        self.pending = None

        if answer == "n":
            return {"output": "Operation cancelled.", "animation": None, "state": self.get_state()}

        if action["type"] == "install":
            items = [name for name in action["to_install"]]
            self.manager.commit_install(action["requested"], action["to_install"], action["raw"])
            return {
                "output": "Installation completed.",
                "animation": {"type": "install", "items": items},
                "state": self.get_state(),
            }

        items = [name for name in action["to_remove"]]
        self.manager.commit_remove(action["to_remove"], action["raw"])
        return {
            "output": "Removal completed.",
            "animation": {"type": "remove", "items": items},
            "state": self.get_state(),
        }

    def run(self):
        web_view = self
        html_path = os.path.join(os.path.dirname(__file__), "index.html")

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/":
                    with open(html_path, "rb") as f:
                        content = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(content)
                elif self.path == "/api/state":
                    data = json.dumps(web_view.get_state()).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(data)
                else:
                    self.send_response(404)
                    self.end_headers()

            def do_POST(self):
                if self.path == "/api/command":
                    length = int(self.headers.get("Content-Length", 0))
                    body = json.loads(self.rfile.read(length).decode("utf-8"))
                    result = web_view.execute_command(body.get("command", ""))
                    data = json.dumps(result).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(data)

            def log_message(self, format, *args):
                return

        server = HTTPServer((self.host, self.port), Handler)
        print(f"Web UI running at http://{self.host}:{self.port}")
        server.serve_forever()