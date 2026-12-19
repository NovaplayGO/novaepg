import requests
import gzip
import io
import json
import csv
import os
import xml.etree.ElementTree as ET
from datetime import datetime

# Directorio de salida
OUTPUT_DIR = "N:/COPIANOVAPLAY/novaepg/discovery_results"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Lista completa de URLs candidatas a investigar (Misión Mundial EPG)
CANDIDATE_URLS = [
    # A. Open-EPG (Países seleccionados y principales)
    ("Open-EPG Argentina", "https://www.open-epg.com/files/argentina.xml.gz", "Argentina", "Open-EPG"),
    ("Open-EPG Paraguay", "https://www.open-epg.com/files/paraguay.xml.gz", "Paraguay", "Open-EPG"),
    ("Open-EPG Uruguay", "https://www.open-epg.com/files/uruguay.xml.gz", "Uruguay", "Open-EPG"),
    ("Open-EPG Brazil", "https://www.open-epg.com/files/brazil.xml.gz", "Brasil", "Open-EPG"),
    ("Open-EPG Chile", "https://www.open-epg.com/files/chile.xml.gz", "Chile", "Open-EPG"),
    ("Open-EPG Colombia", "https://www.open-epg.com/files/colombia.xml.gz", "Colombia", "Open-EPG"),
    ("Open-EPG Mexico", "https://www.open-epg.com/files/mexico.xml.gz", "México", "Open-EPG"),
    ("Open-EPG Spain", "https://www.open-epg.com/files/spain.xml.gz", "España", "Open-EPG"),
    ("Open-EPG USA", "https://www.open-epg.com/files/usa.xml.gz", "USA", "Open-EPG"),

    # B. EPG.PW
    ("EPG.PW Global", "https://epg.pw/xmltv/epg.xml.gz", "Global", "EPG.PW"),
    ("EPG.PW Lite", "https://epg.pw/xmltv/epg_lite.xml.gz", "Global", "EPG.PW"),
    ("EPG.PW Brazil", "https://epg.pw/xmltv/epg_BR.xml.gz", "Brasil", "EPG.PW"),
    ("EPG.PW USA", "https://epg.pw/xmltv/epg_US.xml.gz", "USA", "EPG.PW"),

    # C. Free EPG
    ("Free EPG Paraguay", "https://free-epg.de/api/epg/py.xml.gz", "Paraguay", "Free EPG"),
    ("Free EPG Argentina", "https://free-epg.de/api/epg/ar.xml.gz", "Argentina", "Free EPG"),
    ("Free EPG Uruguay", "https://free-epg.de/api/epg/uy.xml.gz", "Uruguay", "Free EPG"),
    ("Free EPG Brazil", "https://free-epg.de/api/epg/br.xml.gz", "Brasil", "Free EPG"),
    ("Free EPG Germany", "https://free-epg.de/epg/de.xml.gz", "Alemania", "Free EPG"),

    # D. EPG.Today
    ("EPG.Today RU/CIS", "https://epg.today/free/rucis.xml.gz", "Rusia/CIS", "EPG.Today"),
    ("EPG.Today Central Europe", "https://epg.today/free/centraleurope.xml.gz", "Europa Central", "EPG.Today"),
    ("EPG.Today Western Europe", "https://epg.today/free/westerneurope.xml.gz", "Europa Occidental", "EPG.Today"),

    # E. Teleonline EPG
    ("Teleonline EPG", "https://teleonline.github.io/epg/epg.xml.gz", "España", "Teleonline"),

    # F. EPGTalk
    ("EPGぜひ Latino Guide", "https://raw.githubusercontent.com/acidjesuz/EPGTalk/master/Latino_guide.xml.gz", "Latinoamérica", "EPGぜひ"),
    ("EPGぜひ US Guide", "https://raw.githubusercontent.com/acidjesuz/EPGTalk/master/US_guide.xml.gz", "USA", "EPGぜひ"),
    ("EPGぜひ Sports Guide", "https://raw.githubusercontent.com/acidjesuz/EPGTalk/master/Sports_guide.xml.gz", "Deportes", "EPGぜひ"),

    # G. EPGShare01
    ("EPGShare US Sports", "https://epgshare01.online/epgshare01/epg_ripper_US_SPORTS1.xml.gz", "USA", "EPGShare"),
    ("EPGShare UK", "https://epgshare01.online/epgshare01/epg_ripper_UK1.xml.gz", "Reino Unido", "EPGShare"),
    ("EPGShare BeIN", "https://epgshare01.online/epgshare01/epg_ripper_BEIN1.xml.gz", "Deportes", "EPGShare"),

    # H. MJH NZ (FAST & Streaming)
    ("MJH NZ Pluto TV US", "https://i.mjh.nz/PlutoTV/us.xml", "USA", "MJH NZ (FAST)"),
    ("MJH NZ Samsung TV Plus US", "https://i.mjh.nz/SamsungTVPlus/us.xml", "USA", "MJH NZ (FAST)"),

    # I. Freeview UK
    ("Freeview UK", "https://raw.githubusercontent.com/dp247/Freeview-EPG/master/epg.xml", "Reino Unido", "Freeview")
]

results = []
dead_links = []
auth_required = []

print("=== INICIANDO MISIÓN DE DESCUBRIMIENTO MUNDIAL EPG ===")

for name, url, country, provider in CANDIDATE_URLS:
    item = {
        "name": name,
        "url": url,
        "country": country,
        "provider": provider,
        "status_code": 0,
        "is_valid_xml": False,
        "channels_count": 0,
        "programmes_count": 0,
        "size_bytes": 0,
        "date_checked": datetime.now().isoformat()
    }

    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"}, allow_redirects=True)
        item["status_code"] = r.status_code
        item["size_bytes"] = len(r.content)

        if r.status_code == 200:
            content_bytes = r.content
            if url.endswith(".gz") or content_bytes[:2] == b'\x1f\x8b':
                try:
                    with gzip.open(io.BytesIO(content_bytes), 'rb') as gz:
                        xml_data = gz.read(500000) # Leer primeros 500KB para validar XML
                except:
                    xml_data = content_bytes
            else:
                xml_data = content_bytes[:500000]

            # Verificar si es XMLTV válido
            if b"<tv" in xml_data or b"<channel" in xml_data:
                item["is_valid_xml"] = True
                # Contar canales y programas aproximadamente
                item["channels_count"] = xml_data.count(b"<channel")
                item["programmes_count"] = xml_data.count(b"<programme")
                print(f"✅ [ÉXITO] {name} ({country}): {url} | Canales: {item['channels_count']} | Tamaño: {item['size_bytes']} bytes")
                results.append(item)
            else:
                print(f"⚠️ [NO XML] {name} ({country}): {url} respondió 200 pero no parece XMLTV válido.")
                dead_links.append(item)
        elif r.status_code in [401, 403]:
            print(f"🔒 [AUTH] {name} ({country}): {url} requiere autenticación (HTTP {r.status_code}).")
            auth_required.append(item)
        else:
            print(f"❌ [CAÍDO] {name} ({country}): {url} (HTTP {r.status_code})")
            dead_links.append(item)
    except Exception as e:
        print(f"❌ [ERROR] {name} ({country}): {url} -> {e}")
        item["error"] = str(e)
        dead_links.append(item)

# Generar reportes requeridos
txt_path = os.path.join(OUTPUT_DIR, "epg_urls.txt")
json_path = os.path.join(OUTPUT_DIR, "epg_metadata.json")
csv_path = os.path.join(OUTPUT_DIR, "epg_providers.csv")
dead_path = os.path.join(OUTPUT_DIR, "dead_links.txt")
auth_path = os.path.join(OUTPUT_DIR, "auth_required.txt")

with open(txt_path, "w", encoding="utf-8") as f:
    for item in results:
        f.write(f"{item['url']}\n")

with open(json_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Provider", "Name", "Country", "URL", "Channels", "Size (bytes)", "Status"])
    for item in results:
        writer.writerow([item["provider"], item["name"], item["country"], item["url"], item["channels_count"], item["size_bytes"], item["status_code"]])

with open(dead_path, "w", encoding="utf-8") as f:
    for item in dead_links:
        f.write(f"{item['provider']} | {item['name']} | {item['url']} | HTTP {item['status_code']}\n")

with open(auth_path, "w", encoding="utf-8") as f:
    for item in auth_required:
        f.write(f"{item['provider']} | {item['name']} | {item['url']} | HTTP {item['status_code']}\n")

print(f"\n=== MISIÓN COMPLETADA ===")
print(f"Fuentes operativas válidas: {len(results)}")
print(f"Enlaces caídos: {len(dead_links)}")
print(f"Requieren autenticación: {len(auth_required)}")
print(f"Reportes guardados en: {OUTPUT_DIR}")
