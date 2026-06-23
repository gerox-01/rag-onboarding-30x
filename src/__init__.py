"""Norte 30X — agente conversacional de onboarding (RAG sobre documentos internos)."""

import os

# Fix OpenMP en macOS: faiss-cpu trae su propia libomp y a veces choca con otra
# copia ya cargada en el proceso ("OMP: Error #15 ... already initialized"), lo que
# aborta la app. Esto permite continuar de forma segura (no-op en Linux/Streamlit Cloud).
# Se define aquí, en el __init__ del paquete, para que corra ANTES de importar faiss.
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

__version__ = "0.1.0"
