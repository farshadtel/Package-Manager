from dataStructures.linkedList import LinkedList
from models.installedPackage import InstalledPackage


class InstalledStore:
    def __init__(self):
        self.installed = LinkedList[InstalledPackage]()

    def add(self, name: str, isDirect: bool):
        existing = self.get(name)
        if existing is not None:
            if isDirect:
                existing.promoteToDirect()
            return
        self.installed.append(InstalledPackage(name, isDirect))

    def remove(self, name: str):
        pkg = self.get(name)
        if pkg is not None:
            return self.installed.remove(pkg)
        return False

    def get(self, name: str):
        for pkg in self.installed:
            if pkg.name == name:
                return pkg
        return None

    def isInstalled(self, name: str):
        return self.get(name) is not None

    def getAll(self):
        return self.installed
