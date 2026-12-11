import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "elfii_mos_craciun")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

JWT_SECRET = os.getenv("JWT_SECRET", "cheie-secreta-hackathon-2026")
JWT_ALGORITHM = "HS256"