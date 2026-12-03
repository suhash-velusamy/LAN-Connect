# Demo Script & Viva Preparation — LAN Connect

---

## Part 1: 5-Minute Live Demo Script for Your Teacher

### Minute 0:00 – 1:00 | Introduce the Project & Architecture
- **Say:** *"Good morning Sir/Ma'am. My Computer Networks mini project is **LAN Connect**, a real-time group chat application that works over a local Wi-Fi or LAN without needing internet or a database."*
- **Show:** Open `app.py` in VS Code and point out:
  - `Flask` + `Flask-SocketIO` (`async_mode="threading"`)
  - `online_users = {}` dictionary mapping `{ request.sid : username }`
  - `host="0.0.0.0"` and `port=5000`
- **Start the server** in VS Code terminal:
  ```powershell
  .\venv\Scripts\Activate.ps1
  python app.py
  ```
- Point to the terminal output showing your local IPv4 address (`http://10.119.136.233:5000`) and localhost (`http://127.0.0.1:5000`).

### Minute 1:00 – 2:00 | Show Join Validation & Online Users List
- **Action:** Open `http://127.0.0.1:5000` in **Browser Tab 1** and also open `http://<your-IPv4>:5000` on a **second laptop or phone** (or Browser Tab 2).
- **Show Validation:**
  1. Click **Join Chat** with an empty box → show `"Username cannot be empty."`
  2. Join as `Rahul` in Tab 1 → chat screen opens, sidebar shows `Online (1)`.
  3. Try joining as `rahul` (lowercase) in Tab 2 → show duplicate rejection.
  4. Join as `Priya` in Tab 2 → both screens show centered `"Priya joined"` and `Online (2)`.

### Minute 2:00 – 3:30 | Show Real-Time Messaging, Alignment & Security
- **Action:**
  1. Type `"Hello everyone!"` in Tab 1 and press **Enter** → point out instant arrival on Tab 2 with `Rahul • HH:MM`, blue bubble on the right for Rahul, white bubble on the left for Priya.
  2. Press **Enter** on an empty input → nothing is sent.
  3. Type `<script>alert(1)</script>` and send → show it prints safely as plain text with **no alert popup** (explain `textContent` vs `innerHTML` in `script.js`).
  4. Mention the 200-character limit checked inside `handle_message()` in `app.py`.

### Minute 3:30 – 4:30 | Show Disconnect Handling & Offline Capability
- **Action:** Close Tab 2 (`Priya`).
- **Show:** Tab 1 immediately displays `"Priya left"` and the sidebar count drops from `2` to `1`.
- **Highlight:** Point to `static/socket.io.min.js` and explain that even if the Wi-Fi router has no internet access, the app still works completely on the LAN.

### Minute 4:30 – 5:00 | Wrap Up Networking Concepts
- **Say:** *"To summarize, this project uses Client-Server architecture over TCP/IP: HTTP loads the initial HTML/CSS/JS on port 5000, and then upgrades to a full-duplex WebSocket connection so all LAN clients communicate in real time."*

---

## Part 2: 15 Viva Questions & Short Answers

1. **Q: What is a LAN, and why does your project only work on one?**
   **A:** A LAN (Local Area Network) connects devices in a small area like a home or lab. Our server uses a private IPv4 address (`10.x.x.x` or `192.168.x.x`), which routers do not route onto the public internet.

2. **Q: Why did you pass `host="0.0.0.0"` instead of `127.0.0.1` in `socketio.run()`?**
   **A:** `127.0.0.1` only accepts connections from the same PC. `0.0.0.0` binds the server to all network interfaces (Wi-Fi, Ethernet, and loopback) so other LAN devices can connect.

3. **Q: What is the role of port `5000`?**
   **A:** The IP address identifies the computer, while port `5000` identifies our specific Flask application running on that computer so the OS delivers incoming packets to `app.py`.

4. **Q: What is the difference between HTTP and WebSocket?**
   **A:** HTTP is one-way request-response (client asks, server replies, connection closes). WebSocket upgrades an HTTP connection into a persistent, full-duplex channel where server and client can send messages anytime.

5. **Q: Which Transport Layer protocol is used here—TCP or UDP?**
   **A:** TCP, because both HTTP and WebSockets require reliable, ordered, error-checked delivery of chat messages.

6. **Q: Why does `get_local_ip()` use `socket.SOCK_DGRAM` (UDP) just to find the IP?**
   **A:** Calling `connect()` on a UDP socket does not send any network packet—it just asks the OS routing table which local network interface would be used to reach the outside, returning that interface's IPv4 address.

7. **Q: How does the server identify each connected browser tab?**
   **A:** Flask-SocketIO assigns each connection a unique session ID (`request.sid`). We store `{ request.sid : username }` in the `online_users` dictionary.

8. **Q: Why did you choose `async_mode="threading"`?**
   **A:** It uses Python's standard threads along with `simple-websocket`, avoiding compatibility and C-compiler issues that `eventlet` or `gevent` can have on Windows and newer Python versions.

9. **Q: What does `broadcast=True` do in `emit()`?**
   **A:** Without `broadcast=True`, `emit()` replies only to the client that triggered the event. With `broadcast=True`, the server sends the event to every connected client.

10. **Q: Why did you store `socket.io.min.js` inside `static/` instead of using a CDN link?**
    **A:** A CDN requires internet access. Bundling `socket.io.min.js` locally allows the chat app to work on an offline Wi-Fi router or lab LAN.

11. **Q: Why check the 200-character limit in `app.py` if `index.html` already has `maxlength="200"`?**
    **A:** Client-side HTML attributes can be removed or modified using browser DevTools. Server-side validation cannot be bypassed by users.

12. **Q: How do you prevent XSS (Cross-Site Scripting) attacks?**
    **A:** In `static/script.js`, we insert usernames and messages using `element.textContent` instead of `innerHTML`, so HTML tags like `<script>alert(1)</script>` are treated strictly as plain text.

13. **Q: Why does the duplicate username check use `.lower()`?**
    **A:** To make the check case-insensitive so `Rahul` and `rahul` cannot impersonate each other in the same chat room.

14. **Q: Why did we need to allow TCP port `5000` in Windows Defender Firewall?**
    **A:** Windows Firewall blocks incoming connections from other devices by default. Allowing inbound TCP port `5000` lets LAN clients reach the Flask server.

15. **Q: What happens when a user closes their browser tab?**
    **A:** The WebSocket closes, triggering `@socketio.on("disconnect")` in `app.py`. The server removes `request.sid` from `online_users`, broadcasts the updated user list, and sends `"<name> left"`.
