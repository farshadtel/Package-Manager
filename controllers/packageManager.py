from dataStructures.linkedList import LinkedList
from models.packageRegistry import PackageRegistry
from models.installedStore import InstalledStore
from models.commandHistory import CommandHistory
from controllers.dependencyResolver import DependencyResolver
from loader import parseManifest, loadManifestFile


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

    def readManifestText(self, text: str):
        return parseManifest(text)

    def readManifestFile(self, path: str):
        return loadManifestFile(path)

    def previewInstall(self, packageNames: LinkedList[str]):
        return self.resolver.resolveInstall(packageNames)

    def commitInstall(self, packageNames: LinkedList[str], toInstall: LinkedList[str], commandStr: str):
        changed = not toInstall.isEmpty()
        for name in packageNames:
            existing = self.store.get(name)
            if existing is not None and not existing.isDirect:
                changed = True
        for name in toInstall:
            self.store.add(name, packageNames.contains(name))
        for name in packageNames:
            self.store.add(name, True)
        if changed:
            self.history.push(commandStr)
        return changed

    def previewRemove(self, packageName: str):
        return self.resolver.resolveRemove(packageName)

    def commitRemove(self, toRemove: LinkedList[str], commandStr: str):
        for name in toRemove:
            self.store.remove(name)
        self.history.push(commandStr)

    def listInstalled(self):
        return self.store.getAll()

    def listRegistry(self):
        return self.registry.getAll()

    def getHistory(self):
        return self.history.getAll()
