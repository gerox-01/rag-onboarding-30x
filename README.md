# 🧭 Norte — Agente de onboarding de 30X

Agente conversacional que funciona como **primer punto de contacto para gente nueva en 30X**.
Responde preguntas sobre la organización basándose **exclusivamente** en los documentos internos
de onboarding, mantiene el contexto de la conversación y reconoce cuándo no sabe algo —
derivando a la persona correcta.

> **🔗 Demo en vivo:** _<pega aquí la URL de Streamlit Cloud tras desplegar>_

---

## ✨ Qué hace (requisitos cubiertos)

| Req | Descripción | Cómo se resuelve |
|-----|-------------|------------------|
| **RF-01** | Responde solo con los 3 PDFs, no inventa, dice cuándo no sabe | RAG con recuperación FAISS + `system prompt` de grounding estricto ([`src/prompts.py`](src/prompts.py)) |
| **RF-02** | Memoria de conversación dentro de la sesión | `history-aware retriever` que reformula preguntas de seguimiento ([`src/rag.py`](src/rag.py)) + `st.session_state` |
| **RF-03** | Escalado inteligente cuando no sabe | Mapa de escalado por área embebido en el prompt → deriva a Head of Sales / Programs / Chief of Staff, etc. |
| **RF-04** | Interfaz usable sin instrucciones | Chat de Streamlit con preguntas de ejemplo y fuentes citadas ([`app.py`](app.py)) |
| **RF-05** | Handoff documentado | Este README + [`docs/GAPS.md`](docs/GAPS.md) |

Extras: **moderación de entrada** anti prompt-injection ([`src/security.py`](src/security.py)) y
**observabilidad con LangSmith** (cada paso del pipeline es un span trazable).

---

## 🏗️ Arquitectura

```mermaid
flowchart LR
    subgraph Ingesta["Ingesta (offline · python ingest.py)"]
        PDF[3 PDFs] --> L[loaders.py<br/>texto + TABLAS→markdown]
        L --> C[chunking<br/>texto troceado · tablas enteras]
        C --> E1[embeddings Gemini]
        E1 --> F[(FAISS index<br/>committeado al repo)]
    end

    subgraph Runtime["Runtime (Streamlit)"]
        U[Usuario] --> M[moderación de entrada]
        M --> H[history-aware retriever<br/>reformula con memoria]
        H --> R[retrieval FAISS top-k]
        F -.-> R
        R --> G[generación Gemini<br/>grounding + escalado]
        G --> U
    end

    Runtime -.traces.-> LS[LangSmith]
```

**Decisiones de diseño:**
- **Índice pre-construido y committeado** (`data/faiss_index/`): en producción no se re-embebe al
  arrancar → cold-start instantáneo y dentro del free tier de Gemini.
- **Tablas → Markdown**: las preguntas clave (herramientas, programas, equipo, países) viven en
  tablas; se indexan enteras para no romperlas.
- **`history-aware retriever`**: una pregunta como *"¿y quién la lidera?"* se reescribe a
  *"¿quién lidera el área comercial?"* antes de recuperar → memoria real (RF-02).

---

## 🧰 Stack

- **UI:** Streamlit
- **Orquestación RAG:** LangChain (LCEL) — trazable en **LangSmith**
- **LLM:** Google Gemini `gemini-2.5-flash`
- **Embeddings:** Google `models/gemini-embedding-001`
- **Vector store:** FAISS (local, committeado)
- **Parsing PDF:** pdfplumber (texto + tablas)

---

## 🔑 Credenciales necesarias

| Variable | Obligatoria | Para qué | Dónde se consigue |
|----------|:-----------:|----------|-------------------|
| `GOOGLE_API_KEY` | ✅ | LLM + embeddings de Gemini | https://aistudio.google.com/app/apikey (gratis) |
| `LANGCHAIN_API_KEY` | ⬜ | Observabilidad con LangSmith | https://smith.langchain.com (gratis) |
| `LANGCHAIN_TRACING_V2` | ⬜ | Activa el tracing (`true`) | — |

La app funciona solo con `GOOGLE_API_KEY`; LangSmith es opcional.
**Nunca** se commitean secretos: `.env` está en `.gitignore`. Ver [`.env.example`](.env.example).

---

## 🚀 Correr localmente

```bash
# 1. Clonar e instalar
git clone <tu-repo> && cd onboarding-30x
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Configurar credenciales
cp .env.example .env
#   edita .env y pega tu GOOGLE_API_KEY

# 3. (Opcional) Reconstruir el índice — ya viene committeado
python ingest.py

# 4. Levantar la app
streamlit run app.py
#   abre http://localhost:8501
```

---

## 🔄 Actualizar la base de conocimiento (cuando cambia un documento)

El sistema está diseñado para que actualizar el conocimiento **no requiera tocar código**:

```bash
# 1. Reemplaza o agrega el PDF en data/docs/
# 2. Reconstruye el índice
python ingest.py
# 3. Commitea el nuevo índice y redespliega
git add data/docs data/faiss_index && git commit -m "kb: actualiza documentos"
git push        # Streamlit Cloud redespliega solo
```

Eso es todo: `ingest.py` re-extrae texto + tablas, re-trocea, re-embebe y regenera
`data/faiss_index/`.

---

## ☁️ Desplegar en Streamlit Community Cloud (gratis)

1. Sube este repo a GitHub (público).
2. Entra a https://share.streamlit.io → **New app** → elige el repo, branch `main`, archivo `app.py`.
3. En **Advanced settings → Secrets**, pega:
   ```toml
   GOOGLE_API_KEY = "tu_key"
   # opcionales (observabilidad):
   LANGCHAIN_API_KEY = "tu_key_langsmith"
   LANGCHAIN_TRACING_V2 = "true"
   LANGCHAIN_PROJECT = "onboarding-30x"
   ```
4. **Deploy.** Como el índice FAISS ya está committeado, el arranque es inmediato.

> Python recomendado en Cloud: 3.11 o 3.12 (selección en *Advanced settings*).

---

## 🔍 Observabilidad (LangSmith)

Con `LANGCHAIN_TRACING_V2=true` y `LANGCHAIN_API_KEY`, cada consulta genera una traza con todos
los pasos: reformulación → recuperación → reranking implícito → generación, con latencias y tokens.
Útil para depurar respuestas y demostrar el flujo. El sidebar de la app indica si está activo.

---

## 📁 Estructura

```
onboarding-30x/
├── app.py                  # UI Streamlit (chat + memoria de sesión)
├── ingest.py               # PDFs → chunks → índice FAISS
├── src/
│   ├── config.py           # configuración por env / st.secrets
│   ├── loaders.py          # extracción PDF (texto + tablas→markdown)
│   ├── prompts.py          # grounding + mapa de escalado
│   ├── rag.py              # cadena conversacional (LCEL, trazable)
│   └── security.py         # moderación de entrada
├── scripts/smoke_test.py   # valida RF-01/02/03 desde consola
├── data/
│   ├── docs/               # los 3 PDFs de onboarding
│   └── faiss_index/        # índice pre-construido (committeado)
├── docs/GAPS.md            # gaps detectados en los documentos
└── .env.example
```

---

## 🕳️ Gaps en los documentos

Ver [`docs/GAPS.md`](docs/GAPS.md). El más importante: **no hay canales de contacto** (nombre +
medio) para el Chief of Staff ni los líderes de área, lo que deja el escalado (RF-03) a medias.
En cuanto esos datos existan, basta editar el PDF y correr `ingest.py`.
