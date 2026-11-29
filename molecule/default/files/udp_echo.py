"""Echo UDP datagrams without interpreting their contents."""

import socket

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
    sock.bind(("127.0.0.1", 19010))
    while True:
        payload, peer = sock.recvfrom(65535)
        sock.sendto(payload, peer)
