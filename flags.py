class Flags:
    def __init__(self) -> None:
        self._cast = [] # gui: next
        self._gui = [] # main: next
        self._main = [] # gui: liked, filter, tags, sets # scan: next # cast: next, playd
        self._scan = [] # gui: off/one/always

    def to_all(self, com: str = 'exit'):
        self.to_cast(com)
        self.to_gui(com)
        self.to_main(com)
        self.to_scan(com)

    def to_cast(self, com: str = 'next'):
        if com not in self._cast:
            self._cast.append(com)

    def to_gui(self, com: str = 'next'):
        if com not in self._gui:
            self._gui.append(com)

    def to_main(self, com: str = 'next' or 'liked' or 'playd'):
        if com not in self._main:
            self._main.append(com)

    def to_scan(self, com: str = 'off' or 'one' or 'always'):
        if com not in self._scan:
            self._scan.append(com)

    def cast(self, f: str) -> bool:
        if f in self._cast:
            self._cast.remove(f)
            return True
        else:
            return False

    def gui(self, f: str) -> bool:
        if f in self._gui:
            self._gui.remove(f)
            return True
        else:
            return False

    def main(self, f: str) -> bool:
        if f in self._main:
            self._main.remove(f)
            return True
        else:
            return False

    def scan(self, f: str) -> bool:
        if f in self._scan:
            self._scan.remove(f)
            return True
        else:
            return False

