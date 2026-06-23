"""Construye el índice FAISS a partir de los PDFs en data/docs/.

Uso:
    python ingest.py

Esto es lo que corres cuando CAMBIA un documento (RF-05):
    1. Reemplaza/agrega el PDF en data/docs/
    2. Corre `python ingest.py`
    3. Commitea el nuevo data/faiss_index/ y redespliega

El índice se commitea al repo para que Streamlit Cloud no tenga que re-embeber al
arrancar (cold-start instantáneo y dentro del free tier de Gemini).
"""

from __future__ import annotations

from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src import config, loaders
from src.rag import get_embeddings


def main() -> None:
    config.require_google_api_key()

    print(f"📄 Leyendo PDFs desde {config.DOCS_DIR} ...")
    documents = loaders.load_documents()
    prose = [d for d in documents if d.metadata.get("chunk_type") == "prose"]
    tables = [d for d in documents if d.metadata.get("chunk_type") == "table"]
    print(f"   → {len(prose)} bloques de texto, {len(tables)} tablas")

    # Troceamos solo el texto; las tablas se indexan enteras para no romperlas.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    prose_chunks = splitter.split_documents(prose)
    chunks = prose_chunks + tables
    print(f"🧩 {len(chunks)} chunks totales ({len(prose_chunks)} de texto + {len(tables)} tablas)")

    print(f"🔢 Generando embeddings con {config.EMBEDDING_MODEL} ...")
    vectorstore = FAISS.from_documents(chunks, get_embeddings())

    config.INDEX_DIR.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(config.INDEX_DIR))
    print(f"✅ Índice FAISS guardado en {config.INDEX_DIR}")
    print("   Commitea data/faiss_index/ y vuelve a desplegar para publicar los cambios.")


if __name__ == "__main__":
    main()
