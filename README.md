# HTTP/2 Server Agent

A web server written from raw Python sockets, built in phases toward an HTTP/2 implementation that follows RFC 7540 (HTTP/2) and RFC 7541 (HPACK header compression). This repository contains the system design and the working Phase 2 server.

| | |
|---|---|
| Course | CSE351 Computer Networks, Ain Shams University |
| Term | Fall 2024 |
| Language | Python 3 (standard library only) |
| Type | Team project, 3 members |

## Project phases

| Phase | Deliverable | Status |
|---|---|---|
| 1. Planning and design | Architecture, protocol workflow and component design for an RFC 7540/7541 server | Complete ([design document](docs/phase-1-design.pdf)) |
| 2. Basic client-server setup | Multi-threaded socket server that serves static pages to standard browsers | Complete (this code) |
| 3. Feature extension | Binary framing, stream multiplexing, HPACK, server push | Designed in Phase 1 |
| 4. Optimisation | Performance and scalability testing | Designed in Phase 1 |

## Phase 2 server

- Accepts connections on a TCP socket and handles each client on its own thread.
- Parses the request line and maps `/` to `/index.html`.
- Serves HTML files from `public/` with `200 OK`, and returns `404 Not Found` for missing files and `400 Bad Request` for malformed requests.
- Rejects paths that try to leave the `public/` directory.
- Logs every connection and request to the console with the number of active connections.

## Phase 1 design

The design splits the server into modules that map onto the HTTP/2 specification:

| Component | Responsibility |
|---|---|
| Frame parser | Reads the 9-byte frame header (24-bit length, 8-bit type, 8-bit flags, 31-bit stream ID) and routes HEADERS, DATA and SETTINGS frames |
| Stream manager | Creates streams with unique IDs, tracks the idle / open / half-closed / closed states, applies PRIORITY frames and raises stream errors |
| HPACK module | Header compression and decompression with the static and dynamic tables from RFC 7541 |
| Request processor | Handles GET and POST and builds HTML or JSON responses |
| Error handler | Detects protocol violations and sends HTTP/2 error codes such as PROTOCOL_ERROR and STREAM_CLOSED |

The full architecture diagram and the frame and stream workflows are in the [Phase 1 design document](docs/phase-1-design.pdf).

## Run

```sh
python main.py                 # http://127.0.0.1:8080
python main.py --port 9000     # custom port
```

Open `http://127.0.0.1:8080` in a browser, or:

```sh
curl -i http://127.0.0.1:8080/
curl -i http://127.0.0.1:8080/missing.html     # 404
```

## Repository structure

```
main.py        server (HTTP2Server class, request parsing, responses)
public/        static pages served by the server
docs/          Phase 1 design document and Phase 2 report
```

## Team

Ahmed Ehab El-Baramony, Ahmed Mohamed Mostafa, Ahmed El-Henawy.

## Note on the source code

The original source files were lost after the course ended. `main.py` was rebuilt from the code listings in the [Phase 2 report](docs/phase-2-basic-server.pdf), with a fix to the 404 handling and a guard against path traversal.
