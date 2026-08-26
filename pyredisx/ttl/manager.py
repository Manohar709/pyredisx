import time
from threading import RLock
import threading 

class TTLManager:

    def __init__(self, storage):
        self.storage = storage

        # key -> expiration timestamp
        self._expiry = {}

        self._lock = RLock()
    def start_cleanup_thread(self):

        thread = threading.Thread(
            target=self.cleanup_expired_keys,
            daemon=True
        )

        thread.start()
    def cleanup_expired_keys(self):
        """
        Background loop that periodically removes expired keys.
        """

        while True:

            # Run cleanup every 5 seconds
            time.sleep(5)

            with self._lock:

                current_time = time.time()

                # Find expired keys
                expired_keys = []

                for key, expire_at in self._expiry.items():
                    if current_time >= expire_at:
                        expired_keys.append(key)

                # Delete them
                for key in expired_keys:
                    self.storage.delete(key)
                    del self._expiry[key]
    def expire(self, key: str, seconds: int) -> bool:
        """
        Give a key a TTL.

        Example:
        EXPIRE otp 10
        """

        with self._lock:

            # Can't expire a key that doesn't exist
            if not self.storage.exists(key):
                return False

            # Current timestamp + TTL
            expire_at = time.time() + seconds

            self._expiry[key] = expire_at

            return True


    def is_expired(self, key: str) -> bool:
        """
        Check whether a key has expired.
        """

        with self._lock:

            # No TTL → never expires
            if key not in self._expiry:
                return False

            expire_at = self._expiry[key]

            if time.time() >= expire_at:

                # Remove actual value
                self.storage.delete(key)

                # Remove TTL information
                del self._expiry[key]

                return True

            return False