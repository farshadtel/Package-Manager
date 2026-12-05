class InstalledPackage:
    def __init__(self, name: str, isDirect: bool):
        self.name = name
        self.isDirect = isDirect

    def promoteToDirect(self):
        self.isDirect = True
