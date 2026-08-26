from threading import RLock

from pyredisx.storage.types import RedisString, RedisList,RedisSet


class StorageEngine:

    def __init__(self):
        self._data = {}
        self._lock = RLock()


    # =========================
    # STRING OPERATIONS
    # =========================
    def dbsize(self) -> int:
        with self._lock:
            return len(self._data)
    def set(self, key: str, value: str) -> None:
        with self._lock:
            self._data[key] = RedisString(value)


    def get(self, key: str):
        with self._lock:

            if key not in self._data:
                return None

            value = self._data[key]

            # Type checking
            if not isinstance(value, RedisString):
                raise TypeError("WRONGTYPE key is not a string")

            return value.get()


    def delete(self, key: str) -> bool:
        with self._lock:

            if key in self._data:
                del self._data[key]
                return True

            return False


    def exists(self, key: str) -> bool:
        with self._lock:
            return key in self._data


    def incr(self, key: str, amount: int = 1) -> int:
        with self._lock:

            if key not in self._data:
                self._data[key] = RedisString("0")

            value = self._data[key]

            if not isinstance(value, RedisString):
                raise TypeError("WRONGTYPE key is not a string")

            try:
                current = int(value.get())

            except ValueError:
                raise ValueError("Value is not an integer")

            current += amount

            value.set(str(current))

            return current


    # =========================
    # LIST OPERATIONS
    # =========================

    def lpush(self, key: str, value: str) -> int:
        with self._lock:

            # Create list automatically if key doesn't exist
            if key not in self._data:
                self._data[key] = RedisList()

            value_obj = self._data[key]

            if not isinstance(value_obj, RedisList):
                raise TypeError("WRONGTYPE key is not a list")

            return value_obj.lpush(value)


    def rpush(self, key: str, value: str) -> int:
        with self._lock:

            if key not in self._data:
                self._data[key] = RedisList()

            value_obj = self._data[key]

            if not isinstance(value_obj, RedisList):
                raise TypeError("WRONGTYPE key is not a list")

            return value_obj.rpush(value)


    def lpop(self, key: str):
        with self._lock:

            if key not in self._data:
                return None

            value_obj = self._data[key]

            if not isinstance(value_obj, RedisList):
                raise TypeError("WRONGTYPE key is not a list")

            return value_obj.lpop()


    def rpop(self, key: str):
        with self._lock:

            if key not in self._data:
                return None

            value_obj = self._data[key]

            if not isinstance(value_obj, RedisList):
                raise TypeError("WRONGTYPE key is not a list")

            return value_obj.rpop()


    def sadd(self, key: str, member: str) -> int:
        with self._lock:

            if key not in self._data:
                self._data[key] = RedisSet()

            set_obj = self._data[key]

            if not isinstance(set_obj, RedisSet):
                raise TypeError("WRONGTYPE key is not a set")

            return set_obj.sadd(member)


    def sismember(self, key: str, member: str) -> bool:
        with self._lock:

            if key not in self._data:
                return False

            set_obj = self._data[key]

            if not isinstance(set_obj, RedisSet):
                raise TypeError("WRONGTYPE key is not a set")

            return set_obj.sismember(member)        