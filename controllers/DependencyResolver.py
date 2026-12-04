from dataStructers.doublylinkedlist import LinkedList
from dataStructers.queue import Queue
from dataStructers.Stack import Stack
from models.packageRegistry import PackageRegistry
from models.installedstore  import InstalledStore
from exceptions.exceptions import (
    PackageNotFoundError,
    CyclicDependencyError,
    UnsafeRemovalError,
)


class DependencyResolver:
    def __init__(self, registry: PackageRegistry, store: InstalledStore):
        self.registry = registry
        self.store = store

    def resolve_install(self, package_names: LinkedList[str]):
        visiting = LinkedList[str]()
        visited = LinkedList[str]()
        for name in package_names:
            self.collect_dependencies(name, visiting, visited)
        to_install = LinkedList[str]()
        already_installed = LinkedList[str]()
        for name in visited:
            if self.store.is_installed(name):
                already_installed.append(name)
            else:
                to_install.append(name)
        return to_install, already_installed

    def collect_dependencies(self, start_name: str, visiting: LinkedList[str], visited: LinkedList[str]):
        if visited.contains(start_name):
            return
        stack = Stack()
        stack.push((start_name, False))
        while not stack.is_empty():
            current_name, is_processed = stack.pop()
            if is_processed:
                visiting.remove(current_name)
                if not visited.contains(current_name):
                    visited.append(current_name)
                continue
            if visiting.contains(current_name):
                cycle_path = self.build_cycle_path(visiting, current_name)
                raise CyclicDependencyError(f"Circular dependency detected: {cycle_path}")
            if visited.contains(current_name):
                continue
            pkg = self.registry.get(current_name)
            if pkg is None:
                raise PackageNotFoundError(f"Package '{current_name}' not found.")
            visiting.append(current_name)
            stack.push((current_name, True))
            reverse_deps = Stack[str]()
            for dep in pkg.dependencies:
                reverse_deps.push(dep)
            while not reverse_deps.is_empty():
                stack.push((reverse_deps.pop(), False))

    def build_cycle_path(self, visiting: LinkedList[str], start_name: str):
        path = ""
        recording = False
        for node in visiting:
            if node == start_name:
                recording = True
            if recording:
                path += node + " -> "
        path += start_name
        return path

    def resolve_remove(self, package_name: str):
        target = self.store.get(package_name)
        if target is None:
            raise PackageNotFoundError(f"Package '{package_name}' is not installed.")
        if not target.is_direct:
            raise UnsafeRemovalError(f"Cannot remove '{package_name}': installed as a dependency.")
        blocker = self.find_dependent(package_name, LinkedList[str]())
        if blocker is not None:
            raise UnsafeRemovalError(f"Cannot remove '{package_name}': required by '{blocker}'.")
        to_remove = LinkedList[str]()
        to_remove.append(package_name)
        queue = Queue[str]()
        self.enqueue_dependencies(package_name, queue)
        while not queue.is_empty():
            dep_name = queue.dequeue()
            if to_remove.contains(dep_name):
                continue
            dep_pkg = self.store.get(dep_name)
            if dep_pkg is None or dep_pkg.is_direct:
                continue
            if self.find_dependent(dep_name, to_remove) is None:
                to_remove.append(dep_name)
                self.enqueue_dependencies(dep_name, queue)
        remaining = LinkedList[str]()
        for pkg in self.store.get_all():
            if not to_remove.contains(pkg.name):
                remaining.append(pkg.name)
        return to_remove, remaining

    def enqueue_dependencies(self, package_name: str, queue: Queue[str]):
        pkg_def = self.registry.get(package_name)
        if pkg_def is not None:
            for dep in pkg_def.dependencies:
                queue.enqueue(dep)

    def find_dependent(self, target_name: str, ignored: LinkedList[str]):
        for installed_pkg in self.store.get_all():
            if installed_pkg.name == target_name or ignored.contains(installed_pkg.name):
                continue
            pkg_def = self.registry.get(installed_pkg.name)
            if pkg_def is not None and pkg_def.dependencies.contains(target_name):
                return installed_pkg.name
        return None