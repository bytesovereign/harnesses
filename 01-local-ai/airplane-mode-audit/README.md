# Airplane mode audit

Sample one local process with `ss` (Linux iproute2) or `lsof` (Linux/macOS).
Run as the process owner. Pass its PID and an optional sample count (default 10).

```sh
./audit_egress.sh "$PID" 30 | tee sockets.log
BACKEND=lsof ./audit_egress.sh "$PID" 5
```

Run once online and repeat the same task disconnected. Each sample logs candidate
outbound TCP peers and connected UDP peers on port 53, then waits a second.
Port 53 is a DNS hint. TCP local ports with a visible listener on this PID are
excluded to reduce inbound traffic. Direction is inferred. Loopback stays visible.

Snapshots can miss short connections, unconnected UDP, subprocesses and system
resolvers. Encrypted DNS cannot be identified reliably. An empty log does not
prove isolation. Keep endpoint logs private.
