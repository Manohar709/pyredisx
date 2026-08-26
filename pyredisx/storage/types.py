from collections import deque
class RedisSet:
    """
    Represents a Redis Set.

    Internally uses Python set because:
    - values are unique
    - membership check is O(1) average
    """

    def __init__(self):
        self.data = set()

    def sadd(self, member: str) -> int:
        # Return 1 if newly added, 0 if already existed
        old_size = len(self.data)

        self.data.add(member)

        return 1 if len(self.data) > old_size else 0

    def sismember(self, member: str) -> bool:
        return member in self.data

class RedisString:
    """
    Represents a Redis string value.
    """

    def __init__(self, value: str):
        self.value = str(value)

    def get(self) -> str:
        return self.value

    def set(self, value: str) -> None:
        self.value = str(value)


class RedisList:
    """
    Represents a Redis list.

    Internally uses deque because pushing/popping
    from both ends is efficient.
    """

    def __init__(self):
        self.data = deque()

    def lpush(self, value: str) -> int:
        self.data.appendleft(value)
        return len(self.data)

    def rpush(self, value: str) -> int:
        self.data.append(value)
        return len(self.data)

    def lpop(self):
        if not self.data:
            return None

        return self.data.popleft()

    def rpop(self):
        if not self.data:
            return None

        return self.data.pop()