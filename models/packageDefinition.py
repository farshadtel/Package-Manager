from dataStructers.doublylinkedlist  import LinkedList


class PackageDefinition:
    def __init__(self, name: str):
        self.name = name
        self.dependencies = LinkedList[str]()

    def add_dependency(self, dep_name: str):
        if not self.dependencies.contains(dep_name):
            self.dependencies.append(dep_name)
