import json
import os
import re

json_path = "D:/novaplay/novacenter_repo/novaplay.json"
if os.path.exists(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    channels_to_search = []
    for cat in data:
        for ch in cat.get("items", []):
            if str(ch.get("status", "true")).lower() != "false":
                name = ch.get("name", "")
                epg_id = ch.get("epg_id", "")
                if not epg_id and name not in channels_to_search:
                    channels_to_search.append(name)

    print(f"=== CANALES ACTIVOS SIN EPG_ID EN novaplay.json ({len(channels_to_search)}) ===")
    for idx, name in enumerate(channels_to_search, 1):
        print(f"{idx}. {name}")

    # Generar artefacto de reporte para el usuario
    report_path = "N:/COPIANOVAPLAY/novaepg/missing_channels_report.txt"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("=== REPORTE DE CANALES SIN EPG EN novaplay.json ===\n")
        f.write(f"Total canales sin epg_id: {len(channels_to_search)}\n\n")
        for name in channels_to_search:
            f.write(f"- {name}\n")
    print(f"\n📄 Reporte guardado en {report_path}")
else:
    print("No se encontró novaplay.json")
