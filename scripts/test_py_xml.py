import requests

urls = [
    "https://www.open-epg.com/files/paraguay1.xml",
    "https://www.open-epg.com/files/paraguay2.xml",
    "https://www.open-epg.com/files/argentina4.xml.gz",
    "https://www.open-epg.com/files/argentina2.xml.gz"
]

for u in urls:
    r = requests.head(u, timeout=10)
    print(f"{u} -> Status: {r.status_code}")
