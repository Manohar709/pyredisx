from pyredisx.storage.engine import StorageEngine


def test_set_and_get():
    storage = StorageEngine()

    storage.set("name", "manohar")

    assert storage.get("name") == "manohar"


def test_get_missing_key():
    storage = StorageEngine()

    assert storage.get("missing") is None


def test_delete():
    storage = StorageEngine()

    storage.set("name", "manohar")

    result = storage.delete("name")

    assert result is True
    assert storage.get("name") is None


def test_exists():
    storage = StorageEngine()

    storage.set("name", "manohar")

    assert storage.exists("name") is True
    assert storage.exists("missing") is False


def test_incr():
    storage = StorageEngine()

    storage.set("counter", "10")

    result = storage.incr("counter")

    assert result == 11
    assert storage.get("counter") == "11"


def test_lpush_and_lpop():
    storage = StorageEngine()

    storage.lpush("tasks", "study")
    storage.lpush("tasks", "code")

    result = storage.lpop("tasks")

    assert result == "code"


def test_sadd_and_sismember():
    storage = StorageEngine()

    result = storage.sadd("users", "alice")

    assert result == 1
    assert storage.sismember("users", "alice") is True
    assert storage.sismember("users", "bob") is False