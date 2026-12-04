from dataStructers.doublylinkedlist import LinkedList
from models.packageRegistry import PackageRegistry
from models.installedstore import InstalledStore
from models.commandhistory import CommandHistory
from controllers.DependencyResolver import DependencyResolver


class PackageManager:
    def __init__(
        self,
        registry: PackageRegistry,
        store: InstalledStore,
        history: CommandHistory,
        resolver: DependencyResolver,
    ):
        self.registry = registry
        self.store = store
        self.history = history
        self.resolver = resolver

    def preview_install(self, package_names: LinkedList[str]):
        return self.resolver.resolve_install(package_names)

    def commit_install(
        self,
        requested_names: LinkedList[str],
        to_install: LinkedList[str],
        command_str: str,
    ):
        for name in to_install:
            is_direct = requested_names.contains(name)
            self.store.add(name, is_direct)

        for name in requested_names:
            self.store.add(name, True)

        self.history.push(command_str)

    def preview_remove(self, package_name: str):
        return self.resolver.resolve_remove(package_name)

    def commit_remove(self, to_remove: LinkedList[str], command_str: str):
        for name in to_remove:
            self.store.remove(name)

        self.history.push(command_str)

    def list_installed(self):
        return self.store.get_all()

    def get_history(self):
        return self.history.get_all()