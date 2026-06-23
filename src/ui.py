"""Tema visual de Norte 30X (estilo dark + verde neón "Ferxxo").

Toda la apariencia vive aquí: una sola hoja de estilos inyectada con CSS + dos helpers
de render (el orbe/saludo grande y la barra superior compacta). Para cambiar el verde
exacto, edita las variables `--neon*` en `:root` (abajo). Negro, blanco y verde neón.
"""

from __future__ import annotations

import streamlit as st

# Paleta — cambia aquí el verde si lo quieres más lima o más esmeralda.
THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

:root{
  --bg:#000000;
  --panel:#080a08;
  --neon:#b8ff2e;          /* verde neón principal (Ferxxo) */
  --neon-soft:#d6ff7a;
  --neon-deep:#3fae2a;
  --glow:rgba(184,255,46,.42);
  --glow-soft:rgba(184,255,46,.12);
  --text:#e8ece8;
  --text-dim:#8a948a;
}

/* Fondo negro con un halo verde suave arriba */
[data-testid="stAppViewContainer"]{
  background:radial-gradient(900px 520px at 50% -12%, var(--glow-soft), transparent 60%), var(--bg);
}
[data-testid="stHeader"]{ background:transparent; }
[data-testid="stMainBlockContainer"], .block-container{ padding-top:2.2rem; max-width:840px; }

/* Tipografía */
html, body, [class*="css"]{ font-family:'Inter',sans-serif; }
h1,h2,h3{ font-family:'Space Grotesk',sans-serif; color:var(--text); letter-spacing:-.01em; }
p, li, span, label{ color:var(--text); }
a{ color:var(--neon) !important; }

/* ---------- Hero (estado inicial) ---------- */
.norte-hero{ text-align:center; padding:2.4rem 0 1.4rem; }
.norte-orb{
  width:128px; height:128px; border-radius:50%; margin:0 auto 1.7rem; position:relative;
  background:radial-gradient(circle at 33% 28%, #f1ffd0 0%, var(--neon) 24%,
            var(--neon-deep) 56%, #073d12 80%, #021a0a 100%);
  box-shadow:0 0 72px 14px var(--glow),
             inset -8px -10px 30px rgba(0,0,0,.55),
             inset 8px 8px 26px rgba(255,255,255,.18);
  animation:norteFloat 5s ease-in-out infinite;
}
.norte-orb::after{
  content:""; position:absolute; inset:0; border-radius:50%;
  background:radial-gradient(circle at 70% 78%, var(--glow), transparent 46%);
  mix-blend-mode:screen;
}
@keyframes norteFloat{ 0%,100%{ transform:translateY(0) } 50%{ transform:translateY(-12px) } }
.norte-greet{ color:var(--text-dim); font-size:1rem; margin-bottom:.35rem; }
.norte-title{
  font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:2.7rem;
  line-height:1.05; color:#fff; margin:0;
}
.norte-sub{ color:var(--text-dim); margin-top:.9rem; font-size:.95rem; }
.norte-sub b{ color:var(--neon-soft); }

/* ---------- Barra superior (cuando ya hay conversación) ---------- */
.norte-topbar{ display:flex; align-items:center; gap:.55rem; justify-content:center; padding:.2rem 0 1.1rem; }
.norte-orb-mini{
  width:28px; height:28px; border-radius:50%;
  background:radial-gradient(circle at 33% 28%, #f1ffd0, var(--neon) 30%, var(--neon-deep) 66%, #052b0e 100%);
  box-shadow:0 0 16px 3px var(--glow);
}
.norte-topbar b{ font-family:'Space Grotesk',sans-serif; color:#fff; letter-spacing:.02em; }
.norte-topbar span{ color:var(--text-dim); font-size:.85rem; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"]{ background:#060806; border-right:1px solid var(--glow-soft); }
[data-testid="stSidebar"] h2{ color:#fff; font-family:'Space Grotesk',sans-serif; }

/* ---------- Botones (ejemplos / limpiar) ---------- */
.stButton > button{
  background:rgba(255,255,255,.03); border:1px solid rgba(255,255,255,.09);
  color:#cdd4cd; border-radius:12px; text-align:left; font-size:.86rem;
  transition:all .15s ease;
}
.stButton > button:hover{
  border-color:var(--glow); color:#fff; background:rgba(184,255,46,.05);
  box-shadow:0 0 0 1px var(--glow-soft), 0 0 18px var(--glow-soft);
}

/* ---------- Input de chat (píldora con glow) ---------- */
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"]{ background:transparent; }
[data-testid="stChatInput"]{ background:transparent; }
[data-testid="stChatInput"] > div{
  background:rgba(255,255,255,.045); border:1px solid rgba(184,255,46,.28);
  border-radius:28px; box-shadow:0 0 30px var(--glow-soft); backdrop-filter:blur(8px);
}
[data-testid="stChatInput"] textarea{ color:#fff !important; }
[data-testid="stChatInput"] textarea::placeholder{ color:var(--text-dim) !important; }
[data-testid="stChatInput"] button{ color:var(--neon) !important; }

/* ---------- Mensajes ---------- */
[data-testid="stChatMessage"]{ background:transparent; padding:.2rem 0; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stChatMessageContent"]{
  background:rgba(255,255,255,.03); border:1px solid rgba(255,255,255,.07);
  border-left:2px solid var(--neon); border-radius:14px; padding:.85rem 1.1rem;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"]{
  background:rgba(184,255,46,.07); border:1px solid rgba(184,255,46,.18);
  border-radius:14px; padding:.85rem 1.1rem;
}

/* ---------- Expander de fuentes ---------- */
[data-testid="stExpander"]{
  border:1px solid rgba(255,255,255,.08); border-radius:12px; background:rgba(255,255,255,.02);
}

/* Oculta el menú/footer por defecto de Streamlit */
#MainMenu, footer{ visibility:hidden; }
</style>
"""

_HERO_HTML = """
<div class="norte-hero">
  <div class="norte-orb"></div>
  <div class="norte-greet">Hola 👋</div>
  <h1 class="norte-title">¿En qué te puedo<br>ayudar hoy?</h1>
  <div class="norte-sub">Soy <b>Norte</b>, tu guía de onboarding de 30X · respondo solo con los documentos internos.</div>
</div>
"""

_TOPBAR_HTML = """
<div class="norte-topbar">
  <div class="norte-orb-mini"></div>
  <b>Norte</b><span>· onboarding 30X</span>
</div>
"""


def inject_theme() -> None:
    """Inyecta la hoja de estilos. Llamar una vez, justo tras set_page_config."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)


def render_hero() -> None:
    """Estado inicial: orbe verde + saludo grande (como las apps de referencia)."""
    st.markdown(_HERO_HTML, unsafe_allow_html=True)


def render_topbar() -> None:
    """Barra compacta para cuando ya hay conversación."""
    st.markdown(_TOPBAR_HTML, unsafe_allow_html=True)
