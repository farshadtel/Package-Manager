from dataStructures.linkedList import LinkedList
from dataStructures.queue import Queue
from models.packageRegistry import PackageRegistry
from models.installedStore import InstalledStore
from exceptions.exceptions import (
    PackageNotFoundError,
    CyclicDependencyError,
    UnsafeRemovalError,
)


class DependencyResolver:
    def __init__(self, registry: PackageRegistry, store: InstalledStore):
        self.registry = registry
        self.store = store

    def resolveInstall(self, packageNames: LinkedList[str]):
        visiting = LinkedList[str]()
        visited = LinkedList[str]()
        for name in packageNames:
            self.collectDependencies(name, visiting, visited)
        toInstall = LinkedList[str]()
        alreadyInstalled = LinkedList[str]()
        for name in visited:
            if self.store.isInstalled(name):
                alreadyInstalled.append(name)
            else:
                toInstall.append(name)
        return toInstall, alreadyInstalled

    def collectDependencies(self, currentName: str, visiting: LinkedList[str], visited: LinkedList[str]):
        if visiting.contains(currentName):
            cyclePath = self.buildCyclePath(visiting, currentName)
            raise CyclicDependencyError(f"Circular dependency detected: {cyclePath}")
        if visited.contains(currentName):
            return
        pkg = self.registry.get(currentName)
        if pkg is None:
            raise PackageNotFoundError(f"Package '{currentName}' not found.")
        visiting.append(currentName)
        for dep in pkg.dependencies:
            self.collectDependencies(dep, visiting, visited)
        visiting.remove(currentName)
        visited.append(currentName)

    def buildCyclePath(self, visiting: LinkedList[str], startName: str):
        path = ""
        recording = False
        for node in visiting:
            if node == startName:
                recording = True
            if recording:
                path += node + " -> "
        path += startName
        return path

    def resolveRemove(self, packageName: str):
        target = self.store.get(packageName)
        if target is None:
            raise PackageNotFoundError(f"Package '{packageName}' is not installed.")
        if not target.isDirect:
            raise UnsafeRemovalError(f"Cannot remove '{packageName}': installed as a dependency.")
        blocker = self.findDependent(packageName, LinkedList[str]())
        if blocker is not None:
            raise UnsafeRemovalError(f"Cannot remove '{packageName}': required by '{blocker}'.")
        toRemove = LinkedList[str]()
        toRemove.append(packageName)
        queue = Queue[str]()
        self.enqueueDependencies(packageName, queue)
        while not queue.isEmpty():
            depName = queue.dequeue()
            if toRemove.contains(depName):
                continue
            depPkg = self.store.get(depName)
            if depPkg is None or depPkg.isDirect:
                continue
            if self.findDependent(depName, toRemove) is None:
                toRemove.append(depName)
                self.enqueueDependencies(depName, queue)
        remaining = LinkedList[str]()
        for pkg in self.store.getAll():
            if not toRemove.contains(pkg.name):
                remaining.append(pkg.name)
        return toRemove, remaining

    def enqueueDependencies(self, packageName: str, queue: Queue[str]):
        pkgDef = self.registry.get(packageName)
        if pkgDef is not None:
            for dep in pkgDef.dependencies:
                queue.enqueue(dep)

    def findDependent(self, targetName: str, ignored: LinkedList[str]):
        for installedPkg in self.store.getAll():
            if installedPkg.name == targetName or ignored.contains(installedPkg.name):
                continue
            pkgDef = self.registry.get(installedPkg.name)
            if pkgDef is not None and pkgDef.dependencies.contains(targetName):
                return installedPkg.name
        return None
