from dataStructers.doublylinkedlist import LinkedList
from controllers.packageManager import PackageManager
from exceptions.exceptions import PackageManagerError, InvalidCommandError


class CommandInterface:
    def __init__(self, manager: PackageManager):
        self.manager = manager

    def run(self):
        while True:
            try:
                raw_input = input("mini-npm> ")
            except (EOFError, KeyboardInterrupt):
                print("\nExiting...")
                break

            line = raw_input.strip()
            if not line:
                continue

            parts = line.split()
            cmd = parts[0].lower()

            try:
                if cmd in ("exit", "quit"):
                    print("Exiting...")
                    break
                elif cmd == "help":
                    self._handle_help()
                elif cmd == "list":
                    self._handle_list()
                elif cmd == "history":
                    self._handle_history()
                elif cmd == "install":
                    self._handle_install(parts, line)
                elif cmd == "remove":
                    self._handle_remove(parts, line)
                else:
                    raise InvalidCommandError(f"Unknown command: '{cmd}'")
            except PackageManagerError as err:
                print(f"Error: {err}")

    def _confirm(self, prompt: str):
        while True:
            try:
                answer = input(f"{prompt} (y/n): ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                return False

            if answer == "y":
                return True
            if answer == "n":
                return False
            print("Please enter 'y' or 'n'.")

    def _handle_install(self, parts, raw_command: str):
        if len(parts) != 2:
            raise InvalidCommandError("Usage: install <package>")

        pkg_name = parts[1]
        requested = LinkedList[str]()
        requested.append(pkg_name)

        to_install, already_installed = self.manager.preview_install(requested)

        print("Install preview:")
        print("  New packages:", ", ".join(to_install) if not to_install.is_empty() else "None")
        print(
            "  Already installed:",
            ", ".join(already_installed) if not already_installed.is_empty() else "None",
        )

        if self._confirm("Proceed with installation?"):
            self.manager.commit_install(requested, to_install, raw_command)
            print("Installation completed.")
        else:
            print("Installation cancelled.")

    def _handle_remove(self, parts, raw_command: str):
        if len(parts) != 2:
            raise InvalidCommandError("Usage: remove <package>")

        pkg_name = parts[1]
        to_remove, remaining = self.manager.preview_remove(pkg_name)

        print("Remove preview:")
        print("  To be removed:", ", ".join(to_remove) if not to_remove.is_empty() else "None")
        print("  Remaining:", ", ".join(remaining) if not remaining.is_empty() else "None")

        if self._confirm("Proceed with removal?"):
            self.manager.commit_remove(to_remove, raw_command)
            print("Removal completed.")
        else:
            print("Removal cancelled.")

    def _handle_list(self):
        installed = self.manager.list_installed()
        if installed.is_empty():
            print("No packages installed.")
            return

        for pkg in installed:
            tag = "direct" if pkg.is_direct else "dependency"
            print(f"- {pkg.name} ({tag})")

    def _handle_history(self):
        history = self.manager.get_history()
        if history.is_empty():
            print("No command history.")
            return

        for cmd in history:
            print(cmd)

    def _handle_help(self):
        print("Available commands:")
        print("  install <package>  Install a package and its dependencies")
        print("  remove <package>   Safely remove a package and unused dependencies")
        print("  list               List installed packages")
        print("  history            Show successful commands (newest first)")
        print("  help               Show this help message")
        print("  exit / quit        Exit the program")