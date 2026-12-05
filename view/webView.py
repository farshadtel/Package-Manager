import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from dataStructures.linkedList import LinkedList
from controllers.packageManager import PackageManager
from exceptions.exceptions import PackageManagerError, InvalidCommandError


class WebView:
    def __init__(self, manager: PackageManager, host="127.0.0.1", port=8000):
        self.manager = manager
        self.host = host
        self.port = port
        self.pending = None

    def getState(self):
        registryData = {}
        for pkg in self.manager.listRegistry():
            deps = []
            for d in pkg.dependencies:
                deps.append(d)
            registryData[pkg.name] = deps

        installedData = {}
        for pkg in self.manager.listInstalled():
            installedData[pkg.name] = "direct" if pkg.isDirect else "dependency"

        historyData = []
        for cmd in self.manager.getHistory():
            historyData.append(cmd)

        return {
            "registry": registryData,
            "installed": installedData,
            "history": historyData,
            "waitingConfirm": self.pending is not None,
        }

    def makeResult(self, output: str, animation=None):
        return {"output": output, "animation": animation, "state": self.getState()}

    def executeCommand(self, rawLine: str):
        line = rawLine.strip()
        if not line:
            return self.makeResult("")

        if self.pending is not None:
            return self.handleConfirm(line.lower())

        parts = line.split(None, 1)
        cmd = parts[0].lower()
        argument = parts[1].strip() if len(parts) > 1 else ""
        normalized = " ".join(line.split())

        try:
            if cmd == "help":
                return self.makeResult(
                    "Commands: install <pkg>, remove <pkg>, list, history, "
                    "install-json <json>, install-file [path], help"
                )

            if cmd == "list":
                return self.makeResult(self.buildListOutput())

            if cmd == "history":
                return self.makeResult(self.buildHistoryOutput())

            if cmd == "install":
                names = LinkedList[str]()
                argParts = argument.split()
                if len(argParts) != 1:
                    raise InvalidCommandError("Usage: install <package>")
                names.append(argParts[0])
                return self.prepareInstall(names, normalized)

            if cmd == "install-json":
                if not argument:
                    raise InvalidCommandError("Usage: install-json <manifest>")
                names = self.manager.readManifestText(argument)
                return self.prepareInstall(names, "install-json " + argument)

            if cmd == "install-file":
                path = argument if argument else "package.json"
                names = self.manager.readManifestFile(path)
                rawCommand = "install-file " + argument if argument else "install-file"
                return self.prepareInstall(names, rawCommand)

            if cmd == "remove":
                argParts = argument.split()
                if len(argParts) != 1:
                    raise InvalidCommandError("Usage: remove <package>")
                toRemove, remaining = self.manager.previewRemove(argParts[0])

                self.pending = {"type": "remove", "toRemove": toRemove, "raw": normalized}
                remStr = ", ".join(toRemove) if not toRemove.isEmpty() else "None"
                stayStr = ", ".join(remaining) if not remaining.isEmpty() else "None"
                return self.makeResult(
                    f"Remove preview:\n"
                    f"  To remove: {remStr}\n"
                    f"  Remaining: {stayStr}\n"
                    f"Proceed? (y/n)"
                )

            raise InvalidCommandError(f"Unknown command: '{cmd}'")

        except PackageManagerError as err:
            return self.makeResult(f"Error: {err}")
        except Exception as err:
            return self.makeResult(f"Unexpected error: {err}")

    def buildListOutput(self):
        installed = self.manager.listInstalled()
        if installed.isEmpty():
            return "No packages installed."
        lines = []
        for pkg in installed:
            tag = "direct" if pkg.isDirect else "dependency"
            lines.append(f"- {pkg.name} ({tag})")
        return "\n".join(lines)

    def buildHistoryOutput(self):
        history = self.manager.getHistory()
        if history.isEmpty():
            return "No command history."
        return "\n".join(history)

    def prepareInstall(self, names: LinkedList[str], rawCommand: str):
        if names.isEmpty():
            return self.makeResult("Manifest has no dependencies. Nothing to install.")

        toInstall, already = self.manager.previewInstall(names)
        self.pending = {"type": "install", "names": names, "toInstall": toInstall, "raw": rawCommand}
        newStr = ", ".join(toInstall) if not toInstall.isEmpty() else "None"
        oldStr = ", ".join(already) if not already.isEmpty() else "None"
        return self.makeResult(
            f"Install preview:\n"
            f"  New: {newStr}\n"
            f"  Already installed: {oldStr}\n"
            f"Proceed? (y/n)"
        )

    def handleConfirm(self, answer: str):
        if answer not in ("y", "n"):
            return self.makeResult("Please type 'y' or 'n'.")

        action = self.pending
        self.pending = None

        if answer == "n":
            return self.makeResult("Operation cancelled.")

        try:
            if action["type"] == "install":
                items = [name for name in action["toInstall"]]
                changed = self.manager.commitInstall(action["names"], action["toInstall"], action["raw"])
                if not changed:
                    return self.makeResult("Nothing to change, already installed.")
                return self.makeResult("Installation completed.", {"type": "install", "items": items})

            items = [name for name in action["toRemove"]]
            self.manager.commitRemove(action["toRemove"], action["raw"])
            return self.makeResult("Removal completed.", {"type": "remove", "items": items})
        except Exception as err:
            return self.makeResult(f"Unexpected error: {err}")

    def run(self):
        webView = self
        htmlPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")

        class Handler(BaseHTTPRequestHandler):
            def sendBody(self, code, contentType, body):
                self.send_response(code)
                self.send_header("Content-Type", contentType)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def sendJson(self, code, payload):
                self.sendBody(code, "application/json", json.dumps(payload).encode("utf-8"))

            def do_GET(self):
                try:
                    if self.path == "/":
                        with open(htmlPath, "rb") as f:
                            self.sendBody(200, "text/html; charset=utf-8", f.read())
                    elif self.path == "/api/state":
                        self.sendJson(200, webView.getState())
                    else:
                        self.sendBody(404, "text/plain", b"Not found")
                except Exception:
                    self.sendBody(500, "text/plain", b"Server error")

            def do_POST(self):
                if self.path != "/api/command":
                    self.sendBody(404, "text/plain", b"Not found")
                    return
                try:
                    length = int(self.headers.get("Content-Length", 0))
                    body = json.loads(self.rfile.read(length).decode("utf-8"))
                    command = body.get("command", "") if isinstance(body, dict) else ""
                    if not isinstance(command, str):
                        command = ""
                except (ValueError, UnicodeDecodeError):
                    self.sendJson(400, webView.makeResult("Error: invalid request body."))
                    return
                try:
                    self.sendJson(200, webView.executeCommand(command))
                except Exception:
                    self.sendJson(500, webView.makeResult("Unexpected server error."))

            def log_message(self, format, *args):
                return

        server = HTTPServer((self.host, self.port), Handler)
        print(f"Web UI running at http://{self.host}:{self.port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
