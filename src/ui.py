"""Tema visual del agente de onboarding 30X — dark + verde neón "Ferxxo" + glass (Apple Liquid Glass).

Toda la apariencia vive aquí: una hoja de estilos inyectada con CSS + helpers de render
(orbe/saludo, barra superior compacta y los chips de sugerencias sobre el input).
El nombre del asistente sale de `config.ASSISTANT_NAME` (cámbialo en una línea).
Para cambiar el verde exacto, edita las variables `--neon*` en `:root`.
"""

from __future__ import annotations

import streamlit as st

from src import config

THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

:root{
  --bg:#000000;
  --neon:#b8ff2e;          /* verde neón principal (Ferxxo) */
  --neon-soft:#d6ff7a;
  --neon-deep:#3fae2a;
  --glow:rgba(184,255,46,.42);
  --glow-soft:rgba(184,255,46,.12);
  --text:#e8ece8;
  --text-dim:#8a948a;
  /* glass */
  --glass-bg:rgba(255,255,255,.055);
  --glass-brd:rgba(255,255,255,.13);
  --glass-hi:rgba(255,255,255,.20);
  --glass-blur:blur(22px) saturate(180%);
}

/* Fondo negro con halos verdes (arriba y abajo) para que el glass tenga qué "frostear" */
[data-testid="stAppViewContainer"]{
  background:
    radial-gradient(820px 480px at 50% -12%, var(--glow-soft), transparent 60%),
    radial-gradient(720px 420px at 50% 116%, rgba(184,255,46,.08), transparent 60%),
    var(--bg);
}
[data-testid="stHeader"]{ background:transparent; }
[data-testid="stMainBlockContainer"], .block-container{ padding-top:2.2rem; max-width:840px; }

/* Tipografía */
html, body, [class*="css"]{ font-family:'Inter',sans-serif; }
h1,h2,h3{ font-family:'Space Grotesk',sans-serif; color:var(--text); letter-spacing:-.01em; }
p, li, span, label{ color:var(--text); }
a{ color:var(--neon) !important; }

/* ---------- Hero (estado inicial) ---------- */
.rumbo-hero{ text-align:center; padding:2.2rem 0 1.1rem; }
.rumbo-orb{
  width:128px; height:128px; border-radius:50%; margin:0 auto 1.6rem; position:relative;
  background:radial-gradient(circle at 33% 28%, #f1ffd0 0%, var(--neon) 24%,
            var(--neon-deep) 56%, #073d12 80%, #021a0a 100%);
  box-shadow:0 0 72px 14px var(--glow),
             inset -8px -10px 30px rgba(0,0,0,.55),
             inset 8px 8px 26px rgba(255,255,255,.18);
  animation:rumboFloat 5s ease-in-out infinite;
}
.rumbo-orb::after{
  content:""; position:absolute; inset:0; border-radius:50%;
  background:radial-gradient(circle at 70% 78%, var(--glow), transparent 46%);
  mix-blend-mode:screen;
}
@keyframes rumboFloat{ 0%,100%{ transform:translateY(0) } 50%{ transform:translateY(-12px) } }
.rumbo-greet{ color:var(--text-dim); font-size:1rem; margin-bottom:.35rem; }
.rumbo-title{
  font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:2.7rem;
  line-height:1.05; color:#fff; margin:0;
}
.rumbo-sub{ color:var(--text-dim); margin-top:.9rem; font-size:.95rem; }
.rumbo-sub b{ color:var(--neon-soft); }

/* ---------- Barra superior (cuando ya hay conversación) ---------- */
.rumbo-topbar{ display:flex; align-items:center; gap:.55rem; justify-content:center; padding:.2rem 0 1.1rem; }
.rumbo-orb-mini{
  width:28px; height:28px; border-radius:50%;
  background:radial-gradient(circle at 33% 28%, #f1ffd0, var(--neon) 30%, var(--neon-deep) 66%, #052b0e 100%);
  box-shadow:0 0 16px 3px var(--glow);
}
.rumbo-topbar b{ font-family:'Space Grotesk',sans-serif; color:#fff; letter-spacing:.02em; }
.rumbo-topbar span{ color:var(--text-dim); font-size:.85rem; }

/* ---------- Sugerencias (chips glass sobre el input) ---------- */
.rumbo-chips-hint{
  text-align:center; color:var(--text-dim); font-size:.82rem;
  margin:.2rem 0 .55rem; letter-spacing:.02em;
}

/* ---------- Sidebar (glass oscuro) ---------- */
[data-testid="stSidebar"]{
  background:rgba(8,10,8,.55); backdrop-filter:var(--glass-blur);
  -webkit-backdrop-filter:var(--glass-blur); border-right:1px solid rgba(255,255,255,.07);
}
[data-testid="stSidebar"] h2{ color:#fff; font-family:'Space Grotesk',sans-serif; }

/* ---------- Botones glass (chips + limpiar) ---------- */
.stButton > button{
  background:var(--glass-bg); backdrop-filter:var(--glass-blur);
  -webkit-backdrop-filter:var(--glass-blur);
  border:1px solid var(--glass-brd); border-radius:999px;
  color:#e3e8e3; font-size:.84rem; font-weight:500;
  box-shadow:inset 0 1px 0 var(--glass-hi), 0 6px 20px rgba(0,0,0,.28);
  transition:all .18s ease;
}
.stButton > button:hover{
  background:rgba(184,255,46,.12); border-color:var(--glow); color:#fff;
  box-shadow:inset 0 1px 0 var(--glass-hi), 0 0 22px var(--glow-soft);
  transform:translateY(-1px);
}

/* ---------- Input de chat (glass líquido con glow) ---------- */
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"]{ background:transparent; }
[data-testid="stChatInput"]{ background:transparent; }
[data-testid="stChatInput"] > div{
  background:var(--glass-bg); backdrop-filter:var(--glass-blur);
  -webkit-backdrop-filter:var(--glass-blur);
  border:1px solid var(--glass-brd); border-radius:30px;
  box-shadow:inset 0 1px 0 var(--glass-hi), 0 12px 40px rgba(0,0,0,.42);
}
[data-testid="stChatInput"] > div:focus-within{
  border-color:rgba(184,255,46,.55);
  box-shadow:inset 0 1px 0 var(--glass-hi), 0 0 0 1px var(--glow-soft), 0 0 36px var(--glow-soft);
}
[data-testid="stChatInput"] textarea{ color:#fff !important; }
[data-testid="stChatInput"] textarea::placeholder{ color:var(--text-dim) !important; }
[data-testid="stChatInput"] button{ color:var(--neon) !important; }

/* ---------- Mensajes (tarjetas glass, sin acento lateral) ---------- */
[data-testid="stChatMessage"]{ background:transparent; padding:.2rem 0; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stChatMessageContent"]{
  background:var(--glass-bg); backdrop-filter:var(--glass-blur);
  -webkit-backdrop-filter:var(--glass-blur);
  border:1px solid var(--glass-brd); border-radius:18px; padding:.9rem 1.15rem;
  box-shadow:inset 0 1px 0 var(--glass-hi);
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"]{
  background:rgba(184,255,46,.09); backdrop-filter:var(--glass-blur);
  -webkit-backdrop-filter:var(--glass-blur);
  border:1px solid rgba(184,255,46,.22); border-radius:18px; padding:.9rem 1.15rem;
  box-shadow:inset 0 1px 0 var(--glass-hi);
}

/* ---------- Expander de fuentes (glass) ---------- */
[data-testid="stExpander"]{
  border:1px solid var(--glass-brd); border-radius:14px;
  background:var(--glass-bg); backdrop-filter:var(--glass-blur);
  -webkit-backdrop-filter:var(--glass-blur);
}

/* ---------- Indicador "escribiendo…" + cursor de streaming ---------- */
.rumbo-typing{ display:inline-flex; gap:5px; align-items:center; padding:.25rem 0; }
.rumbo-typing span{
  width:8px; height:8px; border-radius:50%; background:var(--neon);
  box-shadow:0 0 8px var(--glow); animation:rumboBlink 1.2s infinite ease-in-out;
}
.rumbo-typing span:nth-child(2){ animation-delay:.2s; }
.rumbo-typing span:nth-child(3){ animation-delay:.4s; }
@keyframes rumboBlink{ 0%,80%,100%{ opacity:.3; transform:translateY(0) } 40%{ opacity:1; transform:translateY(-3px) } }
.rumbo-cursor{
  display:inline-block; width:7px; height:1.05em; background:var(--neon);
  margin-left:3px; border-radius:2px; vertical-align:-2px;
  box-shadow:0 0 8px var(--glow); animation:rumboCursor 1s steps(2) infinite;
}
@keyframes rumboCursor{ 0%,100%{ opacity:1 } 50%{ opacity:0 } }

#MainMenu, footer{ visibility:hidden; }
</style>
"""

# Indicador de "escribiendo…" (mientras carga) y cursor de streaming (mientras responde).
TYPING_HTML = '<div class="rumbo-typing"><span></span><span></span><span></span></div>'
CURSOR_HTML = '<span class="rumbo-cursor"></span>'


def inject_theme() -> None:
    """Inyecta la hoja de estilos. Llamar una vez, justo tras set_page_config."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)


def render_hero() -> None:
    """Estado inicial: orbe verde + saludo grande."""
    st.markdown(
        f"""
<div class="rumbo-hero">
  <div class="rumbo-orb"></div>
  <div class="rumbo-greet">Hola 👋</div>
  <h1 class="rumbo-title">¿En qué te puedo<br>ayudar hoy?</h1>
  <div class="rumbo-sub">Soy <b>{config.ASSISTANT_NAME}</b>, tu guía de onboarding de 30X · respondo solo con los documentos internos.</div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_topbar() -> None:
    """Barra compacta para cuando ya hay conversación."""
    st.markdown(
        f"""
<div class="rumbo-topbar">
  <div class="rumbo-orb-mini"></div>
  <b>{config.ASSISTANT_NAME}</b><span>· onboarding 30X</span>
</div>
""",
        unsafe_allow_html=True,
    )


def suggestion_chips(items: list[tuple[str, str]]) -> str | None:
    """Chips de sugerencias en una fila, justo arriba del input.

    `items` = lista de (etiqueta_corta, pregunta_completa). Devuelve la pregunta
    completa si se hizo clic en un chip, o None.
    """
    st.markdown('<p class="rumbo-chips-hint">Prueba preguntando…</p>', unsafe_allow_html=True)
    cols = st.columns(len(items))
    clicked: str | None = None
    for col, (label, question) in zip(cols, items):
        if col.button(label, key=f"chip::{label}", use_container_width=True):
            clicked = question
    return clicked
