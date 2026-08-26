import time
from threading import RLock


class MetricsManager:

    def __init__(self):
        self._lock = RLock()

        self.start_time = time.time()

        self.connected_clients = 0
        self.total_commands = 0

        self.hits = 0
        self.misses = 0


    def client_connected(self):
        with self._lock:
            self.connected_clients += 1


    def client_disconnected(self):
        with self._lock:
            self.connected_clients -= 1


    def command_executed(self):
        with self._lock:
            self.total_commands += 1


    def record_hit(self):
        with self._lock:
            self.hits += 1


    def record_miss(self):
        with self._lock:
            self.misses += 1


    def get_stats(self):
        with self._lock:

            total_lookups = self.hits + self.misses

            hit_rate = (
                self.hits / total_lookups
                if total_lookups > 0
                else 0
            )

            return {
                "connected_clients": self.connected_clients,
                "total_commands": self.total_commands,
                "hits": self.hits,
                "misses": self.misses,
                "hit_rate": hit_rate,
                "uptime_seconds": int(
                    time.time() - self.start_time
                ),
            }
            