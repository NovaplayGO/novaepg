import requests

countries = ["mx", "br", "ar", "py", "uy", "cl", "co", "pe"]
for c in countries:
    u = f"https://iptv-org.github.io/epg/guides/{c}.xml.gz"
    try:
        r = requests.head(u, timeout=5)
        print(f"{c} -> Status: {r.status_code}")
    except Exception as e:
        print(f"{c} -> Error: {e}")
