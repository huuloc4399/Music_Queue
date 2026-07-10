# YouTube Stream Music Queue Bot

A lightweight, automated system designed for streamers to manage a YouTube playback queue. It bypasses embedding restrictions, clears ads automatically, and configures a remote web tunnel for external request submissions.

---

## Folder Structure

Ensure your local repository directory layout mirrors the following schema before running:

+ **launcher.py** (Automated configuration & dependency initializer)
+ **app_auto.py** (Core backend & Flask server execution script)
+ **run.bat** (Single-click Windows batch initializer)
+ **requirements.txt** (Python module parameters)
+ **templates/**
  - admin.html (Queue control web dashboard layout)

*Note: The `chrome_bin/`, `browser_profile/`, and `cloudflared.exe` components will be automatically generated upon initial execution.*

---

## Setup & Execution

1. Download or clone this repository to a local directory (e.g., `F:\MusicQueue`).
2. Double-click the `run.bat` file in the root folder.
3. Wait for the automated initialization to complete:
   - System dependencies will check and update.
   - Cloudflare Tunnel binaries will download if missing.
   - Standalone Chrome execution binaries will compile if a local installation is not discovered.

---

## Operational Mechanics

Once launched, three core operations execute simultaneously:

+ **Backend Instance**: A background Flask server handles request tracking via local port `5000`.
+ **Automated Player**: A dedicated Chrome automation window opens with the status page "BOT IS READY!". Leave this window active; minimizing or maximizing it is fine, but do not close it.
+ **Local Controller**: Your default web browser automatically launches the management page at `http://127.0.0.1:5000/?admin=1`.
+ **Remote Access**: The secondary command console displays an active Cloudflare connection string (e.g., `https://<random-subdomain>.trycloudflare.com`). Distribute this link to external users or mobile devices to allow remote track additions.

---

## OBS Studio Integration

To capture the automated video and audio output for live stream routing:

1. Launch OBS Studio.
2. In the **Sources** pane, click `+` and choose **Window Capture**.
3. Select the automated Chrome playback instance inside the window properties drop-down menu.
4. Hold the `Alt` key and drag the transform boundaries in the viewport to crop out the application frame and browser navigation elements, leaving only the active video window matrix visible.

---

## System Guidelines

+ **Extensions and Logins**: You may manually interact with the automated Chrome window to bind a YouTube Premium profile or apply extensions (such as uBlock Origin). Configuration states persist inside the local `browser_profile/` cache folder.
+ **Process Terminations**: Do not explicitly terminate the automated Chrome browser window via the standard exit panel during stream routing. If terminated unexpectedly, close the master terminal instance completely and re-run `run.bat`.