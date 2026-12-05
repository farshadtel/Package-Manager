import os
import sys
from loader import loadRegistry
from models.installedStore import InstalledStore
from models.commandHistory import CommandHistory
from controllers.dependencyResolver import DependencyResolver
from controllers.packageManager import PackageManager
from view.commandInterface import CommandInterface
from exceptions.exceptions import PackageManagerError


def main():
    baseDir = os.path.dirname(os.path.abspath(__file__))
    registryPath = sys.argv[1] if len(sys.argv) > 1 else os.path.join(baseDir, "registry.json")

    try:
        registry = loadRegistry(registryPath)
    except PackageManagerError as err:
        print(f"Startup error: {err}")
        return

    store = InstalledStore()
    history = CommandHistory()
    resolver = DependencyResolver(registry, store)
    manager = PackageManager(registry, store, history, resolver)
    cli = CommandInterface(manager)
    cli.run()


if __name__ == "__main__":
    main()
