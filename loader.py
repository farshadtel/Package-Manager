import json
from dataStructures.linkedList import LinkedList
from models.packageDefinition import PackageDefinition
from models.packageRegistry import PackageRegistry
from exceptions.exceptions import InvalidManifestError


def readTextFile(filePath: str, label: str):
    try:
        with open(filePath, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        raise InvalidManifestError(f"{label} file '{filePath}' not found.")
    except (OSError, UnicodeDecodeError):
        raise InvalidManifestError(f"Cannot read {label.lower()} file '{filePath}'.")


def parseJson(text: str, label: str):
    try:
        return json.loads(text)
    except (ValueError, RecursionError):
        raise InvalidManifestError(f"Invalid JSON format in {label}.")


def loadRegistry(filePath: str):
    data = parseJson(readTextFile(filePath, "Registry"), f"'{filePath}'")

    if not isinstance(data, dict):
        raise InvalidManifestError("Registry root must be a JSON object.")

    registry = PackageRegistry()

    for pkgName, deps in data.items():
        if not isinstance(deps, list):
            raise InvalidManifestError(f"Invalid entry for package '{pkgName}'.")

        pkgDef = PackageDefinition(pkgName)
        for dep in deps:
            if not isinstance(dep, str):
                raise InvalidManifestError(f"Invalid dependency in package '{pkgName}'.")
            pkgDef.addDependency(dep)

        registry.register(pkgDef)

    return registry


def parseManifest(text: str):
    data = parseJson(text, "manifest")

    if not isinstance(data, dict) or "dependencies" not in data:
        raise InvalidManifestError("Manifest must be a JSON object with a 'dependencies' key.")

    deps = data["dependencies"]

    if isinstance(deps, dict):
        for version in deps.values():
            if not isinstance(version, str):
                raise InvalidManifestError("Manifest versions must be strings.")
    elif not isinstance(deps, list):
        raise InvalidManifestError("'dependencies' must be an array or an object.")

    names = LinkedList[str]()
    for rawName in deps:
        if not isinstance(rawName, str) or rawName.strip() == "":
            raise InvalidManifestError("Manifest contains an invalid package name.")
        name = rawName.strip()
        if not names.contains(name):
            names.append(name)

    return names


def loadManifestFile(filePath: str):
    return parseManifest(readTextFile(filePath, "Manifest"))
