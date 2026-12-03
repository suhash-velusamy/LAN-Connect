# LAN Connect

**LAN Connect** is a lightweight, real-time group chat web application built with **Python**, **Flask**, and **Flask-SocketIO**. It works across computers and phones connected to the same Wi-Fi or LAN without needing internet access or a database.

## Features

- **Join Screen:** Enter a username to join. Empty names and duplicate names (case-insensitive, e.g., `Rahul` vs `rahul`) are rejected.
- **Real-Time Group Chat:** Messages appear immediately on all connected devices with sender name and `HH:MM` timestamp, and auto-scroll to the latest message.
- **Online Users Sidebar:** Shows all currently connected users and the live count, updating automatically on join and disconnect.
- **System Notifications:** Centered messages such as `Rahul joined` and `Priya left`.
- **Keyboard Friendly & Safe:** Press **Enter** to send. Empty messages are blocked, messages are limited to **200 characters** on the server, and all text is rendered with `textContent` (never `innerHTML`) to prevent XSS attacks.
- **Offline Ready:** Uses a locally stored `static/socket.io.min.js` (v4.7.5) so it works on an isolated LAN with no internet connection.
- **Clean Blue & White UI:** Own messages appear on the right (blue), others on the left (white), system notices centered, and layout adapts for mobile screens.

## Folder Structure

```text
LAN_Connect/
├── app.py
├── requirements.txt
├── README.md
├── REPORT.md
├── DEMO_AND_VIVA.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    ├── script.js
    └── socket.io.min.js
```

## Installation (Windows / VS Code)

Open the project folder in VS Code and run these commands in PowerShell:

```powershell
# 1. Create a virtual environment (only needed once)
python -m venv venv

# 2. Activate the virtual environment
.\venv\Scripts\Activate.ps1

# 3. Install required Python libraries
pip install -r requirements.txt
```

> If PowerShell blocks script execution (`Activate.ps1`), run this once:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

## How to Run

With the virtual environment active, start the server:

```powershell
python app.py
```

When the server starts, it prints your local IPv4 address and both URLs:

```text
================================================
LAN Connect Server Started!
Local IPv4 Address:      10.119.136.233
Open on this computer:   http://127.0.0.1:5000
Open on other devices:   http://10.119.136.233:5000
================================================
```

*(Press `Ctrl + C` in the terminal to stop the server.)*

## How to Connect from a Second Device

1. Connect both the server PC and the second device (laptop or phone) to the **same Wi-Fi router or LAN switch**.
2. Allow TCP port `5000` in Windows Defender Firewall (run PowerShell **as Administrator**):
   ```powershell
   New-NetFirewallRule -DisplayName "LAN Connect Port 5000" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow
   ```
3. On the second device, open a browser and visit the LAN URL printed by `app.py` (for example, `http://10.119.136.233:5000`).

## Troubleshooting

- **Second device shows "This site can't be reached" / Connection timed out:**
  Windows Firewall is likely blocking port `5000`. Run the `New-NetFirewallRule` command above as Administrator, or temporarily verify your rule in **Windows Defender Firewall → Advanced settings → Inbound Rules**.
- **Network profile is set to Public instead of Private:**
  Windows applies stricter firewall rules on **Public** networks. Go to **Settings → Network & internet → Wi-Fi → Properties** and switch **Network profile type** to **Private**.
- **Wrong IP address or IP changed after reconnecting:**
  DHCP can assign a new IP when you reconnect to Wi-Fi. Run `ipconfig` in PowerShell and check the **IPv4 Address** under **Wireless LAN adapter Wi-Fi** (or **Ethernet adapter**), or read the address printed when `python app.py` starts.
- **Wi-Fi AP Isolation / Client Isolation enabled:**
  College Wi-Fi, public hotspots, and some guest routers enable **AP (Client) Isolation**, which stops wireless devices from talking to each other. Use a personal Wi-Fi router or mobile hotspot without client isolation for your demo.
