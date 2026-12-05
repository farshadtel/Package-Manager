import json
from dataStructures.linkedList import LinkedList
from models.packageDefinition import PackageDefinition
from models.packageRegistry import PackageRegistry
from exceptions.exceptions import InvalidManifestError


def readFile(filePath: str):
    try:
        with open(filePath, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        raise InvalidManifestError(f"File '{filePath}' not found.")


def parseJson(text: str):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise InvalidManifestError("Invalid JSON format.")


def loadRegistry(filePath: str):
    text = readFile(filePath)
    data = parseJson(text)
    registry = PackageRegistry()

    for pkgName, deps in data.items():
        pkgDef = PackageDefinition(pkgName)
        for dep in deps:
            pkgDef.addDependency(dep)
        registry.register(pkgDef)

    return registry


def parseManifest(text: str):
    data = parseJson(text)

    if not isinstance(data, dict) or "dependencies" not in data:
        raise InvalidManifestError("Manifest must have a 'dependencies' key.")

    deps = data["dependencies"]
    names = LinkedList[str]()

    if isinstance(deps, dict):
        for name, version in deps.items():
            if not isinstance(name, str) or name == "" or not isinstance(version, str):
                raise InvalidManifestError("Invalid dependency in manifest.")
            if not names.contains(name):
                names.append(name)
    elif isinstance(deps, list):
        for name in deps:
            if not isinstance(name, str) or name == "":
                raise InvalidManifestError("Invalid package name in manifest.")
            if not names.contains(name):
                names.append(name)
    else:
        raise InvalidManifestError("'dependencies' must be a list or an object.")

    return names


def loadManifestFile(filePath: str):
    text = readFile(filePath)
    return parseManifest(text)