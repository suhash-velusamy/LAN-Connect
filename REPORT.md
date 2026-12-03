# Project Report: LAN Connect — Local Area Network Group Chat

---

## 1. Abstract

**LAN Connect** is a simple, real-time multi-user group chat application built for a Local Area Network (LAN) using Python, Flask, Flask-SocketIO, HTML, CSS, and plain JavaScript. One computer acts as the central WebSocket server, and any device on the same Wi-Fi or Ethernet network can join through a web browser using the server's local IPv4 address and port `5000`. The system stores active users in memory without a database, enforces server-side input validation, and prevents Cross-Site Scripting (XSS) using safe DOM text rendering.

---

## 2. Problem Statement

In classrooms, labs, and small offices, users on the same local network often need a quick way to share short text messages without relying on external internet services, cloud accounts, or installing dedicated desktop chat software. Standard HTTP web pages also require manual refreshing or repeated polling to show new messages, which creates delay and unnecessary network traffic.

---

## 3. Objectives

- Build a lightweight client-server group chat application that runs on a local Wi-Fi or LAN.
- Achieve instant, two-way real-time messaging using WebSockets (`Flask-SocketIO`).
- Enforce clean validation rules on the server: reject empty/duplicate usernames and block messages over 200 characters.
- Maintain a live online-users list with count and join/leave system notifications.
- Prevent XSS vulnerabilities by rendering all user-supplied text via `textContent`.
- Keep the application usable completely offline on a LAN by bundling `socket.io.min.js` locally.

---

## 4. Existing System vs. Proposed System

| Aspect | Existing System (Traditional HTTP / Internet Chat) | Proposed System (LAN Connect) |
|---|---|---|
| **Internet Dependency** | Requires active internet & external servers | Works completely inside a local Wi-Fi/LAN |
| **Update Mechanism** | Manual page refresh or HTTP polling | Instant push via persistent WebSocket connection |
| **Setup & Accounts** | Requires sign-up, passwords, or app install | Zero installation for clients; open browser & enter name |
| **Privacy / Data Storage** | Stored on third-party cloud databases | Kept strictly in server RAM; cleared when server stops |

---

## 5. Hardware and Software Requirements

### Hardware Requirements
- **Server Machine:** Any Windows/Linux/macOS PC or laptop (Dual-core CPU, 4 GB RAM, Wi-Fi or Ethernet adapter).
- **Client Devices:** Any laptop, desktop, or smartphone with a modern web browser on the same LAN.
- **Network:** Wi-Fi router, mobile hotspot, or Ethernet LAN switch.

### Software Requirements
- **Operating System:** Windows 10 / 11 (tested on Windows).
- **Programming Language:** Python 3.x (tested with Python 3.13).
- **Backend Libraries:** `Flask` (3.1.3), `Flask-SocketIO` (5.7.2), `simple-websocket` (1.1.0).
- **Frontend Technologies:** HTML5, CSS3, Vanilla JavaScript, local `socket.io.min.js` (v4.7.5).

---

## 6. System Architecture

```text
+-----------------------+       HTTP (Initial Load)        +------------------------------+
|  Client Browser 1     | -------------------------------> |                              |
|  (e.g., Rahul)        | <==============================> |  Flask + Flask-SocketIO      |
|  http://10.119.x.x    |       WebSocket (Bidirectional)  |  Server (app.py)             |
+-----------------------+                                  |  Host: 0.0.0.0  Port: 5000   |
                                                           |                              |
+-----------------------+       WebSocket (Bidirectional)  |  In-Memory Store:            |
|  Client Browser 2     | <==============================> |  online_users = {sid: name}  |
|  (e.g., Priya)        |                                  |                              |
+-----------------------+                                  +------------------------------+
```

---

## 7. Data Flow Diagram (Level 0 DFD)

```text
+----------+    Username / Chat Message     +------------------+    Broadcast Message /      +----------+
|          | -----------------------------> |                  |    User List / System Notice |          |
|  User 1  |                                |   LAN Connect    | ---------------------------> |  User 2  |
| (Client) | <----------------------------- |   Server (0.0)   | <--------------------------- | (Client) |
+----------+    Broadcast / Error / Users   +------------------+    Username / Chat Message   +----------+
```

---

## 8. Use Case Diagram

```text
                       +--------------------------------------+
                       |             LAN Connect              |
                       |                                      |
   +--------+          |   ( Enter Unique Username & Join )   |
   |        | -------->|                                      |
   |        |          |   ( View Online Users & Count )      |
   |  Chat  | -------->|                                      |
   |  User  |          |   ( Send Group Chat Message )        |
   |        | -------->|                                      |
   |        |          |   ( Receive Real-Time Messages )     |
   |        | -------->|                                      |
   |        |          |   ( Leave Chat / Disconnect )        |
   +--------+ -------->|                                      |
                       +--------------------------------------+
```

---

## 9. Module Description

1. **Server Module (`app.py`):**
   - `get_local_ip()`: Uses a UDP socket probe to detect the server's LAN IPv4 address for display at startup.
   - `index()`: Serves `templates/index.html` over HTTP `GET /`.
   - `handle_join(data)`: Validates that the username is non-empty and unique (case-insensitive), stores `{request.sid: username}` in `online_users`, confirms login to the sender, and broadcasts the updated user list and `"<name> joined"` system message.
   - `handle_message(data)`: Verifies the sender exists, ignores blank messages, enforces the 200-character server limit, attaches an `HH:MM` timestamp, and broadcasts `receive_message` to all clients.
   - `handle_disconnect()`: Removes the user from `online_users` and broadcasts the updated list plus `"<name> left"`.
2. **User Interface Module (`templates/index.html` & `static/style.css`):**
   - Combines the Join screen and Chat screen in one HTML file and styles them with a responsive blue-and-white Flexbox layout (own messages right-aligned in blue, others left-aligned in white, system messages centered).
3. **Client Logic Module (`static/script.js` & `static/socket.io.min.js`):**
   - Connects via local Socket.IO v4.7.5, emits `join` and `send_message` events, handles Enter-key form submission, auto-scrolls the message list, and constructs all DOM elements using `textContent`.

---

## 10. Networking Concepts & Where Each Appears in the Code

| Concept | Definition | Where It Appears in LAN Connect |
|---|---|---|
| **LAN (Local Area Network)** | Network connecting devices in a small area (Wi-Fi/Ethernet). | All devices connect to the same Wi-Fi/LAN to reach `http://<LAN-IP>:5000`. |
| **Client-Server Model** | Central server manages state/routing; clients request and display data. | `app.py` is the server; browsers running `index.html` + `script.js` are clients. |
| **IP Address** | Unique numerical address identifying a device on a network. | `get_local_ip()` in `app.py` discovers the host IPv4 (`10.119.136.233`); `0.0.0.0` binds all interfaces. |
| **Port Number** | Number identifying a specific application process on a host. | `socketio.run(app, host="0.0.0.0", port=5000, ...)` listens on TCP port `5000`. |
| **TCP/IP** | Reliable, ordered transport (TCP) + packet addressing (IP). | Carries both the initial HTTP page load and the persistent WebSocket stream. |
| **Sockets** | Software endpoint (`IP + Port`) for network I/O. | `socket.socket(AF_INET, SOCK_DGRAM)` in `get_local_ip()`, and per-client `request.sid` sessions. |
| **WebSocket** | Full-duplex, persistent protocol upgraded from HTTP. | `SocketIO(app, async_mode="threading")` on server and `const socket = io()` in `script.js`. |

---

## 11. Testing Table (Actual Verification Results)

> **Environment Note:** Tests 1–4 and 6–9 were executed live against `http://127.0.0.1:5000` over real HTTP GET requests and real TCP WebSocket (`EIO=4`) connections using two concurrent clients (`Rahul` and `Priya`). Automated Chrome UI execution via the browser tool was **Blocked** because Chrome remote debugging (`DevToolsActivePort`) was not active on the host machine, so live visual browser rendering (including Test 5 alignment in Chrome) requires manual browser inspection.

| # | Test Case | Verification Method | Actual Result | Status |
|---|---|---|---|---|
| 1 | Empty username is rejected | Live WebSocket client sent `"   "` on `join` | Server returned `join_error`: `"Username cannot be empty."` | **PASS** (Server/WS) |
| 2 | Duplicate username (`Rahul` vs `rahul`) rejected | Client 1 joined as `Rahul`; Client 2 sent `rahul` | Server returned `join_error`: `"That username is already taken. Try another."` | **PASS** (Server/WS) |
| 3 | Both users see `"<name> joined"` & online count | Client 2 joined as `Priya` | Both clients received `system_message: "Priya joined"` and `update_users: ["Rahul", "Priya"]` (count = 2) | **PASS** (Server/WS) |
| 4 | Message appears instantly with `HH:MM` time | Client 1 sent `"Hello from Rahul"` | Client 2 received `receive_message` with `username="Rahul"`, `time="23:36"` | **PASS** (Server/WS) |
| 5 | Own message right (blue), other left (white) | Inspected `style.css` & `script.js`; Chrome tool blocked | CSS `.message-row.own` (`flex-end`, `#2563eb`) & `.other` (`flex-start`, `#ffffff`) verified in code; live Chrome check blocked by missing `DevToolsActivePort` | **BLOCKED** (Browser UI) |
| 6 | Empty message is not sent | Client 1 sent `"   "` on `send_message` | No `receive_message` broadcast to either client | **PASS** (Server/WS) |
| 7 | 201-character message rejected by server | Client 1 sent `"a" * 201` | Server emitted `message_error`: `"Message too long (max 200 characters)."` and blocked broadcast | **PASS** (Server/WS) |
| 8 | `<script>alert(1)</script>` shown as plain text | Client 1 sent payload; checked `script.js` served at `/static/script.js` | Server relayed literal text; `script.js` uses `textContent` only (zero `.innerHTML`) | **PASS** (Server/Code) |
| 9 | Closing one tab shows `"<name> left"` & count drops | Closed Client 2 (`Priya`) WebSocket | Client 1 received `system_message: "Priya left"` and `update_users: ["Rahul"]` (count = 1) | **PASS** (Server/WS) |

---

## 12. Advantages

- Very simple codebase (~115 lines of Python, ~105 lines of JavaScript) easy for beginners to understand.
- Works completely offline on any local Wi-Fi or LAN without internet access.
- Cross-platform client support: works on Windows, macOS, Linux, Android, and iOS browsers.
- Protects against basic abuse (empty messages, duplicate names, >200-char spam, and XSS scripts).

---

## 13. Limitations

- Chat history and user lists are stored in RAM only and vanish when the server stops.
- Works only on the same LAN/subnet (not across the internet without port forwarding).
- No password authentication, private 1-on-1 rooms, or file/image sharing.

---

## 14. Future Enhancements

- Add optional SQLite storage to keep recent message history across server restarts.
- Support multiple chat rooms using Socket.IO `join_room` / `leave_room`.
- Add a typing indicator (`"<name> is typing..."`) and dark mode toggle.

---

## 15. Conclusion

**LAN Connect** successfully demonstrates core Computer Networks concepts—IP addressing, ports, TCP/IP, client-server architecture, sockets, and full-duplex WebSockets—in a practical, easy-to-maintain Python web application.
