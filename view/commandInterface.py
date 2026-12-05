from dataStructures.linkedList import LinkedList
from controllers.packageManager import PackageManager
from exceptions.exceptions import PackageManagerError, InvalidCommandError


class CommandInterface:
    def __init__(self, manager: PackageManager):
        self.manager = manager

    def run(self):
        while True:
            try:
                rawInput = input("mini-npm> ")
            except (EOFError, KeyboardInterrupt):
                print("\nExiting...")
                break

            line = rawInput.strip()
            if not line:
                continue

            parts = line.split(None, 1)
            cmd = parts[0].lower()
            argument = parts[1].strip() if len(parts) > 1 else ""
            normalized = " ".join(line.split())

            try:
                if cmd in ("exit", "quit"):
                    print("Exiting...")
                    break
                elif cmd == "help":
                    self.handleHelp()
                elif cmd == "list":
                    self.handleList()
                elif cmd == "history":
                    self.handleHistory()
                elif cmd == "install":
                    self.handleInstall(argument, normalized)
                elif cmd == "remove":
                    self.handleRemove(argument, normalized)
                elif cmd == "install-json":
                    self.handleInstallJson(argument)
                elif cmd == "install-file":
                    self.handleInstallFile(argument)
                else:
                    raise InvalidCommandError(f"Unknown command: '{cmd}'")
            except PackageManagerError as err:
                print(f"Error: {err}")
            except Exception as err:
                print(f"Unexpected error: {err}")

    def confirm(self, prompt: str):
        while True:
            try:
                answer = input(f"{prompt} (y/n): ").lower()
            except (EOFError, KeyboardInterrupt):
                return False

            parts = answer.split()
            if len(parts) == 1 and parts[0] == "y":
                return True
            if len(parts) == 1 and parts[0] == "n":
                return False
            print("Please enter 'y' or 'n'.")

    def handleInstall(self, argument: str, rawCommand: str):
        parts = argument.split()
        if len(parts) != 1:
            raise InvalidCommandError("Usage: install <package>")
        names = LinkedList[str]()
        names.append(parts[0])
        self.runInstall(names, rawCommand)

    def handleInstallJson(self, argument: str):
        if not argument:
            raise InvalidCommandError("Usage: install-json <manifest>")
        names = self.manager.readManifestText(argument)
        self.runInstall(names, "install-json " + argument)

    def handleInstallFile(self, argument: str):
        path = argument if argument else "package.json"
        names = self.manager.readManifestFile(path)
        rawCommand = "install-file " + argument if argument else "install-file"
        self.runInstall(names, rawCommand)

    def runInstall(self, names: LinkedList[str], rawCommand: str):
        if names.isEmpty():
            print("Manifest has no dependencies. Nothing to install.")
            return

        toInstall, alreadyInstalled = self.manager.previewInstall(names)

        print("Install preview:")
        print("  New packages:", ", ".join(toInstall) if not toInstall.isEmpty() else "None")
        print(
            "  Already installed:",
            ", ".join(alreadyInstalled) if not alreadyInstalled.isEmpty() else "None",
        )

        if self.confirm("Proceed with installation?"):
            changed = self.manager.commitInstall(names, toInstall, rawCommand)
            if changed:
                print("Installation completed.")
            else:
                print("Nothing to change, already installed.")
        else:
            print("Installation cancelled.")

    def handleRemove(self, argument: str, rawCommand: str):
        parts = argument.split()
        if len(parts) != 1:
            raise InvalidCommandError("Usage: remove <package>")

        toRemove, remaining = self.manager.previewRemove(parts[0])

        print("Remove preview:")
        print("  To be removed:", ", ".join(toRemove) if not toRemove.isEmpty() else "None")
        print("  Remaining:", ", ".join(remaining) if not remaining.isEmpty() else "None")

        if self.confirm("Proceed with removal?"):
            self.manager.commitRemove(toRemove, rawCommand)
            print("Removal completed.")
        else:
            print("Removal cancelled.")

    def handleList(self):
        installed = self.manager.listInstalled()
        if installed.isEmpty():
            print("No packages installed.")
            return

        for pkg in installed:
            tag = "direct" if pkg.isDirect else "dependency"
            print(f"- {pkg.name} ({tag})")

    def handleHistory(self):
        history = self.manager.getHistory()
        if history.isEmpty():
            print("No command history.")
            return

        for cmd in history:
            print(cmd)

    def handleHelp(self):
        print("Available commands:")
        print("  install <package>     Install a package and its dependencies")
        print("  remove <package>      Safely remove a package and unused dependencies")
        print("  list                  List installed packages")
        print("  history               Show successful commands (newest first)")
        print("  install-json <json>   Install the dependencies of a JSON manifest")
        print("  install-file [path]   Install from a manifest file (default: package.json)")
        print("  help                  Show this help message")
        print("  exit / quit           Exit the program")
