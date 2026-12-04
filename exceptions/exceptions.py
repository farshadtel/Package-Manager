class PackageManagerError(Exception):
    pass


class PackageNotFoundError(PackageManagerError):
    pass


class CyclicDependencyError(PackageManagerError):
    pass


class UnsafeRemovalError(PackageManagerError):
    pass


class InvalidCommandError(PackageManagerError):
    pass


class InvalidManifestError(PackageManagerError):
    pass