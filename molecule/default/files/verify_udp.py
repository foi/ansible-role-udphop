"""Check both udphop routes, multiple sessions and binary datagram boundaries."""

import socket
import sys

port = int(sys.argv[1])
for session in range(3):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(5)
        sock.connect(("127.0.0.1", port))
        for size in (1, 64, 1024):
            payload = bytes((i + session) % 256 for i in range(size))
            sock.send(payload)
            response = sock.recv(65535)
            if response != payload:
                raise AssertionError(
                    f"Port {port}, session {session}, size {size}: "
                    f"received {response!r}, expected {payload!r}"
                )
print(f"Port {port}: 9 UDP datagrams echoed correctly")
