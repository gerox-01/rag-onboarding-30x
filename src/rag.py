"""Cadena RAG conversacional del agente de onboarding de 30X.

Arquitectura (LCEL, totalmente trazable en LangSmith):

    pregunta + historial
        │
        ▼  create_history_aware_retriever
    reformula la pregunta como autónoma (usa el historial → RF-02)
        │
        ▼  retriever FAISS (top-k)
    recupera fragmentos relevantes de los 3 documentos
        │
        ▼  create_stuff_documents_chain (build_qa_system_prompt)
    genera respuesta fundamentada + escalado (RF-01 / RF-03)

Cada paso aparece como un span en LangSmith cuando el tracing está activo.
"""

from __future__ import annotations

from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from src import config
from src.prompts import CONTEXTUALIZE_SYSTEM_PROMPT, build_qa_system_prompt


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    config.require_google_api_key()
    return GoogleGenerativeAIEmbeddings(model=config.EMBEDDING_MODEL)


def get_llm() -> ChatGoogleGenerativeAI:
    config.require_google_api_key()
    return ChatGoogleGenerativeAI(
        model=config.LLM_MODEL,
        temperature=config.LLM_TEMPERATURE,
        convert_system_message_to_human=False,
    )


def load_vectorstore():
    """Carga el índice FAISS pre-construido (committeado en el repo)."""
    if not (config.INDEX_DIR / "index.faiss").exists():
        raise FileNotFoundError(
            f"No existe el índice FAISS en {config.INDEX_DIR}. "
            "Córrelo primero con:  python ingest.py"
        )
    return FAISS.load_local(
        str(config.INDEX_DIR),
        get_embeddings(),
        allow_dangerous_deserialization=True,  # índice propio y confiable
    )


def build_chain():
    """Construye la cadena conversacional completa (retrieval + generación)."""
    vectorstore = load_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": config.RETRIEVAL_K})
    llm = get_llm()

    # 1) Reformula la pregunta usando el historial (memoria de conversación).
    contextualize_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", CONTEXTUALIZE_SYSTEM_PROMPT),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )
    history_aware_retriever = create_history_aware_retriever(
        llm, retriever, contextualize_prompt
    )

    # 2) Genera la respuesta fundamentada con el contexto recuperado.
    qa_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", build_qa_system_prompt()),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )
    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)

    return create_retrieval_chain(history_aware_retriever, question_answer_chain)
