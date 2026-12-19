import requests

urls = [
    "https://free-epg.de/api/epg/py.xml.gz",
    "https://free-epg.de/api/epg/ar.xml.gz",
    "https://epg.lat/files/py.xml.gz",
    "https://epg.lat/files/ar.xml.gz",
    "https://iptv-epg.org/files/epg-py.xml",
    "https://iptv-epg.org/files/epg-ar.xml"
]

for u in urls:
    try:
        r = requests.head(u, timeout=10)
        print(f"{u} -> Status: {r.status_code}")
    except Exception as e:
        print(f"{u} -> Error: {e}")
