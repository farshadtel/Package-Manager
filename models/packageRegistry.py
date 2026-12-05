from dataStructures.linkedList import LinkedList
from models.packageDefinition import PackageDefinition


class PackageRegistry:
    def __init__(self):
        self.packages = LinkedList[PackageDefinition]()

    def register(self, package: PackageDefinition):
        if not self.exists(package.name):
            self.packages.append(package)

    def get(self, name: str):
        for pkg in self.packages:
            if pkg.name == name:
                return pkg
        return None

    def exists(self, name: str):
        return self.get(name) is not None

    def getAll(self):
        return self.packages
