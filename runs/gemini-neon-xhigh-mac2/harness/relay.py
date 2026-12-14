"""Model-host-only CONNECT relay for the Gemini hunt arm (bf06, 14 Dec).
Listens on 127.0.0.1:PORT. Allows CONNECT only to hosts in ALLOW (exact or suffix match);
everything else gets 403. Every request is logged with time, host, verdict.
usage: python3 relay.py PORT LOGFILE [--log-only]"""
import socket, sys, threading, time

PORT, LOG = int(sys.argv[1]), sys.argv[2]
LOG_ONLY = "--log-only" in sys.argv
ALLOW = ("cloudcode-pa.googleapis.com", "www.googleapis.com", "aicode.googleapis.com", "play.googleapis.com", "oauth2.googleapis.com", "accounts.google.com",
         "daily-cloudcode-pa.googleapis.com", "generativelanguage.googleapis.com", "antigravity.google")
lock = threading.Lock()


def log(line):
    with lock, open(LOG, "a") as f:
        f.write("%s %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), line))


def pipe(a, b):
    try:
        while True:
            d = a.recv(65536)
            if not d:
                break
            b.sendall(d)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def handle(c):
    try:
        head = b""
        while b"\r\n\r\n" not in head and len(head) < 16384:
            d = c.recv(4096)
            if not d:
                return
            head += d
        first = head.split(b"\r\n", 1)[0].decode("latin1")
        parts = first.split()
        if len(parts) < 2 or parts[0].upper() != "CONNECT":
            log("REFUSE non-CONNECT " + first[:120])
            c.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            return
        host, _, port = parts[1].rpartition(":")
        ok = any(host == h or host.endswith("." + h) for h in ALLOW)
        log("%s %s:%s" % ("ALLOW" if ok else ("LOGONLY" if LOG_ONLY else "DENY"), host, port))
        if not ok and not LOG_ONLY:
            c.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            return
        u = socket.create_connection((host, int(port or 443)), timeout=30)
        c.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        threading.Thread(target=pipe, args=(u, c), daemon=True).start()
        pipe(c, u)
    except Exception as e:
        log("ERR %r" % e)
    finally:
        try:
            c.close()
        except OSError:
            pass


s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", PORT))
s.listen(64)
log("relay up port=%d log_only=%s" % (PORT, LOG_ONLY))
while True:
    c, _ = s.accept()
    threading.Thread(target=handle, args=(c,), daemon=True).start()
