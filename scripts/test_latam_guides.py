import requests

countries = ["bo", "ec", "ve", "cr", "gt", "do", "pa", "mx", "hn", "sv", "ni"]
for c in countries:
    u = f"https://iptv-org.github.io/epg/guides/{c}.xml.gz"
    try:
        r = requests.head(u, timeout=5)
        print(f"{c} -> Status: {r.status_code}")
    except Exception as e:
        print(f"{c} -> Error: {e}")
