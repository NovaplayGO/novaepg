import requests

url = "https://www.open-epg.com/files/uruguay.xml"
r = requests.get(url, timeout=15)
print(f"Status: {r.status_code}")
if r.status_code == 200:
    text = r.text
    print(f"Longitud: {len(text)} bytes")
    if "espn" in text.lower():
        print("✅ ¡ESPN encontrado en uruguay.xml!")
        for line in text.splitlines():
            if "espn" in line.lower():
                print("  ", line)
    else:
        print("❌ No se encontró ESPN en uruguay.xml")
