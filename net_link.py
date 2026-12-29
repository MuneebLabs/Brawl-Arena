import json
import socket
import threading


class NetSession:
    def __init__(self):
        self.conn = None
        self.is_host = False
        self.connected = False
        self.latest_msg = None
        self._lock = threading.Lock()

    def start_host(self, port=5555):
        self.is_host = True
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("0.0.0.0", port))
        srv.listen(1)

        def accept_worker():
            conn, _ = srv.accept()
            conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.conn = conn
            self.connected = True
            self._recv_loop()

        threading.Thread(target=accept_worker, daemon=True).start()

    def connect_client(self, host_ip, port=5555):
        self.is_host = False
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        sock.connect((host_ip, port))
        self.conn = sock
        self.connected = True
        threading.Thread(target=self._recv_loop, daemon=True).start()

    def send(self, payload_dict):
        if not self.connected or not self.conn:
            return
        try:
            raw = (json.dumps(payload_dict) + "\n").encode("utf-8")
            self.conn.sendall(raw)
        except OSError:
            self.connected = False

    def pop_latest(self):
        with self._lock:
            msg = self.latest_msg
            self.latest_msg = None
            return msg

    def _recv_loop(self):
        buf = ""
        try:
            while self.connected:
                chunk = self.conn.recv(4096).decode("utf-8")
                if not chunk:
                    break
                buf += chunk
                while "\n" in buf:
                    line, buf = buf.split("\n", 1)
                    if line.strip():
                        parsed = json.loads(line)
                        with self._lock:
                            self.latest_msg = parsed
        except OSError:
            pass
        finally:
            self.connected = False