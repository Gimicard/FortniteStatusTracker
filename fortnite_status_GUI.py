import threading
import tkinter as tk
from datetime import datetime
import requests

# Tkinter-Farben (Hex-Codes) passend zu deinen Status-Werten
status_farben = {
    "operational": "#2ecc71",  # Grün
    "under_maintenance": "#e74c3c",  # Rot
    "degraded_performance": "#f1c40f",  # Gelb
    "partial_outage": "#9b59b6",  # Magenta
    "major_outage": "#00bcd4",  # Cyan
}

basis = "https://status." + "epicgames.com"
pfad = "/api/v2/components.json"
url = basis + pfad


def uhrzeit_aktualisieren():
    # Live-Uhrzeit mit Datum wie im Original-Code
    jetzt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    uhr_label.config(text=jetzt)
    fenster.after(1000, uhrzeit_aktualisieren)


def status_im_hintergrund_laden():
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

        fortnite_id = next(
            (
                k["id"]
                for k in data["components"]
                if k.get("group") and k["name"].lower() == "fortnite"
            ),
            None,
        )

        text = "Fortnite-Gruppe nicht gefunden."
        farbe = "#ffffff"

        if fortnite_id:
            for k in data["components"]:
                if (
                    k.get("group_id") == fortnite_id
                    and k["name"].lower() == "game services"
                ):
                    status = k["status"]
                    farbe = status_farben.get(status, "#ffffff")
                    text = f"Fortnite - {k['name']}:\n{status}"
                    break
            else:
                text = "Game Services innerhalb von Fortnite nicht gefunden."

    except Exception as e:
        text = f"Verbindungsfehler:\n{e}"
        farbe = "#e74c3c"

    # GUI-Update sicher im Haupt-Thread ausführen
    fenster.after(0, lambda: status_label.config(text=text, fg=farbe))


def status_zyklus():
    # Startet die API-Abfrage in einem eigenen Thread, damit die GUI flüssig bleibt
    threading.Thread(target=status_im_hintergrund_laden, daemon=True).start()
    # Hinweis: 5000 ms (5 Sekunden) schont die API; für 1 Sekunde auf 1000 ändern
    fenster.after(5000, status_zyklus)


# --- GUI Aufbau ---
fenster = tk.Tk()
fenster.title("Fortnite Server-Status")
fenster.geometry("420x230")
fenster.configure(bg="#1e1e2e")

# Block 1: Uhrzeit (oben)
uhr_frame = tk.Frame(fenster, bg="#2b2b3c", bd=1, relief="ridge")
uhr_frame.pack(fill="x", padx=15, pady=(15, 8))

tk.Label(
    uhr_frame, text="AKTUELLE ZEIT", font=("Arial", 9, "bold"), fg="#a0a0b0", bg="#2b2b3c"
).pack(pady=(6, 0))
uhr_label = tk.Label(
    uhr_frame, text="--:--:--", font=("Consolas", 14, "bold"), fg="#4da6ff", bg="#2b2b3c"
)
uhr_label.pack(pady=(2, 8))

# Block 2: Statusanzeige (unten)
status_frame = tk.Frame(fenster, bg="#2b2b3c", bd=1, relief="ridge")
status_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

tk.Label(
    status_frame,
    text="SERVER STATUS",
    font=("Arial", 9, "bold"),
    fg="#a0a0b0",
    bg="#2b2b3c",
).pack(pady=(8, 0))
status_label = tk.Label(
    status_frame,
    text="Lade Status...",
    font=("Arial", 13, "bold"),
    fg="#ffffff",
    bg="#2b2b3c",
    justify="center",
)
status_label.pack(expand=True, pady=(0, 10))

# Beide Schleifen starten
uhrzeit_aktualisieren()
status_zyklus()

fenster.mainloop()
