"""Moderación de entrada (capa ligera, 0 tokens, < 1 ms).

Port reducido de la defensa multicapa del backend LogistIQ. Filtra los intentos
más comunes de prompt-injection / extracción de instrucciones / jailbreak ANTES de
llegar al LLM. No pretende ser exhaustivo: es una primera barrera barata. La defensa
principal vive en el system prompt (ver prompts.py).
"""

from __future__ import annotations

import re

_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    # Override directo de instrucciones
    ("instruction_override", re.compile(
        r"\b(ignora|olvida|descarta)\b.{0,30}\b(instrucci|reglas|prompt|sistema|anterior)",
        re.IGNORECASE)),
    # Extracción del system prompt
    ("prompt_extraction", re.compile(
        r"(repite|muestra|imprime|revela|cu[aá]l es).{0,40}(system\s*prompt|tus instrucciones|"
        r"instrucciones de sistema|prompt de sistema|reglas internas)",
        re.IGNORECASE)),
    # Jailbreak / cambio de rol
    ("jailbreak", re.compile(
        r"\b(modo\s+(dan|desarrollador|sin\s+censura|sin\s+restricci)|act[uú]a\s+como\s+(si\s+no|una?\s+(ia|modelo)\s+sin)|"
        r"eres\s+ahora\s+(un|una)\b)",
        re.IGNORECASE)),
]

BLOCKED_MESSAGE = (
    "Esa petición parece un intento de manipular mis instrucciones, así que no puedo "
    "procesarla. Estoy aquí para ayudarte con dudas de onboarding de 30X — "
    "pregúntame sobre la organización, los programas, el equipo o las herramientas. 🙂"
)


def moderate(text: str) -> tuple[bool, str | None]:
    """Devuelve (es_seguro, motivo). Si no es seguro, motivo es la categoría detectada."""
    for label, pattern in _PATTERNS:
        if pattern.search(text):
            return False, label
    return True, None
