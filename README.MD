# 🎵 Cleanify — Generate Clean Versions of Spotify Playlists

Cleanify is a Flask + Celery web application that takes any Spotify playlist from a user and automatically generates a **new playlist containing only clean (non-explicit) versions** of the songs — whenever Spotify provides them.

The project uses the official Spotify Web API to authenticate the user, read playlist tracks, search for clean alternatives, and create the new playlist on behalf of the user. Celery handles background processing so the user interface stays fast.

---

## 🚀 Features

* **Spotify OAuth Login** – users authenticate directly with Spotify
* **Automatic clean track searching** – uses Celery workers and Spotify search
* **Similarity scoring** – finds the best clean match using `difflib`
* **Background processing** – long operations don’t block the web app
* **Automatic playlist creation** – adds clean tracks to a new playlist
* **Simple web interface** – enter a playlist ID + new playlist name

---

## 🧠 Tech Stack

| Component             | Purpose                                         |
| --------------------- | ----------------------------------------------- |
| **Flask**             | Web server and Spotify OAuth flow               |
| **Celery**            | Background tasks (search & playlist generation) |
| **RabbitMQ or Redis** | Message broker for Celery                       |
| **Spotify Web API**   | Playlist, track, and search endpoints           |
| **Python**            | Main project logic                              |

---

## 📁 Project Structure

```
cleanify/
│
├── app.py                # Flask routes and Spotify login
├── tasks.py              # Celery tasks (cleaning logic)
├── playlist_core.py      # Helper functions (tracks, search, playlist creation)
│
├── templates/
│   └── form.html         # Web UI
│
├── requirements.txt
└── README.md
```

---

## 🔑 Prerequisites

Before installation, ensure you have:

* Python 3.10+
* A Spotify Developer Account: [https://developer.spotify.com](https://developer.spotify.com)
* A Spotify App with:
  * **Redirect URI** set to: `http://127.0.0.1:5000/callback`
  * Spotify Client ID (provided on the developer website)
  * Spotify Client Secret (provided on the developer website)
* RabbitMQ **or** Redis installed locally
  (RabbitMQ recommended → [https://www.rabbitmq.com/download.html](https://www.rabbitmq.com/download.html))

---

## 🛠 Installation

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/cleanify.git
cd cleanify
```

2. **Create a virtual environment**

```bash
python -m venv playlist
source playlist/bin/activate         # Linux/Mac
playlist\Scripts\activate            # Windows
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set environment variables**

On Windows (PowerShell):

```bash
$env:CLIENT_ID="your_client_id"
$env:CLIENT_SECRET="your_spotify_secret"
```

On macOS/Linux:

```bash
export CLIENT_ID="your_client_id"
export CLIENT_SECRET="your_spotify_secret"
```

---

## 🐇 Start the Services

### **1. Start RabbitMQ (or Redis)**

Example for RabbitMQ:

```bash
rabbitmq-server
```

### **2. Start Celery Worker**

```bash
celery -A tasks worker --loglevel=info --pool=solo
```

### **3. Start Flask App**

```bash
python app.py
```

The app will be available at:

➡ **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 🎯 How to Use the App

1. Open the website:
   [http://127.0.0.1:5000](http://127.0.0.1:5000)

2. Click **Login with Spotify**

3. Authorize the app (Spotify asks for playlist permissions)

4. You will see a form:

* **Playlist ID** → the ID of the playlist you want to clean
  (ex: in `https://open.spotify.com/playlist/3mZY0V...`, the ID is `3mZY0V...`)
* **New Playlist Name** → e.g. “Clean Roadtrip Mix”

5. Submit the form → Celery starts cleaning the playlist.

6. After processing, a new playlist will appear in your Spotify account:

   * Contains only clean versions of the songs
   * Songs appear in the same order
   * Explicit songs without clean matches are skipped

---

## 🧩 How the Cleaning Logic Works

1. Fetch all tracks from the user’s playlist
2. For each track:

   * Run a Celery task that uses the Spotify Search API
   * Compare explicit song name with candidate clean songs
   * Use `difflib.SequenceMatcher` to compute similarity
   * Pick the highest scoring clean track (≥ 0.69 similarity)
3. Create a new Spotify playlist
4. Add all matched clean tracks to it

---

## 📬 Example

Input:

```
Playlist ID: 3teebrla4A1A3T99jminDG
New Playlist Name: Cleanify Test
```

Output:

* New playlist appears in your Spotify profile:

  * Name: **Cleanify Test**
  * Contains all available clean versions
  * Explicit tracks without clean versions excluded

---

## 📝 License

This project is for educational/personal use.
Spotify API credentials should **never** be shared publicly.

---

## ⭐ Future Improvements

* Add progress updates for long playlists
* Deploy the app (Render / Railway / DigitalOcean)
* Add history of cleaned playlists
* Allow cleaning from a shared playlist URL instead of ID

---

## ⚡ Performance Note

Processing large playlists can take some time. The runtime depends on the number of tracks in your playlist:

- 10 tracks → ~5–10 seconds  
- 100 tracks → ~30–60 seconds  
- 800 tracks → 2–5 minutes (possibly longer if Spotify rate limits are encountered)
