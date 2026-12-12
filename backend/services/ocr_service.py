import base64
import io
import json
import logging
import os
import re
import ssl
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from fastapi import HTTPException, UploadFile, status

try:
    import certifi
except ImportError:
    certifi = None

logger = logging.getLogger("uvicorn.error")

BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent
UPLOAD_DIR = BACKEND_DIR / "uploads"
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MIME_BY_EXT = {".png": "image/png", ".webp": "image/webp"}  # restul => image/jpeg

# Modelele sunt încercate pe rând până răspunde unul. gemini-2.5-flash e ultimul:
# Google l-a limitat la conturile care l-au folosit deja, deci o cheie nouă primește 404 pe el.
# Poți forța alt model din .env: GEMINI_MODEL=gemini-3.8-flash  (sau o listă separată prin virgulă)
DEFAULT_GEMINI_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
]
GEMINI_TIMEOUT_S = 60
GEMINI_TOTAL_BUDGET_S = 110

OCR_PROMPT = (
    "Ești un asistent care transcrie scrisori scrise de mână de copii către Moș Crăciun, în limba română. "
    "Imaginea conține o scrisoare (poate fi cursivă, înclinată, mică, cu desene sau margini decorative). "
    "Transcrie TOT textul scrisorii, în ordine, păstrând sensul și semnătura de la final. "
    "Folosește diacriticele corecte (ă, â, î, ș, ț) și corectează doar greșelile evidente cauzate de scrisul de mână. "
    "Nu inventa text care nu se vede și ignoră desenele. "
    "Răspunde DOAR cu un obiect JSON cu câmpurile: "
    '"text" (transcrierea completă, cu rând nou între paragrafe; șir gol dacă nu se poate citi nimic), '
    '"name" (prenumele copilului din semnătură, ex. după „Cu drag,”, sau null), '
    '"age" (vârsta copilului în ani, număr între 1 și 17, DOAR dacă e scrisă explicit în scrisoare, altfel null).'
)


def _read_env_var(name: str) -> str:
    val = os.getenv(name, "").strip()
    if val:
        return val
    for env_path in (ROOT_DIR / ".env", BACKEND_DIR / ".env"):
        if env_path.is_file():
            # utf-8-sig: ignoră BOM-ul pe care Notepad/Windows îl pune la începutul fișierului
            for line in env_path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                if k.strip() == name:
                    return v.strip().strip('"').strip("'")
    return ""


def _ssl_context() -> ssl.SSLContext:
    return ssl.create_default_context(cafile=certifi.where()) if certifi else ssl.create_default_context()


def save_letter_image(file: UploadFile) -> tuple[Path, str]:
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format invalid. Sunt permise doar imagini JPG, PNG sau WEBP."
        )
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOAD_DIR / filename

    content = file.file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Imaginea depășește limita de 5 MB."
        )
    dest.write_bytes(content)
    return dest, f"/uploads/{filename}"


def _prepare_image(image_path: Path) -> tuple[bytes, str]:
    """Citește imaginea; dacă Pillow e instalat, îndreaptă poza rotită de telefon (EXIF)
    și o micșorează când e uriașă. Fără Pillow, trimite fișierul neschimbat."""
    data = image_path.read_bytes()
    mime = MIME_BY_EXT.get(image_path.suffix.lower(), "image/jpeg")
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return data, mime
    try:
        with Image.open(io.BytesIO(data)) as im:
            rotated = im.getexif().get(274, 1) not in (0, 1)
            too_big = max(im.size) > 2400
            if not rotated and not too_big:
                return data, mime
            im = ImageOps.exif_transpose(im)
            if too_big:
                im.thumbnail((2400, 2400))
            out = io.BytesIO()
            im.convert("RGB").save(out, format="JPEG", quality=90)
            return out.getvalue(), "image/jpeg"
    except Exception as exc:
        logger.warning("OCR: nu am putut pregăti imaginea (%s), o trimit neschimbată.", exc)
        return data, mime


def _clean_romanian_ocr_text(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"^\[Note:.*?\]\s*", "", raw, flags=re.IGNORECASE | re.DOTALL)
    replacements = {
        "à": "ă", "À": "Ă", "å": "ă", "Å": "Ă",
        "ş": "ș", "Ş": "Ș", "ţ": "ț", "Ţ": "Ț",
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    text = re.sub(r"([a-zăâîșțA-ZĂÂÎȘȚ]{2,})\s*-\s*\r?\n\s*([a-zăâîșț]{2,})", r"\1\2", text)
    lines = [re.sub(r"\s{2,}", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


# ---------------------------------------------------------------- Gemini

def _post_json(url: str, payload: dict, timeout: float) -> tuple[int, dict | None, str]:
    """Returnează (status_http, json_sau_None, mesaj_eroare). status 0 = eroare de rețea."""
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=_ssl_context()) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8")), ""
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        try:
            msg = json.loads(body).get("error", {}).get("message", body[:200])
        except Exception:
            msg = body[:200]
        return exc.code, None, msg
    except Exception as exc:
        return 0, None, str(exc)


def _gemini_models() -> list[str]:
    configured = [m.strip() for m in _read_env_var("GEMINI_MODEL").split(",") if m.strip()]
    models = list(configured)
    for m in DEFAULT_GEMINI_MODELS:
        if m not in models:
            models.append(m)
    return models


def _gemini_urls(model: str, api_key: str) -> list[str]:
    generative = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    if api_key.startswith("AQ."):  # chei Vertex AI "express mode"
        vertex = f"https://aiplatform.googleapis.com/v1/publishers/google/models/{model}:generateContent?key={api_key}"
        return [vertex, generative]
    return [generative]


def _parse_letter_json(raw: str) -> dict:
    """Modelul răspunde cu JSON; dacă n-a făcut-o, tratăm tot răspunsul drept text al scrisorii."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
    try:
        obj = json.loads(cleaned)
    except Exception:
        return {"text": _clean_romanian_ocr_text(raw), "name": None, "age": None}
    if not isinstance(obj, dict):
        return {"text": _clean_romanian_ocr_text(raw), "name": None, "age": None}

    text = obj.get("text")
    text = _clean_romanian_ocr_text(text) if isinstance(text, str) else ""

    name = obj.get("name")
    name = name.strip(" .,!:;\"'„”") if isinstance(name, str) else None
    if not name or len(name) > 40:
        name = None

    age = obj.get("age")
    try:
        age = int(age) if age is not None else None
    except (TypeError, ValueError):
        age = None
    if age is not None and not 1 <= age <= 17:
        age = None

    return {"text": text, "name": name, "age": age}


def _read_gemini_response(data: dict) -> tuple[dict | None, str | None]:
    block = (data.get("promptFeedback") or {}).get("blockReason")
    if block:
        return None, f"Gemini a blocat imaginea ({block})."
    candidates = data.get("candidates") or []
    if not candidates:
        return None, "Gemini nu a returnat niciun rezultat."
    cand = candidates[0]
    parts = (cand.get("content") or {}).get("parts") or []
    raw = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    if not raw:
        return None, f"Gemini a răspuns gol (finishReason: {cand.get('finishReason', 'necunoscut')})."
    return _parse_letter_json(raw), None


def _is_bad_key(status_code: int, message: str) -> bool:
    low = message.lower()
    return status_code in (400, 401, 403) and ("api key" in low or "api_key" in low)


def _extract_with_gemini(image_bytes: bytes, mime: str, api_key: str) -> tuple[dict | None, str | None]:
    payload = {
        "contents": [{
            "role": "user",
            "parts": [
                {"text": OCR_PROMPT},
                {"inline_data": {"mime_type": mime, "data": base64.b64encode(image_bytes).decode("ascii")}},
            ],
        }],
        "generationConfig": {"responseMimeType": "application/json"},
    }

    started = time.monotonic()
    errors: list[str] = []

    def summary() -> str | None:
        return " | ".join(errors[-4:]) or None

    for model in _gemini_models():
        key_rejected_everywhere = True
        for url in _gemini_urls(model, api_key):
            if time.monotonic() - started > GEMINI_TOTAL_BUDGET_S:
                return None, summary() or "Gemini nu a răspuns la timp."
            code, data, msg = _post_json(url, payload, GEMINI_TIMEOUT_S)
            if data is not None:
                result, err = _read_gemini_response(data)
                if result is not None:
                    logger.info("OCR Gemini reușit cu modelul %s", model)
                    return result, None
                key_rejected_everywhere = False
                errors.append(f"{model}: {err}"[:160])
            else:
                key_rejected_everywhere = key_rejected_everywhere and _is_bad_key(code, msg)
                errors.append((f"{model}: Gemini ({code}): {msg}" if code else f"{model}: eroare conexiune: {msg}")[:160])
            logger.warning("OCR Gemini: %s", errors[-1])
        if key_rejected_everywhere:
            # cheie invalidă/expirată: alt model nu ajută
            return None, errors[-1]
    return None, summary() or "Gemini nu a răspuns."


# ------------------------------------------------------------- OCR.space

def _call_ocr_space(image_bytes: bytes, mime: str, filename: str, engine: str, language: str) -> tuple[str, str | None]:
    ocr_key = _read_env_var("OCR_API_KEY") or "helloworld"
    boundary = f"----ElfiiBoundary{uuid.uuid4().hex}"
    fields = {
        "apikey": ocr_key,
        "language": language,
        "OCREngine": engine,
        "scale": "true",
        "isOverlayRequired": "false",
    }

    body = bytearray()
    for key, val in fields.items():
        body.extend(f"--{boundary}\r\n".encode())
        body.extend(f'Content-Disposition: form-data; name="{key}"\r\n\r\n{val}\r\n'.encode())

    body.extend(f"--{boundary}\r\n".encode())
    body.extend(
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: {mime}\r\n\r\n".encode()
    )
    body.extend(image_bytes)
    body.extend(f"\r\n--{boundary}--\r\n".encode())

    req = urllib.request.Request(
        "https://api.ocr.space/parse/image",
        data=bytes(body),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=25, context=_ssl_context()) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        return "", f"Eroare conexiune OCR: {exc}"

    if payload.get("IsErroredOnProcessing"):
        err = payload.get("ErrorMessage") or payload.get("ErrorDetails") or "Eroare necunoscută OCR"
        if isinstance(err, list):
            err = "; ".join(str(x) for x in err)
        return "", str(err)

    parsed = payload.get("ParsedResults") or []
    if not parsed:
        return "", None

    raw_text = parsed[0].get("ParsedText") or ""
    return _clean_romanian_ocr_text(raw_text), None


# ------------------------------------------------------------ public API

def _guess_age_and_name(text: str) -> tuple[int | None, str | None]:
    age_match = re.search(r"\b([1-9]|1[0-7])\s*ani\b", text, re.IGNORECASE)
    detected_age = int(age_match.group(1)) if age_match else None

    name_match = re.search(
        r"(?:cu\s+drag|al\s+t[ăa]u|a\s+ta|m[ăa]\s+numesc|sunt)\s*[,:-]?\s*([A-ZĂÂÎȘȚ][a-zăâîșț]{2,20})",
        text,
        re.IGNORECASE,
    )
    detected_name = name_match.group(1).capitalize() if name_match else None
    return detected_age, detected_name


def extract_text_from_image(image_path: Path) -> dict:
    image_bytes, mime = _prepare_image(image_path)
    gemini_key = _read_env_var("GEMINI_API_KEY") or _read_env_var("GOOGLE_API_KEY")

    text, name, age, error = "", None, None, None

    if gemini_key:
        result, error = _extract_with_gemini(image_bytes, mime, gemini_key)
        if result:
            text, name, age = result["text"], result["name"], result["age"]
            if not text:
                error = "Gemini nu a găsit text lizibil în imagine."
    else:
        # OCR.space nu citește scrisul de mână cursiv; e doar o plasă de siguranță pentru text tipărit.
        text, error = _call_ocr_space(image_bytes, mime, image_path.name, engine="2", language="auto")
        if not text:
            fallback_text, fallback_err = _call_ocr_space(image_bytes, mime, image_path.name, engine="1", language="ron")
            if fallback_text:
                text, error = fallback_text, None
            elif not error:
                error = fallback_err
        if not text:
            error = (error + " — " if error else "") + (
                "Lipsește GEMINI_API_KEY din backend/.env (necesar pentru scris de mână)."
            )

    if text and (age is None or name is None):
        guessed_age, guessed_name = _guess_age_and_name(text)
        age = age if age is not None else guessed_age
        name = name or guessed_name

    return {
        "text": text,
        "detected_age": age,
        "detected_name": name,
        "ocr_error": None if text else error,
    }


if __name__ == "__main__":
    # Test rapid din terminal, fără frontend:  python services/ocr_service.py poza.jpg
    import sys

    logging.basicConfig(level=logging.INFO)
    if len(sys.argv) != 2:
        sys.exit("Utilizare: python services/ocr_service.py cale/catre/poza.jpg")
    print(json.dumps(extract_text_from_image(Path(sys.argv[1])), ensure_ascii=False, indent=2))
