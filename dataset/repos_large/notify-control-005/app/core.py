"""Core logic."""


class Dispatcher:
    def start(self) -> bool:
        return True

    def stop(self) -> bool:
        return True

    def status(self) -> str:
        return "ok"
