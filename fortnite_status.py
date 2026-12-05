import requests
import time
from datetime import datetime
from colorama import Fore, init
# Einmalig vor der Schleife aktivieren
init(autoreset=True)

status_farben = {
    "operational": Fore.GREEN,
    "under_maintenance": Fore.RED,
    "degraded_performance": Fore.YELLOW,
    "partial_outage": Fore.MAGENTA,
    "major_outage": Fore.CYAN
}

basis = "https://status." + "epicgames.com"
pfad = "/api/v2/components.json"
url = basis + pfad

while True:
    print(Fore.BLUE + str(datetime.now()))

    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    # 2. Gruppen-ID von Fortnite ermitteln
    fortnite_id = next(
        (k["id"] for k in data["components"] if k.get("group") and k["name"].lower() == "fortnite"),
        None
    )


    if fortnite_id:
        for k in data["components"]:
            if k.get("group_id") == fortnite_id and k["name"].lower() == "game services":
                status = k["status"]
                farbe = status_farben.get(status, Fore.WHITE)
                
                print(f"Fortnite - {k['name']}: {farbe}{status}")
                break
        else:
            print("Game Services innerhalb von Fortnite nicht gefunden.")
    else:
        print("Fortnite-Gruppe nicht gefunden.")

    print()

    time.sleep(1)