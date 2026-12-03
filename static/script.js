// Connect to the Flask-SocketIO server that served this page
const socket = io();

// Grab HTML elements
const joinScreen = document.getElementById("join-screen");
const chatScreen = document.getElementById("chat-screen");
const joinForm = document.getElementById("join-form");
const usernameInput = document.getElementById("username-input");
const joinError = document.getElementById("join-error");

const currentUserEl = document.getElementById("current-user");
const userCountEl = document.getElementById("user-count");
const usersListEl = document.getElementById("users-list");
const chatMessagesEl = document.getElementById("chat-messages");
const messageForm = document.getElementById("message-form");
const messageInput = document.getElementById("message-input");
const messageError = document.getElementById("message-error");

let myUsername = "";

// 1. Handle Join Form Submit
joinForm.addEventListener("submit", (event) => {
    event.preventDefault();
    joinError.textContent = "";

    const username = usernameInput.value.trim();

    // Ask the server to validate and join (server also rejects empty/duplicate)
    socket.emit("join", { username: username });
});

// Server rejected the username (empty or duplicate)
socket.on("join_error", (data) => {
    joinError.textContent = data.message;
});

// Server accepted the username -> switch to chat screen
socket.on("join_success", (data) => {
    myUsername = data.username;
    currentUserEl.textContent = myUsername;

    joinScreen.classList.add("hidden");
    chatScreen.classList.remove("hidden");
    messageInput.focus();
});

// 2. Update Online Users Sidebar
socket.on("update_users", (data) => {
    const users = data.users;
    userCountEl.textContent = users.length;

    // Clear old list safely
    usersListEl.replaceChildren();

    // Add each username using textContent to prevent XSS
    users.forEach((user) => {
        const li = document.createElement("li");
        li.textContent = user;
        usersListEl.appendChild(li);
    });
});

// 3. Handle Sending Messages (Enter key or Send button)
messageForm.addEventListener("submit", (event) => {
    event.preventDefault();
    messageError.textContent = "";

    const message = messageInput.value.trim();
    if (!message) {
        return; // Block empty messages
    }

    socket.emit("send_message", { message: message });
    messageInput.value = "";
    messageInput.focus();
});

// Show server-side message error (e.g., over 200 characters)
socket.on("message_error", (data) => {
    messageError.textContent = data.message;
});

// 4. Display Incoming Chat Messages Safely (XSS-safe using textContent)
socket.on("receive_message", (data) => {
    const isOwn = data.username === myUsername;

    const row = document.createElement("div");
    row.classList.add("message-row", isOwn ? "own" : "other");

    const meta = document.createElement("div");
    meta.classList.add("message-meta");
    meta.textContent = `${data.username} • ${data.time}`;

    const bubble = document.createElement("div");
    bubble.classList.add("bubble");
    bubble.textContent = data.message; // Never use innerHTML!

    row.appendChild(meta);
    row.appendChild(bubble);
    chatMessagesEl.appendChild(row);

    // Auto-scroll to newest message
    chatMessagesEl.scrollTop = chatMessagesEl.scrollHeight;
});

// 5. Display Centered System Messages ("Rahul joined" / "Rahul left")
socket.on("system_message", (data) => {
    const row = document.createElement("div");
    row.classList.add("message-row", "system");

    const pill = document.createElement("div");
    pill.classList.add("system-pill");
    pill.textContent = data.text;

    row.appendChild(pill);
    chatMessagesEl.appendChild(row);

    chatMessagesEl.scrollTop = chatMessagesEl.scrollHeight;
});
