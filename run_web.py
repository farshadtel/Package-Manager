from loader import load_registry
from models.installedstore import InstalledStore
from models.commandhistory import CommandHistory
from controllers.DependencyResolver import DependencyResolver
from controllers.packageManager import PackageManager
from view.web_view import WebView
from exceptions.exceptions import PackageManagerError


def main():
    try:
        registry = load_registry("registry.json")
    except PackageManagerError as err:
        print(f"Startup error: {err}")
        return

    store = InstalledStore()
    history = CommandHistory()
    resolver = DependencyResolver(registry, store)
    manager = PackageManager(registry, store, history, resolver)
    web = WebView(manager)
    web.run()


if __name__ == "__main__":
    main()