"""Norte 30X — interfaz de chat de onboarding (Streamlit).

Cumple:
  RF-02  memoria de conversación (st.session_state + history-aware retriever)
  RF-04  interfaz usable por alguien no técnico, sin instrucciones previas
La lógica de grounding (RF-01) y escalado (RF-03) vive en src/.
"""

from __future__ import annotations

import os

import streamlit as st

# --- Inyecta los Secrets de Streamlit Cloud en el entorno ANTES de importar src/ ---
# Así config.py y LangSmith leen las claves de forma uniforme (env vars).
try:
    for _key, _value in st.secrets.items():
        os.environ.setdefault(_key, str(_value))
except Exception:  # no hay secrets.toml en local: se usa .env
    pass

from langchain_core.messages import AIMessage, HumanMessage  # noqa: E402

from src import config  # noqa: E402
from src.rag import build_chain  # noqa: E402
from src.security import BLOCKED_MESSAGE, moderate  # noqa: E402

# ----------------------------------------------------------------------------- #
#  Configuración de página
# ----------------------------------------------------------------------------- #
st.set_page_config(
    page_title="Norte · Onboarding 30X",
    page_icon="🧭",
    layout="centered",
    initial_sidebar_state="expanded",
)

WELCOME = (
    "¡Hola! Soy **Norte**, tu agente de onboarding de 30X 🧭\n\n"
    "Respondo tus dudas sobre la organización usando solo los documentos internos. "
    "Pregúntame lo que quieras — por ejemplo, qué hace cada área, qué herramientas "
    "usamos o qué se espera de ti en tu primera semana."
)

EXAMPLES = [
    "¿Qué es 30X, quiénes lo fundaron y en qué países tiene presencia?",
    "¿Cuáles son las herramientas que usa el equipo y para qué sirve cada una?",
    "Acabo de entrar. ¿Qué se espera de mí esta primera semana?",
    "¿Cómo funciona una cohorte de programa online de principio a fin?",
    "¿A quién le escribo si tengo un bloqueo técnico?",
]


# ----------------------------------------------------------------------------- #
#  Recursos cacheados
# ----------------------------------------------------------------------------- #
@st.cache_resource(show_spinner="Cargando la base de conocimiento…")
def get_chain():
    return build_chain()


def to_lc_history(messages: list[dict]) -> list:
    """Convierte el historial de sesión a mensajes de LangChain."""
    history = []
    for m in messages:
        if m["role"] == "user":
            history.append(HumanMessage(content=m["content"]))
        else:
            history.append(AIMessage(content=m["content"]))
    return history


def render_sources(context_docs) -> None:
    """Muestra las fuentes consultadas (transparencia / grounding)."""
    if not context_docs:
        return
    seen = []
    for doc in context_docs:
        label = f"{doc.metadata.get('source', '?')} · pág. {doc.metadata.get('page', '?')}"
        if label not in seen:
            seen.append(label)
    with st.expander(f"📚 Fuentes consultadas ({len(seen)})"):
        for label in seen:
            st.caption(f"• {label}")


# ----------------------------------------------------------------------------- #
#  Sidebar
# ----------------------------------------------------------------------------- #
with st.sidebar:
    st.markdown("## 🧭 Norte · Onboarding 30X")
    st.caption("Primer punto de contacto para gente nueva en 30X.")
    st.divider()

    st.markdown("**Prueba con una pregunta:**")
    for i, example in enumerate(EXAMPLES):
        if st.button(example, key=f"ex_{i}", use_container_width=True):
            st.session_state.pending = example

    st.divider()
    if st.button("🗑️ Limpiar conversación", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Base de conocimiento: 3 documentos internos de onboarding de 30X.")
    if config.LANGSMITH_ENABLED:
        st.caption(f"🔍 Observabilidad: LangSmith activo · proyecto `{os.getenv('LANGCHAIN_PROJECT')}`")
    else:
        st.caption("🔍 Observabilidad: LangSmith inactivo (opcional)")


# ----------------------------------------------------------------------------- #
#  Estado y render del historial
# ----------------------------------------------------------------------------- #
if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("Norte 🧭")
st.caption("Agente de onboarding de 30X — responde solo con los documentos internos.")

if not st.session_state.messages:
    with st.chat_message("assistant", avatar="🧭"):
        st.markdown(WELCOME)

for message in st.session_state.messages:
    avatar = "🧭" if message["role"] == "assistant" else None
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])


# ----------------------------------------------------------------------------- #
#  Entrada del usuario (input directo o ejemplo del sidebar)
# ----------------------------------------------------------------------------- #
prompt = st.chat_input("Escribe tu pregunta sobre 30X…")
if not prompt and st.session_state.get("pending"):
    prompt = st.session_state.pop("pending")

if prompt:
    # Render del mensaje del usuario
    with st.chat_message("user"):
        st.markdown(prompt)

    # Historial ANTES de añadir el turno actual (es el contexto previo)
    chat_history = to_lc_history(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Capa de moderación (RF: defensa anti prompt-injection)
    is_safe, _reason = moderate(prompt)

    with st.chat_message("assistant", avatar="🧭"):
        if not is_safe:
            st.markdown(BLOCKED_MESSAGE)
            answer = BLOCKED_MESSAGE
        else:
            try:
                chain = get_chain()
                sources: list = []

                def stream():
                    for chunk in chain.stream(
                        {"input": prompt, "chat_history": chat_history}
                    ):
                        if "context" in chunk and not sources:
                            sources.extend(chunk["context"])
                        if "answer" in chunk:
                            yield chunk["answer"]

                answer = st.write_stream(stream())
                render_sources(sources)
            except Exception as exc:  # noqa: BLE001
                answer = (
                    "Ups, tuve un problema procesando tu pregunta. "
                    "Verifica que la `GOOGLE_API_KEY` esté configurada y vuelve a intentar.\n\n"
                    f"_Detalle técnico: {exc}_"
                )
                st.error(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
