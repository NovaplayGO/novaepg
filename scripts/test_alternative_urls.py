import requests

urls = [
    "https://raw.githubusercontent.com/iptv-org/epg/master/guides/uy.xml.gz",
    "https://epgshare01.online/epg_ripper_UY1.xml.gz",
    "https://epgshare01.online/epg_ripper_AR1.xml.gz",
    "https://raw.githubusercontent.com/HelmerL86/EPG_Latin_America/main/EPG_Latino.xml.gz"
]

for u in urls:
    try:
        r = requests.head(u, timeout=10)
        print(f"{u} -> Status: {r.status_code}")
    except Exception as e:
        print(f"{u} -> Error: {e}")
