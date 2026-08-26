def encode_simple_string(value: str) -> str:
    """
    Example:
    OK -> +OK\r\n
    """
    return f"+{value}\r\n"


def encode_integer(value: int) -> str:
    """
    Example:
    1 -> :1\r\n
    """
    return f":{value}\r\n"


def encode_error(message: str) -> str:
    """
    Example:
    ERR unknown command -> -ERR unknown command\r\n
    """
    return f"-{message}\r\n"


def encode_null() -> str:
    """
    RESP null bulk string.
    """
    return "$-1\r\n"
def encode_bulk_string(value: str) -> str:
    """
    Convert one string into RESP Bulk String format.

    Example:
    "SET"

    becomes:

    $3\r\nSET\r\n
    """

    length = len(value.encode("utf-8"))

    return f"${length}\r\n{value}\r\n"


def encode_array(values: list[str]) -> str:
    """
    Convert a list of strings into a RESP Array.

    Example:

    ["SET", "name", "manohar"]
    """

    result = f"*{len(values)}\r\n"

    for value in values:
        result += encode_bulk_string(value)

    return result

def parse_array(data: bytes) -> list[str]:
    """
    Parse a RESP array containing bulk strings.

    Example input:
    b'*3\r\n$3\r\nSET\r\n$4\r\nname\r\n$7\r\nmanohar\r\n'

    Returns:
    ["SET", "name", "manohar"]
    """

    # Convert bytes to string
    message = data.decode("utf-8")

    # RESP uses CRLF as separator
    parts = message.split("\r\n")

    # Example:
    # [
    #   "*3",
    #   "$3",
    #   "SET",
    #   "$4",
    #   "name",
    #   "$7",
    #   "manohar",
    #   ""
    # ]

    if not parts[0].startswith("*"):
        raise ValueError("Expected RESP array")

    # Number after * tells us number of elements
    count = int(parts[0][1:])

    result = []

    index = 1

    for _ in range(count):

        # Example: $3
        length_marker = parts[index]

        if not length_marker.startswith("$"):
            raise ValueError("Expected bulk string")

        length = int(length_marker[1:])

        # Actual value is next part
        value = parts[index + 1]

        # Verify declared length
        if len(value.encode("utf-8")) != length:
            raise ValueError("Invalid bulk string length")

        result.append(value)

        # Move to next $length + value pair
        index += 2

    return result
def parse_response(data: bytes):
    """
    Parse a RESP response from the server.

    Supports:
    + simple string
    - error
    : integer
    $ bulk string / null
    """

    message = data.decode("utf-8")

    if not message:
        return None

    first = message[0]

    # +OK\r\n
    if first == "+":
        return message[1:].strip()

    # -ERR something\r\n
    if first == "-":
        return f"ERROR: {message[1:].strip()}"

    # :1\r\n
    if first == ":":
        return int(message[1:].strip())

    # $7\r\nmanohar\r\n
    if first == "$":
        parts = message.split("\r\n")

        length = int(parts[0][1:])

        if length == -1:
            return None

        return parts[1]

    raise ValueError("Unknown RESP response type")