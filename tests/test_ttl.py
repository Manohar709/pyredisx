import time

from pyredisx.storage.engine import StorageEngine
from pyredisx.ttl.manager import TTLManager


def test_key_expires():

    storage = StorageEngine()
    ttl = TTLManager(storage)

    storage.set("otp", "4821")

    ttl.expire("otp", 1)

    # Immediately it should still exist
    assert ttl.is_expired("otp") is False
    assert storage.get("otp") == "4821"

    # Wait until TTL passes
    time.sleep(1.2)

    assert ttl.is_expired("otp") is True
    assert storage.get("otp") is None


def test_key_without_ttl_does_not_expire():

    storage = StorageEngine()
    ttl = TTLManager(storage)

    storage.set("name", "manohar")

    assert ttl.is_expired("name") is False
    assert storage.get("name") == "manohar"


def test_expire_missing_key():

    storage = StorageEngine()
    ttl = TTLManager(storage)

    result = ttl.expire("missing", 10)

    assert result is False