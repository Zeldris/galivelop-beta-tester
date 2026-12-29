# Retro del cierre de la `0.0` «Diseño»

**Estado:** aprobada y aplicada por decisión de la persona (2026-12-29): P1, P2, P3, P5 y P6 (Petición `P-v7chng`)

P4 queda en manos de la persona: se hace en su cliente, no en el repo.

Cubre la sesión del 2026-12-29 (montaje del workflow, DDD, roadmap y alta en `gvsd`), con sus siete subagentes.

## Revisión del código

La `0.0` no trae código propio. Comparado con la v0.11.0 del workflow, `check.yml` y `settings.json` son sus plantillas
rellenas, sin cambios de fondo, y los scripts son copias exactas. Lo único decidido aquí son unas veinte claves de
`.claude/gw.json`, revisadas en la sesión: un hallazgo, P1. `private-check.py` no encuentra nada privado en los commits.

## Gasto

Medido el 2026-12-29 con `measure.py --since 94b0b85` y `metrics.py report --period month`.

| Quién | Llamadas | Contexto medio | Entrada | Salida |
|---|---:|---:|---:|---:|
| Sesión principal (Opus) | 60 | 107.341 | 6.440.477 | 84.162 |
| Sus 7 subagentes | 46 | 57.000 a 104.000 | 3.769.532 | 78.707 |

- En dinero, unos 12,50 $ de referencia: 10,79 $ de Opus, 1,69 $ de Sonnet y 0,04 $ de Haiku. BT-1 se llevó 10,07 $.
- El contexto medio queda por debajo de los 150.000 tokens en los que conviene repartir más. Hubo dos compactaciones.
- El 25 % de la entrada de la sesión principal es arranque fijo (unos 26.000 tokens por llamada entre sistema,
  herramientas y conectores).

## Propuestas para este repo

### P1. Las decisiones, en un solo sitio

- **Qué pasa:** `decisionsFile` apunta a `docs/records/decisions.md`, que no existe; las decisiones D-1 a D-23 están en el
  DDD. La primera vez que un agente use `handoff.py add-decision`, creará una segunda lista.
- **Cambio:** en `.claude/gw.json`, `decisionsFile: "docs/ddd.md"`.
- **Probado** en un clon desechable: ahora crea el archivo nuevo; con el cambio, añade la decisión al final de la lista del DDD.
- **Riesgo:** ninguno. La orden pone la fecha delante, así que el número `D-<n>` se escribe en el texto.

### P2. Reglas de revisión propias, antes de que haya código

- **Qué pasa:** «Reglas del proyecto» de `REVIEW.md` está vacía. En la `0.1` se programan la sala, la puerta y el lanzador, y
  el revisor no sabría qué es grave aquí.
- **Cambio:** añadir estas cuatro reglas:
  1. Un cambio en la sala, la puerta, el lanzador o el árbitro se compara con las invariantes del DDD (§8), y el hallazgo cita
     su número. Romper una es grave.
  2. Todo lo que llega a un probador `none` o `public` (instrucciones, carpeta, variables, mensajes de error de la puerta) se
     lee buscando pistas: nombre del repo, palabras de la interfaz, rutas.
  3. Una garantía de aislamiento o un tope lo cumple el programa y tiene un test que intenta saltárselo; una instrucción al
     agente no basta.
  4. Ejemplos, tests y datos de prueba usan un producto inventado o uno público; nunca uno privado.
- **Riesgo:** ninguno; `REVIEW.md` solo lo lee el revisor.

### P3. Exploraciones con un modelo barato

- **Qué pasó:** dos de los tres `Explore` corrieron con Opus para hacer un inventario de repos: 1.580.754 tokens de entrada.
  El otro hizo un trabajo parecido con Sonnet y 504.279. Sin modelo explícito, `Explore` hereda el de la sesión.
- **Cambio:** apuntarlo en «Costes conocidos» de `.claude/gw/gw-opt-tokens.md`: a un `Explore` se le pone siempre `model`,
  Sonnet para inventarios y lecturas. Ahí van también las medidas de arriba como referencia, y que el DDD se lee por su sección:
  esta vez se tocó 21 veces y arrastró 95.886 tokens.
- **Riesgo:** bajo; un inventario peor se nota porque faltan repos. Se compensa pidiendo la lista completa con rutas.

### P4. Desconectar lo que no se usa (lo hace la persona)

- **Qué pasa:** en cada llamada van las herramientas de conectores que este repo no ha usado: Claude Docs, artefactos,
  gráficos y documentación de la API. Son parte de los 26.000 tokens fijos; `/context` dice cuánto pesa cada uno.
- **Cambio:** desactivar en `/mcp` los que no hagan falta aquí.
- **Riesgo:** no estarán hasta que se vuelvan a activar.

## Barrido

Ningún script tiene dos o más leves abiertos: no se propone tarea de barrido.

## For Galivelop-workflow

### P5. La primera instalación parece código sin revisar

- **Qué pasa:** en un proyecto recién montado, `review-scope.py` cuenta 2.045 líneas por revisar y el aviso de inicio 26.755,
  casi todas plantillas rellenas y copias. Lo decidido en el proyecto son unas veinte claves.
- **Cambio que se pide:** descontar los archivos que coinciden con su plantilla rellena y las claves de `gw.json` con su valor
  por defecto, también en el aviso.

### P6. El gasto se apunta a la tarea anterior

- **Qué pasa:** el registro saca la tarea del último commit, así que lo gastado al empezar una rama va a la tarea
  anterior: en `claude/bt-3-alta-gvsd` hay una fila con `BT-2`.
- **Cambio que se pide:** usar el id del nombre de la rama cuando lo lleve, y el último commit si no.

Las dos van en la Petición `P-v7chng`, enviada por `gvsd`. Lo que toca al aviso de inicio ya estaba pedido en `P-fgef5a`.

## Mirado y sin propuesta

- **`agent-signatures.py` rechazó dos órdenes correctas** por no expandir `$S` ni esperar al archivo que escribe la propia
  orden: ya lo pidió otro repo (`P-e2yk10`). Mientras tanto, el mensaje se escribe en una llamada anterior y con su ruta literal.
- **`AGENTS.md` con 152 líneas** (avisa a partir de 150): casi todo es del workflow.
- **Los commits de fusión hechos en GitHub llevan el nombre del perfil de GitHub**, no «Zeldris». Es el que ya enseña el
  perfil; cambiarlo se hace en la cuenta, no en el repo.
