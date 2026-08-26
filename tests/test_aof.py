from pyredisx.persistence.aof import AOFManager


def test_aof_append_and_load(tmp_path):
    # Create a temporary AOF file just for this test
    aof_file = tmp_path / "test.aof"

    aof = AOFManager(str(aof_file))

    # Simulate write commands
    aof.append(["SET", "name", "manohar"])
    aof.append(["INCR", "counter"])

    commands = aof.load_commands()

    assert commands == [
        ["SET", "name", "manohar"],
        ["INCR", "counter"]
    ]


def test_missing_aof_file(tmp_path):
    aof_file = tmp_path / "missing.aof"

    aof = AOFManager(str(aof_file))

    commands = aof.load_commands()

    assert commands == []