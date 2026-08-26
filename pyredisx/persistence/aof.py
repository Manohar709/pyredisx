from threading import RLock
import os

class AOFManager:

    def __init__(self, filename=None):
            self.filename = filename or os.getenv(
                "AOF_FILE",
                "pyredisx.aof"
            )
            self._lock = RLock()
    def append(self, command_parts: list[str]):
        """
        Append one write command to the AOF file.

        Example:
        ["SET", "name", "manohar"]

        File:
        SET name manohar
        """

        command = " ".join(command_parts)

        with self._lock:
            with open(self.filename, "a", encoding="utf-8") as file:
                file.write(command + "\n")


    def load_commands(self):
        """
        Read previously stored commands during server startup.
        """

        commands = []

        try:
            with open(self.filename, "r", encoding="utf-8") as file:

                for line in file:
                    line = line.strip()

                    if line:
                        commands.append(line.split())

        except FileNotFoundError:
            # First server run → AOF doesn't exist yet
            pass

        return commands