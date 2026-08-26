import socket

# Import our RESP encoder
from pyredisx.protocol.resp import encode_array, parse_response


HOST = "127.0.0.1"
PORT = 6379


# 1. Create TCP socket
client_socket = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)


# 2. Connect to PyRedisX server
client_socket.connect((HOST, PORT))

print(f"Connected to server {HOST}:{PORT}")


while True:

    # 3. Take command from user
    message = input("> ")

    if message.lower() == "exit":
        break

    # 4. Split command into parts
    parts = message.split()

    # Example:
    # "SET name manohar"
    #
    # becomes:
    # ["SET", "name", "manohar"]


    # 5. Convert command into RESP
    resp_message = encode_array(parts)

    print(f"RESP being sent: {repr(resp_message)}")


    # 6. Convert string → bytes and send through TCP
    client_socket.sendall(
        resp_message.encode("utf-8")
    )


    # 7. Wait for server response
    response = client_socket.recv(1024)
    parsed_response = parse_response(response)
    if parsed_response is None:
        print("(nil)")
    else:
        print(parsed_response)

client_socket.close()

print("Disconnected from server")