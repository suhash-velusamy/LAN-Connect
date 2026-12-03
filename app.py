import socket
from datetime import datetime
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit

# Create the Flask web application
app = Flask(__name__)

# Attach SocketIO using threading mode (simple and works cleanly on Windows)
socketio = SocketIO(app, async_mode="threading")

# Track online users in memory: { request.sid : username }
online_users = {}

# Maximum allowed message length
MAX_MESSAGE_LENGTH = 200


def get_local_ip():
    """Find this computer's local Wi-Fi/LAN IPv4 address."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Asks the OS which local IP routes to the network (no packet is sent)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
    except OSError:
        try:
            ip = socket.gethostbyname(socket.gethostname())
        except OSError:
            ip = "127.0.0.1"
    finally:
        sock.close()
    return ip


@app.route("/")
def index():
    """Serve the single-page join and chat interface."""
    return render_template("index.html")


@socketio.on("join")
def handle_join(data):
    """Validate username, save user in memory, and notify all clients."""
    username = ((data or {}).get("username") or "").strip()

    # Reject empty usernames
    if not username:
        emit("join_error", {"message": "Username cannot be empty."})
        return

    # Reject duplicate usernames (case-insensitive)
    existing_names = [name.lower() for name in online_users.values()]
    if username.lower() in existing_names:
        emit("join_error", {"message": "That username is already taken. Try another."})
        return

    # Store user with their unique Socket.IO session ID
    online_users[request.sid] = username

    # Confirm join to this user only
    emit("join_success", {"username": username})

    # Broadcast updated online users list and system notice to everyone
    emit("update_users", {"users": list(online_users.values())}, broadcast=True)
    emit("system_message", {"text": f"{username} joined"}, broadcast=True)


@socketio.on("send_message")
def handle_message(data):
    """Validate message length on the server and broadcast to everyone."""
    sender = online_users.get(request.sid)
    if not sender:
        emit("message_error", {"message": "Session expired. Please refresh and rejoin."})
        return

    message = ((data or {}).get("message") or "").strip()

    # Block empty messages
    if not message:
        return

    # Enforce 200-character limit on the server
    if len(message) > MAX_MESSAGE_LENGTH:
        emit(
            "message_error",
            {"message": f"Message too long (max {MAX_MESSAGE_LENGTH} characters)."},
        )
        return

    # Format current time as HH:MM
    timestamp = datetime.now().strftime("%H:%M")

    # Broadcast message to all connected clients
    emit(
        "receive_message",
        {"username": sender, "message": message, "time": timestamp},
        broadcast=True,
    )


@socketio.on("disconnect")
def handle_disconnect():
    """Remove disconnected user and broadcast updated list."""
    username = online_users.pop(request.sid, None)
    if username:
        emit("update_users", {"users": list(online_users.values())}, broadcast=True)
        emit("system_message", {"text": f"{username} left"}, broadcast=True)


if __name__ == "__main__":
    local_ip = get_local_ip()
    print("=" * 48)
    print("LAN Connect Server Started!")
    print(f"Local IPv4 Address:      {local_ip}")
    print("Open on this computer:   http://127.0.0.1:5000")
    print(f"Open on other devices:   http://{local_ip}:5000")
    print("=" * 48)

    # Listen on all interfaces (0.0.0.0) port 5000 for LAN access
    socketio.run(app, host="0.0.0.0", port=5000, debug=False, allow_unsafe_werkzeug=True)
