import requests
import os

# Todas las URLs en update_epg.py
sources = [
    ("FLOW_AR_URL", "https://epg.lat/ar.xml.gz"),
    ("FLOW_PY_URL", "https://epg.lat/py.xml.gz"),
    ("OPEN_EPG_URUGUAY_URL", "https://www.open-epg.com/files/uruguay.xml"),
    ("FREE_EPG_PY_URL", "https://free-epg.de/api/epg/py.xml.gz"),
    ("FREE_EPG_AR_URL", "https://free-epg.de/api/epg/ar.xml.gz"),
    ("FREE_EPG_BR_URL", "https://free-epg.de/api/epg/br.xml.gz"),
    ("FREE_EPG_CL_URL", "https://free-epg.de/api/epg/cl.xml.gz"),
    ("FREE_EPG_UY_URL", "https://free-epg.de/api/epg/uy.xml.gz"),
    ("FREE_EPG_CO_URL", "https://free-epg.de/api/epg/co.xml.gz"),
    ("GLOBAL_WORLD_URL", "https://iptv-org.github.io/epg/guides/world.xml.gz"),
    ("LATAM_HELMER_URL", "https://raw.githubusercontent.com/HelmerL86/EPG_Latin_America/main/EPG_Latino.xml.gz"),
    ("LATINO_MIX_URL", "https://raw.githubusercontent.com/davidmuma/EPG_dobleM/master/guia.xml.gz"),
    ("LATINO_PRO_URL", "https://raw.githubusercontent.com/acidjesuz/EPGTalk/master/guide.xml.gz"),
    ("IPTV_ORG_PY_URL", "https://iptv-epg.org/files/epg-py.xml"),
    ("IPTV_ORG_AR_URL", "https://iptv-epg.org/files/epg-ar.xml"),
    ("IPTV_ORG_CO_URL", "https://iptv-org.github.io/epg/guides/co.xml.gz"),
    ("IPTV_ORG_CL_URL", "https://iptv-org.github.io/epg/guides/cl.xml.gz"),
    ("IPTV_ORG_PE_URL", "https://iptv-org.github.io/epg/guides/pe.xml.gz"),
    ("EPGSHARE_USA_URL", "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/USA.xml.gz"),
    ("EPGSHARE_CANADA_URL", "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/Canada.xml.gz"),
    ("EPGSHARE_UK_URL", "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/UK.xml.gz"),
    ("EPGSHARE_GERMANY_URL", "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/Germany.xml.gz"),
    ("EPGSHARE_FRANCE_URL", "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/France.xml.gz"),
    ("IPTV_ORG_UY_URL", "https://iptv-org.github.io/epg/guides/uy.xml.gz"),
    ("IPTV_ORG_AR_URL_GUIDE", "https://iptv-org.github.io/epg/guides/ar.xml.gz"),
    ("IPTV_ORG_PY_URL_GUIDE", "https://iptv-org.github.io/epg/guides/py.xml.gz")
]

print("=== AUDITORÍA PROFUNDA Y DEFINITIVA DE URLs EPG ===")
valid_sources = []
for name, url in sources:
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"}, allow_redirects=True)
        print(f"{name}: {url} -> Status: {r.status_code} (Final: {r.url})")
        if r.status_code == 200 and len(r.content) > 100:
            valid_sources.append((name, url))
        else:
            print(f"   ❌ DESCARTADA (Estado {r.status_code} o contenido vacío)")
    except Exception as e:
        print(f"{name}: {url} -> Error: {e} ❌ DESCARTADA")

print(f"\nTotal fuentes válidas y operativas: {len(valid_sources)} de {len(sources)}")
