# Gaps detectados en los documentos de onboarding

> El brief pide explícitamente: *"Si durante la construcción encuentras información que
> debería estar en los documentos pero no está, no la inventes ni la ignores: propón el gap,
> explica por qué debería existir."* Esto es lo que encontré construyendo y probando el agente.

| # | Gap | Por qué debería existir | Impacto en el agente |
|---|-----|--------------------------|----------------------|
| 1 | **No hay canales de contacto concretos** (email/WhatsApp/Slack) para el Chief of Staff ni los líderes de área. El Chief of Staff —que es EL punto de escalado principal— ni siquiera aparece con nombre. | RF-03 pide que el agente derive "a quién preguntar". Puede decir *"escríbele al Chief of Staff"*, pero la persona nueva no sabe **cómo** contactarlo. El escalado queda a medias. | Alto. El agente escala correctamente, pero no puede dar el "cómo". |
| 2 | **Expectativas de los roles voluntarios** sin definir: horas/semana, duración del voluntariado, si hay estipendio. | Doc1 dice que la compensación es "aprendizaje, red y experiencia", pero un voluntario nuevo preguntará "¿cuántas horas se esperan de mí?". | Medio. Pregunta frecuente sin respuesta posible. |
| 3 | **Horario / zona horaria de trabajo.** El equipo está en 5 países (CO, MX, PE, AR, CL) con husos distintos; no hay horario core, días laborales ni expectativa de disponibilidad. | Equipo distribuido y asíncrono necesita reglas mínimas de sincronía. | Medio. |
| 4 | **Runbook técnico del Tech Volunteer** ausente: repos, accesos a GitHub, entornos, estándares de código, CI/CD, manejo de credenciales. | El propio rol de esta prueba es "Tech Volunteer". Doc3 solo dice "pide acceso a tu líder de área". | Alto para el rol técnico. |
| 5 | **Glosario.** Se usan términos sin definir: *cohorte, closer, BDR, NPS, GTM, offer acceptance rate, time to fill*. | Una persona no técnica (RF-04) puede no entenderlos. | Medio. |
| 6 | **Políticas de datos y seguridad.** Se manejan pagos (Stripe) y datos personales de participantes, pero no hay política de manejo de información, NDA ni código de conducta. | Cumplimiento y confianza; relevante para cualquier rol con acceso a datos. | Medio. |
| 7 | **Vacaciones / ausencias / días libres.** No se mencionan. | Pregunta básica de onboarding. | Bajo. |

## Recomendación

Agregar al `30X_Doc3` una sección **"Contactos y escalado"** con nombre + canal de cada
líder de área y del Chief of Staff. Es el gap de mayor impacto porque desbloquea por completo
el requisito de escalado (RF-03). Los demás pueden vivir en una FAQ ampliada o en Notion.

> Nota de diseño: el agente está construido para que, en cuanto estos datos existan, baste con
> **agregar/editar el PDF y correr `python ingest.py`** — sin tocar código. Ver README §"Actualizar la base de conocimiento".
