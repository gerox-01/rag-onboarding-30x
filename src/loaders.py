"""Carga de PDFs a documentos de LangChain, preservando tablas.

Las preguntas clave del onboarding (herramientas, programas, equipo, países) viven
en TABLAS. pdfplumber extrae el texto plano y, además, las tablas estructuradas; las
convertimos a Markdown para que el LLM las lea bien y las pueda citar/listar.

Estrategia de chunking:
- El texto de cada página es un documento (luego se trocea con el text splitter).
- Cada tabla es un documento independiente que NUNCA se parte, para no romperla.
"""

from __future__ import annotations

from pathlib import Path

# pyrefly: ignore [missing-import]
import pdfplumber
from langchain_core.documents import Document

# Títulos legibles por archivo (para citar la fuente con claridad).
DOC_TITLES = {
    "30X_Doc1_Organizacion.pdf": "Doc1 · Organización (qué es 30X, presencia, cultura)",
    "30X_Doc2_Programas_Operacion.pdf": "Doc2 · Programas y operación (cohortes, plataformas, métricas)",
    "30X_Doc3_Equipo_Herramientas.pdf": "Doc3 · Equipo y herramientas (roles, stack, primera semana)",
}


def _table_to_markdown(table: list[list[str | None]]) -> str:
    """Convierte una tabla de pdfplumber (lista de filas) a una tabla Markdown."""
    rows = [
        [(cell or "").strip().replace("\n", " ") for cell in row]
        for row in table
        if row and any(cell for cell in row)
    ]
    if not rows:
        return ""

    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]  # normaliza ancho

    header = rows[0]
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in rows[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def load_documents(docs_dir: Path | None = None) -> list[Document]:
    """Lee todos los PDFs del directorio y devuelve documentos de LangChain.

    Cada documento lleva metadata: ``source`` (archivo), ``title`` (título legible),
    ``page`` y ``chunk_type`` ("prose" | "table").
    """
    from src import config

    docs_dir = docs_dir or config.DOCS_DIR
    documents: list[Document] = []

    pdf_paths = sorted(Path(docs_dir).glob("*.pdf"))
    if not pdf_paths:
        raise FileNotFoundError(f"No se encontraron PDFs en {docs_dir}")

    for pdf_path in pdf_paths:
        title = DOC_TITLES.get(pdf_path.name, pdf_path.stem)
        with pdfplumber.open(pdf_path) as pdf:
            for page_number, page in enumerate(pdf.pages, start=1):
                base_meta = {
                    "source": pdf_path.name,
                    "title": title,
                    "page": page_number,
                }

                text = (page.extract_text() or "").strip()
                if text:
                    documents.append(
                        Document(
                            page_content=text,
                            metadata={**base_meta, "chunk_type": "prose"},
                        )
                    )

                for table in page.extract_tables() or []:
                    md = _table_to_markdown(table)
                    if md:
                        documents.append(
                            Document(
                                page_content=f"Tabla extraída de {pdf_path.name} (pág. {page_number}):\n\n{md}",
                                metadata={**base_meta, "chunk_type": "table"},
                            )
                        )

    return documents
