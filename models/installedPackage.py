class InstalledPackage:
    def __init__(self, name: str, is_direct: bool):
        self.name = name
        self.is_direct = is_direct

    def promote_to_direct(self):
        self.is_direct = True