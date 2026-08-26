import os
import socket

from pyredisx.protocol.resp import (
    encode_array,
    parse_response
)


class PyRedisClient:

    def __init__(self):

        self.host = os.getenv(
            "REDIS_HOST",
            "127.0.0.1"
        )

        self.port = int(
            os.getenv(
                "REDIS_PORT",
                "6379"
            )
        )

    def execute(self, command_parts):

        client_socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        try:
            client_socket.connect(
                (self.host, self.port)
            )

            request = encode_array(
                command_parts
            )

            client_socket.sendall(
                request.encode("utf-8")
            )

            response = client_socket.recv(
                4096
            )

            return parse_response(
                response
            )

        finally:
            client_socket.close()