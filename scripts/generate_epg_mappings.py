import json
import os
import re

json_path = "D:/novaplay/novacenter_repo/novaplay.json"
if os.path.exists(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    channels = []
    for cat in data:
        cat_title = cat.get("title", "")
        for ch in cat.get("items", []):
            if str(ch.get("status", "true")).lower() != "false":
                name = ch.get("name", "")
                epg_id = ch.get("epg_id", "")
                channels.append({"name": name, "epg_id": epg_id, "category": cat_title})

    print(f"Total canales activos en novaplay.json: {len(channels)}")

    # Generar un reporte de canales sin epg_id
    missing_epg = [c for c in channels if not c["epg_id"]]
    print(f"Canales sin epg_id explícito: {len(missing_epg)}")

    mapping = {}
    for c in channels:
        name = c["name"]
        norm = re.sub(r'[^a-z0-9]', '', name.lower())
        mapping[name] = {
            "norm": norm,
            "epg_id": c["epg_id"] or f"{norm}.py"
        }

    out_map_path = "N:/COPIANOVAPLAY/novaepg/data/channel_mapping.json"
    os.makedirs(os.path.dirname(out_map_path), exist_ok=True)
    with open(out_map_path, "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=2, ensure_ascii=False)
    print(f"✅ Mapeo completo generado en {out_map_path}")
else:
    print("No se encontró novaplay.json")
