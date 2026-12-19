import requests

urls = [
    "https://epg.lat/py.xml.gz",
    "https://epg.lat/paraguay.xml.gz"
]

for u in urls:
    try:
        r = requests.get(u, timeout=10, allow_redirects=True)
        print(f"{u} -> Final URL: {r.url} | Status: {r.status_code}")
    except Exception as e:
        print(f"{u} -> Error: {e}")
