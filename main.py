"""Basic multi-threaded web server built with Python sockets.

Phase 2 of the HTTP/2 Server Agent project: accepts concurrent client
connections, parses the request line, and serves static HTML files from the
``public`` directory, returning 404 for missing resources. HTTP/2 framing,
HPACK and multiplexing are covered by the Phase 1 design.
"""

import argparse
import os
import socket
import threading
from datetime import datetime

PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
NOT_FOUND_PAGE = (
    "<h1>404 Not Found</h1>"
    "<p>The requested resource could not be found on this server.</p>"
)


def log(message):
    print(f"[{datetime.now():%H:%M:%S}] {message}", flush=True)


def read_html_file(file_path="index.html"):
    """Return the content of a file in PUBLIC_DIR, or None if it does not exist."""
    full_path = os.path.normpath(os.path.join(PUBLIC_DIR, file_path))
    # Refuse paths that escape the public directory (for example "../secret.txt").
    if not full_path.startswith(PUBLIC_DIR) or not os.path.isfile(full_path):
        return None
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()


class HTTP2Server:
    """Accepts client connections and serves static HTML pages."""

    def __init__(self, host="127.0.0.1", port=8080):
        self.host = host
        self.port = port
        self.server_socket = None
        self.active_connections = 0
        self.lock = threading.Lock()

    def start(self):
        """Listen for incoming connections and handle each one on its own thread."""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        log(f"Server running on http://{self.host}:{self.port}")

        try:
            while True:
                client_socket, client_address = self.server_socket.accept()
                with self.lock:
                    self.active_connections += 1
                log(f"New connection from {client_address[0]}:{client_address[1]} "
                    f"(active: {self.active_connections})")
                threading.Thread(
                    target=self.handle_client, args=(client_socket,), daemon=True
                ).start()
        except KeyboardInterrupt:
            log("Shutting down")
        finally:
            self.server_socket.close()

    def handle_client(self, client_socket):
        """Receive one request from a client and send the response."""
        try:
            data = client_socket.recv(4096)
            if not data:
                return
            url_path = self.parse_url(data)
            if url_path:
                self.handle_request(client_socket, url_path)
            else:
                log("Unknown request format")
                self.send(client_socket, "400 Bad Request", "<h1>400 Bad Request</h1>")
        finally:
            client_socket.close()
            with self.lock:
                self.active_connections -= 1

    @staticmethod
    def parse_url(data):
        """Extract the requested path from the request line; '/' maps to '/index.html'."""
        try:
            request_line = data.decode(errors="ignore").splitlines()[0]
            method, path, _ = request_line.split()
            path = path.split("?", 1)[0]
            log(f"{method} {path}")
            return "/index.html" if path == "/" else path
        except (IndexError, ValueError) as error:
            log(f"Error parsing URL: {error}")
            return None

    def handle_request(self, client_socket, url_path):
        """Serve the requested file, or a 404 page if it does not exist."""
        content = read_html_file(url_path.lstrip("/"))
        if content is None:
            self.send(client_socket, "404 Not Found", NOT_FOUND_PAGE)
        else:
            self.send(client_socket, "200 OK", content)

    @staticmethod
    def send(client_socket, status, body):
        payload = body.encode("utf-8")
        headers = (
            f"HTTP/1.1 {status}\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            f"Content-Length: {len(payload)}\r\n"
            "Connection: close\r\n\r\n"
        )
        try:
            client_socket.sendall(headers.encode("ascii") + payload)
        except OSError as error:
            log(f"Error sending response: {error}")


def start_server(host="127.0.0.1", port=8080):
    HTTP2Server(host, port).start()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Basic multi-threaded web server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    start_server(args.host, args.port)
