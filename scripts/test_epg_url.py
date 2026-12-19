import requests
import gzip
import io

url = "https://iptv-org.github.io/epg/guides/uy.xml.gz"
print(f"Probando URL: {url}")

try:
    r = requests.get(url, timeout=30)
    print(f"Status Code: {r.status_code}")
    if r.status_code == 200:
        with gzip.open(io.BytesIO(r.content), 'rt', encoding='utf-8', errors='ignore') as f:
            content = f.read(2000)
        print("✅ Descarga y descompresión GZ exitosa. Primeros 2000 caracteres:")
        print(content[:500])
        if "espn" in content.lower():
            print("✅ ¡Canal ESPN encontrado en la guía de Uruguay!")
        else:
            print("⚠️ No se encontró 'espn' en los primeros caracteres, buscando en todo el archivo...")
            with gzip.open(io.BytesIO(r.content), 'rt', encoding='utf-8', errors='ignore') as f:
                full_text = f.read()
            if "espn" in full_text.lower():
                print("✅ ¡Canal ESPN encontrado en el contenido completo de Uruguay!")
            else:
                print("❌ No se encontró ESPN en la guía de Uruguay.")
    else:
        print(f"❌ Error HTTP {r.status_code}")
except Exception as e:
    print(f"❌ Excepción: {e}")
