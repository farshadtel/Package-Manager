import json
from models.packageDefinition import PackageDefinition
from models.packageRegistry import PackageRegistry
from exceptions.exceptions import InvalidManifestError


def load_registry(file_path: str):
    try:
        with open(file_path, "r") as file:
            data = json.load(file)
    except FileNotFoundError:
        raise InvalidManifestError(f"Registry file '{file_path}' not found.")
    except json.JSONDecodeError:
        raise InvalidManifestError(f"Invalid JSON format in '{file_path}'.")

    if not isinstance(data, dict):
        raise InvalidManifestError("Registry root must be a JSON object.")

    registry = PackageRegistry()

    for pkg_name, deps in data.items():
        if not isinstance(pkg_name, str) or not isinstance(deps, list):
            raise InvalidManifestError(f"Invalid entry for package '{pkg_name}'.")

        pkg_def = PackageDefinition(pkg_name)
        for dep in deps:
            if not isinstance(dep, str):
                raise InvalidManifestError(f"Invalid dependency in package '{pkg_name}'.")
            pkg_def.add_dependency(dep)

        registry.register(pkg_def)

    return registry