import requests

urls = [
    "https://iptv-org.github.io/epg/guides/co.xml.gz",
    "https://iptv-org.github.io/epg/guides/cl.xml.gz",
    "https://iptv-org.github.io/epg/guides/pe.xml.gz"
]

for u in urls:
    try:
        r = requests.head(u, timeout=5)
        print(f"{u} -> Status: {r.status_code}")
    except Exception as e:
        print(f"{u} -> Error: {e}")
