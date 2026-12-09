# Ficha del sistema

- **Nombre:** job-helper
- **Propósito:** lista diaria de hasta cinco ofertas de LinkedIn que encajan con un perfil local, con un CV y una cover letter adaptados a cada una.
- **Quién lo usa:** una persona, en su ordenador.
- **Entradas:** `profile.md`, `criteria.yaml`, `cv.md`, `cover-letter.md`, páginas públicas de LinkedIn vistas en el Chrome de la persona.
- **Salidas:** shortlist en el notebook (ID, título, empresa, URL, subpuntuaciones, frase de por qué, señales visibles), listado por estado (nuevas, vistas, rechazadas), y `data/applications/<id>/cv.md` o `cover-letter.md` solo para las ofertas elegidas en cada celda, con la lista de términos a revisar.
- **Puntuación:** reglas de dominio (seis subnotas y un total ponderado). Mem0 con embeddings y chat de OpenCode; vectores en Qdrant `127.0.0.1:6334`.
- **Documentos:** el chat de OpenCode (`OPENCODE_CHAT_MODEL`) reordena y reformula el CV y la carta modelo, con una sesión `x-opencode-session` por ejecución y user agent `job-helper/0.1`. El prompt le prohíbe añadir hechos; el código señala los nombres de la oferta que el resultado añade.
- **Reglas en código:** exclusiones duras, presupuesto de volumen, freno de riesgo, pesos 34/16/18/10/14/8, umbral 63, salario ausente = 100.
- **Lo que no hace:** postular, enviar candidaturas o documentos, enviar mensajes, conectar, inventar salario, visitar más de dos páginas de empresa al día, consultar recuerdos de Mem0 en este incremento.
- **Datos de terceros:** nombres del equipo de contratación, solo en RAM durante la ejecución.
- **Coste:** la puntuación es local. OpenCode es de pago y se usa para la memoria semántica y para una petición de chat por cada documento y oferta que la persona elija adaptar.
