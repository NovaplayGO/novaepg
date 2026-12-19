import os
import requests

token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

url = "https://api.github.com/repos/NovaplayGO/novaepg/actions/workflows/update.yml/dispatches"
data = {"ref": "main"}

if token:
    r = requests.post(url, headers=headers, json=data)
    print(f"Status: {r.status_code}")
    if r.status_code == 204:
        print("✅ Workflow disparado con éxito en GitHub Actions.")
    else:
        print(f"Respuesta: {r.text}")
else:
    print("No GH_TOKEN or GITHUB_TOKEN set.")
