import socket
import threading
from pyredisx.monitoring.metrics import MetricsManager
from pyredisx.protocol.resp import parse_array
from pyredisx.storage.engine import StorageEngine
from pyredisx.commands.executor import CommandExecutor
from pyredisx.ttl.manager import TTLManager
from pyredisx.persistence.aof import AOFManager
import os

HOST = os.getenv("PYREDISX_HOST", "127.0.0.1")
PORT = int(os.getenv("PYREDISX_PORT", "6379"))

# One shared database for ALL clients
storage = StorageEngine()
ttl_manager = TTLManager(storage)
# One executor using the same storage
ttl_manager.start_cleanup_thread()
aof_manager = AOFManager()
metrics = MetricsManager()
executor = CommandExecutor(storage,ttl_manager,aof_manager,metrics)

# ---------------------------------
# Recover database from AOF
# ---------------------------------

saved_commands = aof_manager.load_commands()

print(
    f"Recovering {len(saved_commands)} commands from AOF..."
)

for command_parts in saved_commands:

    executor.execute(
        command_parts,
        replay=True
    )

print("AOF recovery complete")
ttl_manager.start_cleanup_thread()

def handle_client(client_socket, client_address):
    """
    Handles one connected client.

    Each client runs this function in its own thread.
    """

    print(f"Client connected: {client_address}")
    metrics.client_connected()

    try:
        while True:
            data = client_socket.recv(1024)

            if not data:
                print(f"Client disconnected: {client_address}")
                break

            print(f"[{client_address}] Received: {repr(data)}")

            try:
                command_parts = parse_array(data)

                print(
                    f"[{client_address}] "
                    f"Parsed: {command_parts}"
                )

                response = executor.execute(command_parts)
                metrics.command_executed()

                client_socket.sendall(
                    response.encode("utf-8")
                )

            except ValueError as error:
                error_response = f"-ERR {error}\r\n"

                client_socket.sendall(
                    error_response.encode("utf-8")
                )

    finally:
        metrics.client_disconnected()
        client_socket.close()


# Create main listening socket
server_socket = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

server_socket.bind((HOST, PORT))

server_socket.listen()

print(f"PyRedisX server listening on {HOST}:{PORT}")


# Main server thread keeps accepting clients
while True:

    client_socket, client_address = server_socket.accept()

    # New thread for this client
    thread = threading.Thread(
        target=handle_client,
        args=(client_socket, client_address)
    )

    thread.start()

    print(
        f"Active client threads: "
        f"{threading.active_count() - 1}"
    )