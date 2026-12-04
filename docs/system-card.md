# Ficha del sistema

- **Nombre:** job-helper
- **Propósito:** lista diaria de hasta cinco ofertas de LinkedIn que encajan con un perfil local.
- **Quién lo usa:** una persona, en su ordenador.
- **Entradas:** `profile.md`, `criteria.yaml`, páginas públicas de LinkedIn vistas en el Chrome de la persona.
- **Salidas:** shortlist en el notebook (título, empresa, URL, subpuntuaciones, frase de por qué, señales visibles).
- **Puntuación:** reglas de dominio (seis subnotas y un total ponderado). Mem0 con embeddings y chat de OpenCode; vectores en Qdrant `127.0.0.1:6334`.
- **Reglas en código:** exclusiones duras, presupuesto de volumen, freno de riesgo, pesos 34/16/18/10/14/8, umbral 63, salario ausente = 100.
- **Lo que no hace:** postular, enviar mensajes, conectar, inventar salario, visitar más de dos páginas de empresa al día, consultar recuerdos de Mem0 en este incremento.
- **Datos de terceros:** nombres del equipo de contratación, solo en RAM durante la ejecución.
- **Coste:** la puntuación es local. OpenCode es de pago y solo se usa para la memoria semántica.
