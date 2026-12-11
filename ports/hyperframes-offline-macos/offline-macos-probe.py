import errno
import json
import socket

results = {}
for address, family in (("192.0.2.1", socket.AF_INET), ("2001:db8::1", socket.AF_INET6)):
    with socket.socket(family, socket.SOCK_STREAM) as probe:
        probe.settimeout(0.3)
        try:
            probe.connect((address, 443))
        except OSError as exc:
            results[address] = {"errno": exc.errno, "denied": exc.errno in {errno.EPERM, errno.EACCES}}
        else:
            results[address] = {"denied": False}

with socket.create_server(("127.0.0.1", 0)) as server:
    with socket.create_connection(server.getsockname(), timeout=0.3) as client:
        conn, _ = server.accept()
        with conn:
            client.sendall(b"loopback")
            results["loopback"] = conn.recv(8) == b"loopback"

print(json.dumps(results, indent=2))
assert results["loopback"] and all(results[ip]["denied"] for ip in ("192.0.2.1", "2001:db8::1"))
