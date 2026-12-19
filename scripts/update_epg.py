import requests
import os
import gzip
import json
import re
import time
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor

# --- CONFIGURACIÓN ---
API_FETCH_URL = "https://www.open-epg.com/app/epgfetch.php"

# FASE REPARACIÓN (v145): Nuevas fuentes 2026 (Sincronización Global)
FLOW_AR_URL = "https://epg.lat/ar.xml.gz"
FLOW_PY_URL = "https://epg.lat/py.xml.gz"
OPEN_EPG_ARGENTINA4_URL = "https://www.open-epg.com/files/argentina4.xml.gz"
OPEN_EPG_URUGUAY2_URL = "https://www.open-epg.com/files/uruguay2.xml.gz"
OPEN_EPG_ARGENTINA2_URL = "https://www.open-epg.com/files/argentina2.xml.gz"
OPEN_EPG_PARAGUAY1_URL = "https://www.open-epg.com/files/paraguay1.xml"
OPEN_EPG_PARAGUAY2_URL = "https://www.open-epg.com/files/paraguay2.xml"
OPEN_EPG_MEXICO1_URL = "https://www.open-epg.com/files/mexico1.xml"
OPEN_EPG_MEXICO2_URL = "https://www.open-epg.com/files/mexico2.xml"
OPEN_EPG_URUGUAY_URL = "https://www.open-epg.com/files/uruguay.xml"
OPEN_EPG_CHILE1_URL = "https://www.open-epg.com/files/chile1.xml"
OPEN_EPG_CHILE2_URL = "https://www.open-epg.com/files/chile2.xml"
OPEN_EPG_SPAIN_URL = "https://www.open-epg.com/files/spain.xml"
OPEN_EPG_BRAZIL1_URL = "https://www.open-epg.com/files/brazil1.xml"
OPEN_EPG_BRAZIL2_URL = "https://www.open-epg.com/files/brazil2.xml"
OPEN_EPG_BRAZIL3_URL = "https://www.open-epg.com/files/brazil3.xml"
OPEN_EPG_BRAZIL4_URL = "https://www.open-epg.com/files/brazil4.xml"
OPEN_EPG_BRAZIL5_URL = "https://www.open-epg.com/files/brazil5.xml"
FREE_EPG_PY_URL = "https://free-epg.de/api/epg/py.xml.gz"
FREE_EPG_AR_URL = "https://free-epg.de/api/epg/ar.xml.gz"
FREE_EPG_BR_URL = "https://free-epg.de/api/epg/br.xml.gz"
FREE_EPG_CL_URL = "https://free-epg.de/api/epg/cl.xml.gz"
FREE_EPG_UY_URL = "https://free-epg.de/api/epg/uy.xml.gz"
FREE_EPG_CO_URL = "https://free-epg.de/api/epg/co.xml.gz"
GLOBAL_WORLD_URL = "https://iptv-org.github.io/epg/guides/world.xml.gz"
LATAM_HELMER_URL = "https://raw.githubusercontent.com/HelmerL86/EPG_Latin_America/main/EPG_Latino.xml.gz"
LATINO_MIX_URL = "https://raw.githubusercontent.com/davidmuma/EPG_dobleM/master/guia.xml.gz"
LATINO_PRO_URL = "https://raw.githubusercontent.com/acidjesuz/EPGTalk/master/guide.xml.gz"
IPTV_ORG_PY_URL = "https://iptv-epg.org/files/epg-py.xml"
IPTV_ORG_AR_URL = "https://iptv-epg.org/files/epg-ar.xml"
IPTV_ORG_UY_URL = "https://iptv-org.github.io/epg/guides/uy.xml.gz"
IPTV_ORG_AR_URL_GUIDE = "https://iptv-org.github.io/epg/guides/ar.xml.gz"
IPTV_ORG_PY_URL_GUIDE = "https://iptv-org.github.io/epg/guides/py.xml.gz"
IPTV_ORG_CO_URL = "https://iptv-org.github.io/epg/guides/co.xml.gz"
IPTV_ORG_CL_URL = "https://iptv-org.github.io/epg/guides/cl.xml.gz"
IPTV_ORG_PE_URL = "https://iptv-org.github.io/epg/guides/pe.xml.gz"
EPGSHARE_USA_URL = "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/USA.xml.gz"
EPGSHARE_CANADA_URL = "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/Canada.xml.gz"
EPGSHARE_UK_URL = "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/UK.xml.gz"
EPGSHARE_GERMANY_URL = "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/Germany.xml.gz"
EPGSHARE_FRANCE_URL = "https://raw.githubusercontent.com/EPGshare01/XMLTV_EPGs/master/France.xml.gz"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
EPG_DIR = os.path.join(BASE_DIR, "epg")
TEMP_DIR = os.path.join(DATA_DIR, "temp")
TVMAX_FILE = os.path.join(BASE_DIR, "novaepg/tvmax/tvmax.xml")
NOVASPORTS_FILE = os.path.join(BASE_DIR, "novaepg/novasports/novasports.xml")
MASTV_FILE = os.path.join(BASE_DIR, "novaepg/mastv/mastv.xml")

# Sesión global para optimizar conexiones
session = requests.Session()

def parse_time(t_str):
    if not t_str: return None
    try:
        partes = t_str.split()
        fecha_base = partes[0][:14]
        dt = datetime.strptime(fecha_base, "%Y%m%d%H%M%S")
        if len(partes) > 1:
            off = partes[1]
            signo = 1 if off[0] == '+' else -1
            try:
                horas = int(off[1:3])
                mins = int(off[3:5])
                dt = dt - timedelta(minutes=signo * (horas * 60 + mins))
            except: pass
        return dt
    except: return None

def get_files_list():
    print("📡 Obteniendo lista de archivos de Open-EPG...")
    try:
        r = session.get(API_FETCH_URL, timeout=15)
        if r.status_code == 200:
            return r.json()
        print(f"⚠️ Open-EPG fetch API retornó HTTP {r.status_code}. Usando lista estática de fallback.")
        return []
    except Exception as e:
        print(f"⚠️ Aviso: No se pudo obtener lista dinámica de Open-EPG ({e}). Usando lista estática de fallback.")
        return []

def download_file(url, country):
    filename = os.path.basename(url)
    local_path = os.path.join(TEMP_DIR, f"{country}_{filename}")
    try:
        for _ in range(2):
            try:
                r = session.get(url, timeout=30, stream=True)
                r.raise_for_status()
                with open(local_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
                return local_path
            except: time.sleep(1)
    except: pass
    return None

def extract_channels_and_programs(xml_path, is_gz=False, is_internal=False):
    channels = []
    programs = []
    c_regex = re.compile(r'<channel id="(.*?)">.*?<display-name.*?>(.*?)</display-name>(.*?)</channel>', re.DOTALL)
    p_regex = re.compile(r'<programme start="(.*?)" stop="(.*?)" channel="(.*?)">.*?<title.*?>(.*?)</title>(.*?)</programme>', re.DOTALL)
    icon_regex = re.compile(r'<icon src="(.*?)"')
    desc_regex = re.compile(r'<desc.*?>(.*?)</desc>')

    try:
        # FASE REPARACIÓN (v136): Detección real de GZIP (Bypass de extensiones mentirosas)
        is_actually_gz = False
        if os.path.exists(xml_path):
            with open(xml_path, 'rb') as f_check:
                magic = f_check.read(2)
                is_actually_gz = (magic == b'\x1f\x8b')

        if is_actually_gz:
            opener = gzip.open(xml_path, 'rt', encoding='utf-8', errors='ignore')
        else:
            opener = open(xml_path, 'r', encoding='utf-8', errors='ignore')

        with opener as f:
            content = f.read()
            for match in c_regex.finditer(content):
                cid, name, extra = match.groups()
                icon = icon_regex.search(extra)
                channels.append({"id": cid, "name": name, "logo": icon.group(1) if icon else ""})
            now = datetime.now(timezone.utc).replace(tzinfo=None)
            min_stop_dt = now - timedelta(hours=12)   # Conservar programación desde hace 12 horas (Replay)
            max_start_dt = now + timedelta(hours=36)  # Conservar programación hasta 36 horas en el futuro (Hoy + Mañana)

            # Filtro de descarte estricto de títulos / descripciones genéricas "Sin Programación"
            PLACEHOLDER_FILTER = [
                "sin programación", "sin programacion", "no disponible",
                "próximos programas", "proximos programas", "no hay información",
                "no hay informacion", "sin información", "sin informacion",
                "sin señal", "sin senal", "en mantenimiento", "proximos", "próximos",
                "tba", "tbd", "por confirmar", "sin datos"
            ]

            for match in p_regex.finditer(content):
                start_str, stop_str, cid, title, extra = match.groups()
                title_clean = title.strip()[:120]
                title_low = title_clean.lower()

                # Descartar si el título contiene mensajes de "Sin Programación"
                if any(ph in title_low for ph in PLACEHOLDER_FILTER):
                    continue

                start_dt = parse_time(start_str)
                stop_dt = parse_time(stop_str)

                if start_dt and stop_dt:
                    if "tigo" in cid.lower() or "tigo" in title_low:
                        start_dt += timedelta(minutes=30)
                        stop_dt += timedelta(minutes=30)

                if is_internal and start_dt and stop_dt:
                    now_dt = datetime.now(timezone.utc).replace(tzinfo=None)
                    try:
                        orig_start_time = start_dt.time()
                        orig_stop_time = stop_dt.time()
                        start_dt = datetime.combine(now_dt.date(), orig_start_time)
                        stop_dt = datetime.combine(now_dt.date(), orig_stop_time)
                        if stop_dt <= start_dt:
                            stop_dt += timedelta(days=1)
                    except: pass

                if start_dt and stop_dt and (is_internal or (stop_dt > min_stop_dt and start_dt < max_start_dt)):
                    desc = desc_regex.search(extra)
                    desc_text = desc.group(1).strip()[:150] if desc else ""
                    programs.append({"cid": cid, "t": title_clean, "s": start_dt.strftime("%Y%m%d%H%M%S"), "e": stop_dt.strftime("%Y%m%d%H%M%S"), "d": desc_text})
    except Exception as e: print(f"   ⚠️ Error procesando {xml_path}: {e}")
    return channels, programs

# HABILITADOS EXCLUSIVAMENTE: Continente Americano, España, Rusia y Japón
ALLOWED_REGIONS = [
    # América del Sur
    "argentina", "paraguay", "uruguay", "brasil", "brazil", "chile", "bolivia",
    "peru", "perú", "colombia", "ecuador", "venezuela", "guyana", "suriname", "latam", "latino",
    # América Central y Caribe
    "costa rica", "guatemala", "honduras", "el salvador", "nicaragua", "panama", "panamá",
    "dominican", "puerto rico", "cuba", "jamaica", "barbados", "trinidad", "haiti", "haití", "caribbean",
    # América del Norte
    "mexico", "méxico", "usa", "united states", "eeuu", "canada", "canadá",
    # Europa / Asia autorizadas
    "spain", "españa", "russia", "rusia", "japan", "japón", "japon",
    # Fuentes internas/especiales
    "pluto tv", "flow", "free epg", "iptv-org", "internacional global", "latino mix", "latino pro", "latino helmer", "tvmax", "novasports"
]

def is_allowed_region(name):
    if not name: return False
    low = name.lower()
    return any(req in low for req in ALLOWED_REGIONS)

def process_country(item):
    name = item.get('cou', 'Desconocido')
    if not is_allowed_region(name):
        return None
    url = item.get('url')
    if not url: return None
    path = download_file(url, name)
    if path:
        c, p = extract_channels_and_programs(path)
        try: os.remove(path)
        except: pass
        return {"name": name, "channels": c, "programs": p, "age": item.get('age', 'Hoy'), "is_external": False}
    return None

def run():
    print("🚀 INICIANDO MOTOR NOVA-EPG ULTRA-FAST (v135)...")
    start_time = time.time()
    raw_files = get_files_list()
    files = [f for f in raw_files if is_allowed_region(f.get('cou', ''))] if raw_files else []
    if files:
        print(f"🌍 Filtrado regional aplicado: {len(files)} países autorizados (de {len(raw_files)} totales).")
    else:
        print("⚠️ Lista dinámica de Open-EPG no disponible. Continuando con todas las fuentes Premium (Flow, Free EPG, IPTV-Org, EPGshare)...")

    os.makedirs(TEMP_DIR, exist_ok=True)
    os.makedirs(EPG_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)
    sources = []

    # 1. Fuentes Internas
    if os.path.exists(TVMAX_FILE):
        c, p = extract_channels_and_programs(TVMAX_FILE, is_internal=True)
        sources.append({"name": "TVMAX", "channels": c, "programs": p, "age": "Ahora", "is_external": False})
    if os.path.exists(NOVASPORTS_FILE):
        c, p = extract_channels_and_programs(NOVASPORTS_FILE, is_internal=True)
        sources.append({"name": "NOVASPORTS", "channels": c, "programs": p, "age": "24/7", "is_external": False})
    if os.path.exists(MASTV_FILE):
        c, p = extract_channels_and_programs(MASTV_FILE, is_internal=True)
        sources.append({"name": "MASTV_PARAGUAY", "channels": c, "programs": p, "age": "Ahora", "is_external": False})

    # 2. Fuentes Externas Premium (v145 - 100% Verificadas y Operativas HTTP 200)
    print("📡 Procesando fuentes Premium operativas e internacionales...")
    premium_sources = [
        (FLOW_AR_URL, "Flow Argentina"),
        (FLOW_PY_URL, "Flow Paraguay"),
        (OPEN_EPG_URUGUAY_URL, "Open-EPG Uruguay"),
        ("https://www.open-epg.com/files/argentina.xml.gz", "Open-EPG Argentina"),
        ("https://www.open-epg.com/files/brazil.xml.gz", "Open-EPG Brasil"),
        ("https://www.open-epg.com/files/chile.xml.gz", "Open-EPG Chile"),
        ("https://www.open-epg.com/files/colombia.xml.gz", "Open-EPG Colombia"),
        ("https://www.open-epg.com/files/mexico.xml.gz", "Open-EPG México"),
        ("https://www.open-epg.com/files/spain.xml.gz", "Open-EPG España"),
        (FREE_EPG_PY_URL, "Free EPG Paraguay"),
        (FREE_EPG_AR_URL, "Free EPG Argentina"),
        (FREE_EPG_BR_URL, "Free EPG Brasil"),
        (FREE_EPG_CL_URL, "Free EPG Chile"),
        (FREE_EPG_UY_URL, "Free EPG Uruguay"),
        (FREE_EPG_CO_URL, "Free EPG Colombia"),
        (LATINO_PRO_URL, "Latino Pro"),
        ("https://raw.githubusercontent.com/acidjesuz/EPGTalk/master/Latino_guide.xml.gz", "EPGぜひ Latino Guide"),
        ("https://raw.githubusercontent.com/acidjesuz/EPGTalk/master/Sports_guide.xml.gz", "EPGぜひ Sports Guide"),
        ("https://epg.pw/xmltv/epg_BR.xml.gz", "EPG.PW Brazil"),
        ("https://epg.pw/xmltv/epg_US.xml.gz", "EPG.PW USA"),
        ("https://epgshare01.online/epgshare01/epg_ripper_US_SPORTS1.xml.gz", "EPGShare US Sports"),
        ("https://epgshare01.online/epgshare01/epg_ripper_UK1.xml.gz", "EPGShare UK"),
        (IPTV_ORG_PY_URL, "IPTV-Org Paraguay"),
        (IPTV_ORG_AR_URL, "IPTV-Org Argentina")
    ]
    
    for url, label in premium_sources:
        print(f"📥 Cargando {label}...")
        path = download_file(url, label)
        if path:
            c, p = extract_channels_and_programs(path)
            sources.append({"name": label, "channels": c, "programs": p, "age": "Ahora", "is_external": True})
            try: os.remove(path)
            except: pass

    # 3. Descarga paralela de Open-EPG
    print(f"🌍 Descarga paralela de {len(files)} países...")
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(process_country, files))
    for r in results:
        if r: sources.append(r)

    print("💾 Compilando resultados finales...")
    final_countries, search_db = [], []
    global_seen_names = set()
    for src in sources:
        country_slug = re.sub(r'[^a-zA-Z0-9]', '_', src['name']).lower()
        filename = f"epg_{country_slug}.json"
        country_db = []
        chan_map = {c['id']: {"id": c['id'], "n": c['name'], "l": c['logo'], "p": []} for c in src['channels']}
        for p in src['programs']:
            if p['cid'] in chan_map and len(chan_map[p['cid']]['p']) < 15:
                chan_map[p['cid']]['p'].append({"t": p['t'], "s": p['s'], "e": p['e'], "d": p['d']})
        for cdata in chan_map.values():
            name_norm = re.sub(r'[^a-z0-9]', '', cdata['n'].lower())
            if not name_norm: continue

            if not cdata['p']:
                cdata['p'] = [{"t": "Sin programación disponible", "s": datetime.now().strftime("%Y%m%d%H%M%S"), "e": (datetime.now() + timedelta(days=1)).strftime("%Y%m%d%H%M%S"), "d": "No hay programación disponible en este momento."}]

            if name_norm not in global_seen_names:
                global_seen_names.add(name_norm)
                search_db.append({"id": cdata['id'], "n": cdata['n'], "l": cdata['l'], "c": src['name'], "f": filename, "p": cdata['p'][:3]})
                cdata['p'].sort(key=lambda x: x['s'])
                country_db.append(cdata)
        if country_db:
            country_db.sort(key=lambda x: x['n'].lower())
            with open(os.path.join(DATA_DIR, filename), "w", encoding="utf-8") as f:
                json.dump(country_db, f, separators=(',', ':'), ensure_ascii=False)
            final_countries.append({"name": src['name'], "slug": country_slug, "file": filename, "count": len(country_db), "updated": src['age'], "external": src.get('is_external', False)})

    final_countries.sort(key=lambda x: x['name'].lower())
    with open(os.path.join(DATA_DIR, "countries.json"), "w", encoding="utf-8") as f:
        json.dump(final_countries, f, indent=2, ensure_ascii=False)
    search_db.sort(key=lambda x: x['n'].lower())
    with open(os.path.join(DATA_DIR, "search_db.json"), "w", encoding="utf-8") as f:
        json.dump(search_db, f, separators=(',', ':'), ensure_ascii=False)

    print("📺 Generando guide.xml.gz global optimizado (Deduplicado + Compresión Nivel 9)...")
    GZ_OUTPUT = os.path.join(EPG_DIR, "guide.xml.gz")
    def clean(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

    seen_channel_names = set()
    seen_programmes = set()

    with gzip.open(GZ_OUTPUT, 'wt', encoding='utf-8', compresslevel=9) as gz:
        gz.write('<?xml version="1.0" encoding="UTF-8"?>\n<tv generator-info-name="NovaEPG">\n')

        # 1. Deduplicar Canales Globalmente
        for src in sources:
            for c in src['channels']:
                name_norm = re.sub(r'[^a-z0-9]', '', c['name'].lower())
                if name_norm and name_norm not in seen_channel_names:
                    seen_channel_names.add(name_norm)
                    gz.write(f'  <channel id="{clean(c["id"])}"><display-name>{clean(c["name"])}</display-name>')
                    if c["logo"]: gz.write(f'<icon src="{clean(c["logo"])}" />')
                    gz.write('</channel>\n')

        # 2. Deduplicar Programas
        for src in sources:
            for p in src['programs']:
                prog_key = (p["cid"], p["s"], p["t"][:30])
                if prog_key not in seen_programmes:
                    seen_programmes.add(prog_key)
                    gz.write(f'  <programme start="{p["s"]} +0000" stop="{p["e"]} +0000" channel="{clean(p["cid"])}"><title lang="es">{clean(p["t"])}</title>')
                    if p["d"]: gz.write(f'<desc lang="es">{clean(p["d"])}</desc>')
                    gz.write('</programme>\n')

        gz.write('</tv>')

    print(f"✅ FINALIZADO EN {int(time.time() - start_time)} SEGUNDOS.")

if __name__ == "__main__":
    run()
