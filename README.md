# 🍴 Menu Concierge

**Menu Concierge** ist ein intelligenter Assistent für die Menüplanung und Einkaufslisten-Erstellung. Er nutzt KI, um basierend auf deinen Wünschen Rezepte zu generieren, und bereitet alles für den perfekten Einkauf (inkl. nativer Google Keep Integration) vor.

Das Projekt ist für den Betrieb im Home-Lab (optimiert für den Server **brainbug**) konzipiert und nutzt Docker sowie Traefik für automatisiertes HTTPS.

---

## ✨ Features

* **AI Meal Planning:** Generiere Menüpläne basierend auf Personenzahl und individuellen Vorlieben (z. B. vegetarisch, asiatisch, viel Protein).
* **Mobile-First UI:** Modernes Chat-Interface (ähnlich ChatGPT/Claude) mit Tailwind CSS und HTMX für eine flüssige Bedienung ohne Page-Reloads.
* **Smart Shopping List:** Automatische Generierung einer Einkaufsliste mit "Teilen"-Funktion direkt an **Google Keep** (inkl. Checkbox-Formatierung `[ ]`).
* **Self-Hosted & Secure:** Vollständig dockerisiert, hinter Traefik Reverse Proxy mit SSL-Verschlüsselung via Cloudflare DNS-Challenge.
* **QR-Code Integration:** Erstellung von QR-Codes für Menüpläne (via Segno & Pillow).

---

## 🛠 Tech Stack

* **Backend:** [Django 5.x](https://www.djangoproject.com/) (Python 3.10)
* **Frontend:** [Tailwind CSS](https://tailwindcss.com/), [HTMX](https://htmx.org/)
* **Server/Proxy:** Docker, Traefik, Nginx
* **Infrastructure:** Cloudflare DDNS für dynamische IPs

---

## 🚀 Schnellstart

### 1. Voraussetzungen
* Docker & Docker Compose installiert.
* Cloudflare API-Token (für SSL-Zertifikate & DDNS).
* Ein Docker-Netzwerk (standardmäßig `daniel_default`).

### 2. Installation & Konfiguration
Klone das Repository und erstelle eine `.env` Datei im Hauptverzeichnis:

```bash
git clone [https://github.com/DEIN_USER/menu_concierge.git](https://github.com/DEIN_USER/menu_concierge.git)
cd menu_concierge