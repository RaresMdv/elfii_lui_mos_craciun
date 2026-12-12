"""Diagnostic OCR - rulează din rădăcina proiectului:   python diag_ocr.py
Nu modifică nimic și nu afișează cheia. Copiază tot ce apare și trimite-mi.
"""
import base64
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

try:
    import certifi
    CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:
    CTX = ssl.create_default_context()

ROOT = Path.cwd()
SKIP = {".venv", "venv", "node_modules", ".git", "__pycache__"}


def walk(name_glob):
    out = []
    for p in ROOT.rglob(name_glob):
        if not any(part in SKIP for part in p.parts):
            out.append(p)
    return out


print("=== 1. Unde sunt fișierele (rulat din:", ROOT, ")")
for p in walk("ocr_service.py"):
    txt = p.read_text(encoding="utf-8", errors="ignore")
    ver = "NOU (cu lanț de modele)" if "DEFAULT_GEMINI_MODELS" in txt else "VECHI (gemini-2.5-flash hardcodat)"
    print(f"  ocr_service.py  {p.relative_to(ROOT)}  ->  {ver}")
for p in walk("main.py"):
    print(f"  main.py         {p.relative_to(ROOT)}")
for p in walk("admin_router.py"):
    txt = p.read_text(encoding="utf-8", errors="ignore")
    print(f"  admin_router.py {p.relative_to(ROOT)}  ->  {'trimite ocr_error' if 'ocr_error' in txt else 'NU trimite ocr_error (vechi)'}")

print("\n=== 2. Cheia din .env")
key = os.getenv("GEMINI_API_KEY", "").strip()
src = "variabilă de mediu" if key else ""
if not key:
    for env in walk(".env"):
        for line in env.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY") and "=" in line:
                k, v = line.split("=", 1)
                if k.strip() == "GEMINI_API_KEY" and v.strip().strip('"').strip("'"):
                    key, src = v.strip().strip('"').strip("'"), str(env.relative_to(ROOT))
                    break
        if key:
            break
if not key:
    print("  !!! GEMINI_API_KEY nu a fost găsită în niciun .env (linia trebuie să fie fără #, fără spații: GEMINI_API_KEY=cheia)")
    for env in walk(".env"):
        print("  .env existent:", env.relative_to(ROOT))
    sys.exit(1)
kind = "Vertex express (AQ.)" if key.startswith("AQ.") else "AI Studio (AIza...)" if key.startswith("AIza") else "alt format"
print(f"  găsită în {src}: {key[:4]}…, {len(key)} caractere, tip: {kind}")
if key != key.strip() or " " in key:
    print("  !!! cheia conține spații")


def mask(s):
    return str(s).replace(key, "***")


def call(method, url, payload=None, timeout=90):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")
        try:
            body = json.loads(body).get("error", {}).get("message", body)
        except Exception:
            pass
        return e.code, mask(body)[:300]
    except Exception as e:
        return 0, mask(e)


print("\n=== 3. Modelele vizibile pentru cheia ta (generativelanguage)")
st, data = call("GET", f"https://generativelanguage.googleapis.com/v1beta/models?key={key}&pageSize=200")
if st == 200:
    names = [m["name"].split("/")[-1] for m in data.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
    flash = [n for n in names if "flash" in n]
    print("  modele flash disponibile:", ", ".join(flash) or "(niciunul)")
else:
    print(f"  ListModels -> HTTP {st}: {data}")

print("\n=== 4. Test real pe o poză")
uploads = [p for p in ROOT.rglob("*.jp*g") if "uploads" in p.parts and not any(x in SKIP for x in p.parts)]
if not uploads:
    print("  nu am găsit poze în folderul uploads; pune o poză în backend/uploads și rulează din nou")
    sys.exit(0)
img = max(uploads, key=lambda p: p.stat().st_mtime)
print("  poza:", img.relative_to(ROOT), f"({img.stat().st_size // 1024} KB)")
payload = {
    "contents": [{"role": "user", "parts": [
        {"text": "Transcrie în română textul scris de mână din această scrisoare către Moș Crăciun. Returnează doar textul."},
        {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(img.read_bytes()).decode()}},
    ]}],
}
models = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-2.5-flash"]
success = False
for model in models:
    urls = []
    if key.startswith("AQ."):
        urls.append(("vertex", f"https://aiplatform.googleapis.com/v1/publishers/google/models/{model}:generateContent?key={key}"))
    urls.append(("generativelanguage", f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"))
    for label, url in urls:
        st, data = call("POST", url, payload)
        if st == 200:
            try:
                parts = data["candidates"][0]["content"]["parts"]
                txt = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
            except Exception:
                txt = ""
            print(f"  [OK ] {model} via {label}: {len(txt)} caractere")
            if txt:
                print("  ---- text citit ----")
                print("  " + txt[:600].replace("\n", "\n  "))
                success = True
                break
            print("       răspuns gol:", mask(json.dumps(data, ensure_ascii=False))[:300])
        else:
            print(f"  [ERR] {model} via {label}: HTTP {st}: {data}")
    if success:
        break
print("\nREZULTAT:", "Gemini funcționează cu cheia ta." if success else "niciun model nu a răspuns - trimite-mi tot textul de mai sus.")
