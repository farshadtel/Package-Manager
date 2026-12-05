from dataStructures.linkedList import LinkedList
from controllers.packageManager import PackageManager
from exceptions.exceptions import PackageManagerError, InvalidCommandError


class CommandInterface:
    def __init__(self, manager: PackageManager):
        self.manager = manager

    def run(self):
        while True:
            rawInput = input("mini-npm> ")
            parts = rawInput.split()
            if not parts:
                continue

            cmd = parts[0].lower()
            argument = " ".join(parts[1:])
            fullCommand = " ".join(parts)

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
                    self.handleInstall(parts, fullCommand)
                elif cmd == "remove":
                    self.handleRemove(parts, fullCommand)
                elif cmd == "install-json":
                    self.handleInstallJson(argument, fullCommand)
                elif cmd == "install-file":
                    self.handleInstallFile(argument, fullCommand)
                else:
                    raise InvalidCommandError(f"Unknown command: '{cmd}'")
            except PackageManagerError as err:
                print(f"Error: {err}")

    def confirm(self, prompt: str):
        while True:
            answer = input(f"{prompt} (y/n): ").lower().split()
            if len(answer) == 1 and answer[0] == "y":
                return True
            if len(answer) == 1 and answer[0] == "n":
                return False
            print("Please enter 'y' or 'n'.")

    def handleInstall(self, parts, rawCommand: str):
        if len(parts) != 2:
            raise InvalidCommandError("Usage: install <package>")
        names = LinkedList[str]()
        names.append(parts[1])
        self.runInstall(names, rawCommand)

    def handleInstallJson(self, argument: str, rawCommand: str):
        if not argument:
            raise InvalidCommandError("Usage: install-json <manifest>")
        names = self.manager.readManifestText(argument)
        self.runInstall(names, rawCommand)

    def handleInstallFile(self, argument: str, rawCommand: str):
        if argument:
            path = argument
        else:
            path = "package.json"
        names = self.manager.readManifestFile(path)
        self.runInstall(names, rawCommand)

    def runInstall(self, names: LinkedList[str], rawCommand: str):
        if names.isEmpty():
            print("Manifest has no dependencies. Nothing to install.")
            return

        toInstall, alreadyInstalled = self.manager.previewInstall(names)

        if toInstall.isEmpty():
            newText = "None"
        else:
            newText = ", ".join(toInstall)

        if alreadyInstalled.isEmpty():
            alreadyText = "None"
        else:
            alreadyText = ", ".join(alreadyInstalled)

        print("Install preview:")
        print("  New packages:", newText)
        print("  Already installed:", alreadyText)

        if self.confirm("Proceed with installation?"):
            changed = self.manager.commitInstall(names, toInstall, rawCommand)
            if changed:
                print("Installation completed.")
            else:
                print("Nothing to change, already installed.")
        else:
            print("Installation cancelled.")

    def handleRemove(self, parts, rawCommand: str):
        if len(parts) != 2:
            raise InvalidCommandError("Usage: remove <package>")

        toRemove, remaining = self.manager.previewRemove(parts[1])

        if toRemove.isEmpty():
            removeText = "None"
        else:
            removeText = ", ".join(toRemove)

        if remaining.isEmpty():
            remainingText = "None"
        else:
            remainingText = ", ".join(remaining)

        print("Remove preview:")
        print("  To be removed:", removeText)
        print("  Remaining:", remainingText)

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
            if pkg.isDirect:
                tag = "direct"
            else:
                tag = "dependency"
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