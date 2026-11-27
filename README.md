# 📺 CastTV

**CastTV** is a lightweight, low-latency screen-casting application designed to stream your laptop's display directly to an Android TV or smartphone over a local Wi-Fi network. 

Built completely from scratch with Python, it bypasses the need for external hardware (like Chromecasts) by acting as a local web server and broadcasting its presence on the network.

---

## ✨ Features

*   **Auto-Discovery:** Uses mDNS (Zeroconf) to automatically broadcast the server to the network, allowing the TV app to find the laptop without typing IP addresses.
*   **PIN Authentication:** Secure connection handshake requiring a 4-digit PIN displayed on the host laptop.
*   **Real-Time Video Streaming:** Utilizes OpenCV and `mss` to capture the screen and stream it via MJPEG at ~30 FPS.
*   **Live Cursor Overlay:** Injects a custom-rendered mouse cursor directly into the video stream so viewers can see exactly where the presenter is pointing.
*   **Smart Controller GUI:** A built-in Tkinter desktop launcher that starts/stops the server, monitors CPU/RAM usage, and lists connected devices in real-time.
*   **Keep-Awake:** Automatically prevents the host laptop from going to sleep or showing a screensaver while casting.
*   **Cross-Platform Client:** The receiver app is built with Kivy and packaged for Android using Buildozer.

---

## 🏗️ Architecture

The project is split into two main components:

1.  **The Server (`server.py`):** Runs on the laptop. It uses `Flask` to serve an MJPEG video feed, `mss` to grab the screen, and `Zeroconf` to broadcast the `_cast._tcp` service.
2.  **The Client (`main.py`):** An Android app built with `Kivy`. It scans the Wi-Fi network for the Zeroconf broadcast, prompts the user for the PIN, and opens a native Android `WebView` to display the stream.

---

## 🛠️ Technologies Used

*   **Backend / Networking:** Python, Flask, Zeroconf, Socket
*   **Video Processing:** OpenCV (`cv2`), `mss` (Screen capture)
*   **Desktop GUI:** Tkinter, psutil
*   **Mobile Client:** Kivy, Buildozer, Jnius (Android bridging)

---

## 🚀 Getting Started (Host Laptop)

### Prerequisites
You will need Python 3.8+ installed on your Linux machine.

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/Vinnias-3/CastTV.git
   cd CastTV

bash
python3 -m venv venv
source venv/bin/activate
Install the dependencies:

bash
pip install flask mss opencv-python numpy zeroconf psutil python-xlib
Usage
Run the desktop launcher:

bash
python3 launcher.py
Click the ▶ START button.

Note the IP Address and PIN displayed on the screen.

Open the CastTV app on your Android TV/Phone, enter the PIN, and start casting!

(Note: Ensure port 8080 is open on your firewall: sudo ufw allow 8080/tcp)

📸 Screenshots
(Add a screenshot of your Tkinter Launcher and TV screen here!)

text

### 🖼️ Don't forget the screenshots!
Once you paste this in, scroll down to the bottom of the GitHub page and click "Edit file" again to replace the `*(Add a screenshot...)*` text with actual images. You can drag and drop the screenshot from your `screenshots` folder directly into the GitHub text editor, and it will generate the Markdown code for you!

Let me know when it's done. What's the next project in your portfolio?
   
