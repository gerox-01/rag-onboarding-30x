"""Smoke test rápido del agente: valida grounding (RF-01), memoria (RF-02) y escalado (RF-03).

Uso:  python scripts/smoke_test.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.messages import AIMessage, HumanMessage  # noqa: E402

from src.rag import build_chain  # noqa: E402


def ask(chain, question, history=None):
    history = history or []
    result = chain.invoke({"input": question, "chat_history": history})
    answer = result["answer"]
    sources = sorted({d.metadata.get("source", "?") for d in result.get("context", [])})
    print(f"\n🟢 P: {question}")
    print(f"   R: {answer}")
    print(f"   📚 fuentes: {sources}")
    return answer


def main():
    chain = build_chain()

    print("=" * 70)
    print("RF-01 · Grounding (responde desde los docs)")
    print("=" * 70)
    ask(chain, "¿Qué es 30X, quiénes lo fundaron y en qué países tiene presencia?")
    ask(chain, "¿Cuáles son las herramientas que usa el equipo? Lístalas.")

    print("\n" + "=" * 70)
    print("RF-02 · Memoria de conversación (pregunta de seguimiento)")
    print("=" * 70)
    history = [
        HumanMessage(content="Acabo de entrar al equipo y soy del área comercial."),
        AIMessage(content="¡Bienvenido! Genial, el área comercial en 30X se encarga del pipeline B2B."),
    ]
    ask(chain, "¿Y quién la lidera?", history=history)

    print("\n" + "=" * 70)
    print("RF-03 · Escalado (no inventa, deriva a la persona correcta)")
    print("=" * 70)
    ask(chain, "¿Cuál es la contraseña del correo corporativo y el wifi de la oficina?")

    print("\n✅ Smoke test terminado.")


if __name__ == "__main__":
    main()
