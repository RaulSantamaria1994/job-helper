# Finalidad prevista

Este documento fija para qué sirve job-helper, quién lo usa y qué queda fuera. Es la referencia del objetivo y el alcance de la [constitución](CONSTITUTION.md) y de la clasificación orientativa de [ai-act.md](ai-act.md). No contiene análisis jurídico.

## Declaración de finalidad

job-helper ayuda a una persona en su propia búsqueda de empleo. Cada día le propone como mucho cinco ofertas de LinkedIn que encajan con su perfil y, solo para las ofertas que ella elige, adapta su CV y su cover letter modelo. La persona decide qué hace con el resultado.

## Usuario previsto

Una sola persona, que instala y ejecuta job-helper en su propio ordenador para buscar trabajo para sí misma. No hay otros usuarios, ni cuentas, ni servicio remoto.

## Uso previsto

1. **Lista corta diaria.** Busca en LinkedIn con el Chrome que la persona ya tiene abierto y con su sesión iniciada a mano. Descarta las ofertas que chocan con sus exclusiones duras y puntúa el resto con reglas en código. Muestra las ofertas que superan el umbral, cada una con sus seis subpuntuaciones y una frase que explica la nota.
2. **Seguimiento de ofertas.** Guarda en local el estado de cada oferta vista (nueva, vista o rechazada) para no repetirla.
3. **Adaptación de documentos.** Para las ofertas que la persona marca, el chat de OpenCode reordena y reformula su CV y su cover letter modelo. El código señala los nombres de la oferta que aparecen en el documento y no en el modelo, para que la persona los revise.

## Fuera de la finalidad prevista

- Enviar candidaturas, mensajes o solicitudes de conexión, o hacer cualquier otra acción de escritura en LinkedIn.
- Iniciar sesión en LinkedIn o teclear credenciales.
- Usarlo una empresa, una agencia o un equipo de RR. HH. para seleccionar, ordenar o evaluar a candidatos.
- Perfilar a las personas que aparecen en las ofertas, como los miembros del equipo de contratación.
- Puntuar ofertas con un modelo de IA.
- Enviar los documentos adaptados sin que la persona los haya leído.
- Ofrecerlo como servicio a terceros o ejecutarlo en la nube.

Si alguien lo usa fuera de esta finalidad, la clasificación de [ai-act.md](ai-act.md) y la evaluación de [dpia.md](dpia.md) dejan de valer y hay que rehacerlas.

## Límites conocidos

- La puntuación solo ve lo que la oferta publica. Si falta el salario o el tamaño de la empresa, esas subpuntuaciones son neutras y no penalizan.
- La coincidencia de stack es por términos del perfil, no por significado. Una oferta que describe la misma tecnología con otras palabras puntúa menos.
- El modelo de chat puede reformular mal o colar un dato de la oferta. El aviso de términos ayuda, pero no sustituye la lectura de la persona.
- LinkedIn cambia su página. Si cambia la estructura, la extracción puede fallar y el ritmo humano limita cuántas ofertas se ven al día.
