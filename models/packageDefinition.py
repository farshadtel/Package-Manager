from dataStructures.linkedList import LinkedList


class PackageDefinition:
    def __init__(self, name: str):
        self.name = name
        self.dependencies = LinkedList[str]()

    def addDependency(self, depName: str):
        if not self.dependencies.contains(depName):
            self.dependencies.append(depName)
