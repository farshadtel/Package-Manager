from dataStructers.doublylinkedlist import LinkedList
from models.installedPackage import InstalledPackage


class InstalledStore:
    def __init__(self):
        self.installed = LinkedList[InstalledPackage]()

    def add(self, name: str, is_direct: bool):
        existing = self.get(name)
        if existing is not None:
            if is_direct:
                existing.promote_to_direct()
            return
        self.installed.append(InstalledPackage(name, is_direct))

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

    def is_installed(self, name: str):
        return self.get(name) is not None

    def get_all(self):
        return self.installed