import requests

urls = [
    "https://iptv-org.github.io/epg/guides/uy/uy.xml",
    "https://iptv-org.github.io/epg/guides/uy/index.channels.xml",
    "https://raw.githubusercontent.com/iptv-org/epg/gh-pages/guides/uy.xml",
    "https://raw.githubusercontent.com/iptv-org/epg/gh-pages/guides/uy/uy.xml",
    "https://free-epg.de/api/epg/uy.xml.gz",
    "https://www.open-epg.com/files/uruguay.xml",
    "https://www.open-epg.com/files/uruguay2.xml.gz"
]

for u in urls:
    try:
        r = requests.head(u, timeout=10)
        print(f"{u} -> Status: {r.status_code}")
    except Exception as e:
        print(f"{u} -> Error: {e}")
