import json
import os

json_path = "D:/novaplay/novacenter_repo/novaplay.json"
if os.path.exists(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    matches = []
    for cat in data:
        cat_title = cat.get("title", "")
        for ch in cat.get("items", []):
            name = ch.get("name", "")
            if "fox" in name.lower() or "sport" in name.lower() or "premium" in name.lower():
                matches.append({
                    "category": cat_title,
                    "name": name,
                    "epg_id": ch.get("epg_id", "NO TIENE"),
                    "url": ch.get("url", "")
                })

    print(f"=== CANALES DE DEPORTES / FOX / PREMIUM EN novaplay.json ({len(matches)}) ===")
    for m in matches:
        print(f"[{m['category']}] {m['name']} -> epg_id: {m['epg_id']}")
else:
    print("No se encontró novaplay.json")
