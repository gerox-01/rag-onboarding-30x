"""Configuración central de Norte 30X.

Lee la configuración desde variables de entorno. En local se cargan desde `.env`;
en Streamlit Community Cloud `app.py` inyecta `st.secrets` en `os.environ` ANTES de
importar este módulo, así que aquí solo leemos `os.environ` de forma uniforme.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Carga .env si existe (no-op en producción donde no hay archivo).
load_dotenv()

# --- Rutas del proyecto ---
BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "data" / "docs"
INDEX_DIR = BASE_DIR / "data" / "faiss_index"

# --- Modelos / parámetros ---
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))
RETRIEVAL_K = int(os.getenv("RETRIEVAL_K", "5"))

# --- Flag de UI: mostrar el panel "Fuentes consultadas" bajo cada respuesta ---
# Por defecto OFF. Para activarlo (p.ej. en la demo del video): SHOW_SOURCES=true
# en `.env` (local) o en los Secrets de Streamlit Cloud (y redesplegar).
SHOW_SOURCES = os.getenv("SHOW_SOURCES", "false").lower() == "true"

# --- Observabilidad: normaliza nombres viejos/nuevos de LangSmith ---
# LangChain acepta LANGCHAIN_* (clásico) y LANGSMITH_* (nuevo). Soportamos ambos.
if os.getenv("LANGSMITH_API_KEY") and not os.getenv("LANGCHAIN_API_KEY"):
    os.environ["LANGCHAIN_API_KEY"] = os.environ["LANGSMITH_API_KEY"]
if os.getenv("LANGSMITH_TRACING") and not os.getenv("LANGCHAIN_TRACING_V2"):
    os.environ["LANGCHAIN_TRACING_V2"] = os.environ["LANGSMITH_TRACING"]
os.environ.setdefault("LANGCHAIN_PROJECT", os.getenv("LANGCHAIN_PROJECT", "onboarding-30x"))

LANGSMITH_ENABLED = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true" and bool(
    os.getenv("LANGCHAIN_API_KEY")
)


def require_google_api_key() -> str:
    """Devuelve la API key de Gemini o lanza un error claro si falta."""
    if not GOOGLE_API_KEY:
        raise RuntimeError(
            "Falta GOOGLE_API_KEY. Configúrala en `.env` (local) o en los Secrets "
            "de Streamlit Cloud. Consíguela gratis en https://aistudio.google.com/app/apikey"
        )
    return GOOGLE_API_KEY
