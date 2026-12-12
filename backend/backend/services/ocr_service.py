import base64
import json
import os
import re
import ssl
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from fastapi import HTTPException, UploadFile, status

try:
    import certifi
except ImportError:
    certifi = None

BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent
UPLOAD_DIR = BACKEND_DIR / "uploads"
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def _read_env_var(name: str) -> str:
    val = os.getenv(name, "").strip()
    if val:
        return val
    for env_path in (ROOT_DIR / ".env", BACKEND_DIR / ".env"):
        if env_path.is_file():
            for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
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


def _extract_with_gemini(image_path: Path, api_key: str) -> tuple[str, str | None]:
    mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
    img_b64 = base64.b64encode(image_path.read_bytes()).decode("utf-8")

    prompt = (
        "Transcrie exact scrisoarea pentru Moș Crăciun din această imagine în limba română. "
        "Corectează greșelile de ortografie și gramatică cauzate de scrisul de mână, "
        "păstrând sensul original și semnătura copilului de la final. "
        "Returnează DOAR textul scrisorii, fără explicații suplimentare."
    )

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mime, "data": img_b64}},
                ],
            }
        ]
    }

    endpoints = (
        [
            f"https://aiplatform.googleapis.com/v1/publishers/google/models/gemini-2.5-flash:generateContent?key={api_key}",
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
        ]
        if api_key.startswith("AQ.")
        else [
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
        ]
    )

    last_error = None
    for url in endpoints:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25, context=_ssl_context()) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                parts = data["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts).strip()
                if text:
                    return text, None
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")
            try:
                msg = json.loads(err_body).get("error", {}).get("message", err_body[:160])
            except Exception:
                msg = err_body[:160]
            last_error = f"Gemini ({exc.code}): {msg}"
        except Exception as exc:
            last_error = f"Eroare Gemini: {exc}"

    return "", last_error


def _call_ocr_space(image_path: Path, engine: str, language: str) -> tuple[str, str | None]:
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

    mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(
        f'Content-Disposition: form-data; name="file"; filename="{image_path.name}"\r\n'
        f"Content-Type: {mime}\r\n\r\n".encode()
    )
    body.extend(image_path.read_bytes())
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


def extract_text_from_image(image_path: Path) -> dict:
    gemini_key = _read_env_var("GEMINI_API_KEY")
    extracted_text = ""
    error = None

    if gemini_key:
        extracted_text, error = _extract_with_gemini(image_path, gemini_key)
    else:
        extracted_text, error = _call_ocr_space(image_path, engine="2", language="auto")
        if not extracted_text:
            fallback_text, fallback_err = _call_ocr_space(image_path, engine="1", language="ron")
            if fallback_text:
                extracted_text = fallback_text
                error = None
            elif not error:
                error = fallback_err

    age_match = re.search(r"\b([1-9]|1[0-7])\s*ani\b", extracted_text, re.IGNORECASE)
    detected_age = int(age_match.group(1)) if age_match else None

    name_match = re.search(
        r"(?:cu\s+drag|al\s+t[ăa]u|a\s+ta|m[ăa]\s+numesc|sunt)\s*[,:-]?\s*([A-ZĂÂÎȘȚ][a-zăâîșț]{2,20})",
        extracted_text,
        re.IGNORECASE,
    )
    detected_name = name_match.group(1).capitalize() if name_match else None

    return {
        "text": extracted_text,
        "detected_age": detected_age,
        "detected_name": detected_name,
        "ocr_error": error,
    }