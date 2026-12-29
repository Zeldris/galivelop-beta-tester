# Roadmap

Un id `BT-<n>` nunca se reutiliza. Estados: `pendiente`, `en curso` y `hecho (fecha)`; una tarea se cierra con
`python3 .claude/gw/scripts/roadmap.py done <id>`. Cada versión se trabaja en su rama `version/x.y.z` y entra en `main`
por PR. Las tareas van en el orden de su tabla, no en el del id: cada una se apoya en las anteriores. Al abrir una versión se repasan las suyas; las de
versiones lejanas son una previsión.

## `0.0` «Diseño»

Sin código y sin publicar.

| Id | Tarea | Estado |
|---|---|---|
| BT-1 | Workflow y DDD: investigación de métodos, borradores, respuestas de la persona y versión final | hecho (2026-12-29) |
| BT-2 | Reparto del DDD en versiones y tareas | hecho (2026-12-29) |
| BT-3 | Alta del repo en `gvsd` (`gvbt`) y aviso a los dos primeros productos; a los demás, antes de su primera ronda | hecho (2026-12-29) |

## `0.1` «Primera ronda»

Una web probada de principio a fin, en `Portal-Galivelop` (D-7). **Se cierra cuando** hay una ronda completa sin fugas y se sabe
cuántos de cinco defectos puestos a propósito aparecen y cuántas falsas alarmas da una copia sin ellos.

| Id | Tarea | Estado |
|---|---|---|
| BT-4 | Experimento: Playwright MCP en un contenedor sin red en SteamOS, manejado desde fuera por `claude -p`, y su gasto en tokens. Si no sirve, se prueba agent-browser y se cambia D-14 antes de seguir | hecho (2026-12-29) |
| BT-5 | Esqueleto: paquete y orden `gvbt`, configuración, textos en español e inglés, tests, y el check y el CI que los corren | hecho (2026-12-29) |
| BT-6 | Formatos JSON con versión: producto, perfil, escenario, método, misión, sesión, rastro, observación, hallazgo y lección | hecho (2026-12-29) |
| BT-7 | Sala: imagen fija, copia del producto, datos ficticios, sin salida a la red, restaurar y borrar | pendiente |
| BT-8 | Puerta: solo las acciones permitidas y con argumentos permitidos, recorte a lo que se ve (D-24), topes, rastro sin datos privados y rechazo del correo de la cuenta | pendiente |
| BT-9 | Lanzador: `claude -p` limpio, corte si aparece una herramienta de más, tope de gasto y un agente falso para los tests | pendiente |
| BT-10 | Ficha de `Portal-Galivelop` y chequeo previo: arranque, enlaces, accesibilidad y errores de consola y de red | pendiente |
| BT-11 | Perfiles «Recién llegado» y «Conocedor», los rasgos de experiencia, paciencia y tamaño de pantalla (D-25), sus misiones, el canario y el control que busca pistas y fugas | pendiente |
| BT-12 | Árbitro: repetir lo grabado, comprobar el estado real, clasificar y separar los fallos de la herramienta | pendiente |
| BT-13 | Informe de la ronda y skill `gvbt-` que la dirige | pendiente |
| BT-14 | Medir: cinco defectos distintos en una copia y otra copia limpia | pendiente |
| BT-15 | Primera ronda real, y ajuste de los topes de D-9 y D-17 con lo medido | pendiente |
| BT-48 | Primera vuelta de mejora: explicar cada defecto que se escapó, cambiar una sola cosa y comparar con el método anterior (D-21) | pendiente |

## `0.2` «Entregar»

Los hallazgos llegan a su repo y vuelven. **Se cierra cuando** un hallazgo real se envía, se arregla y se verifica.

| Id | Tarea | Estado |
|---|---|---|
| BT-16 | Registro de hallazgos: número único, estados y repetidos, también entre rondas | pendiente |
| BT-17 | Aprobar en lista, por número, lo que se envía (D-8) | pendiente |
| BT-18 | Enviar por `gvsd` con un texto que baste por sí solo, y seguir su estado | pendiente |
| BT-19 | Volver a probar lo arreglado en su versión nueva, con el producto recién arrancado | pendiente |
| BT-20 | Productos privados: ficha, rastros e informes fuera de git, y comprobación de que nada suyo entra aquí (D-6) | pendiente |
| BT-21 | Borrado de rastros a su plazo (D-19) | pendiente |
| BT-22 | Segundo producto: la web local de `galivelop-image-generator` con su motor falso (D-7) | pendiente |
| BT-49 | Lecciones: lo de cualquier producto al método, lo de uno a su ficha, y un test de que no llega a quien no debe conocerlo (D-22) | pendiente |

## `0.3` «Terminal»

**Se cierra cuando** hay dos productos de terminal probados.

| Id | Tarea | Estado |
|---|---|---|
| BT-23 | Conductor de terminal dentro de la sala: comparar `agent-tty` con uno propio sobre `tmux` | pendiente |
| BT-24 | Perfil «Lector» y superficie de documentación: instalar y usar siguiendo solo lo escrito | pendiente |
| BT-25 | Chequeo previo de terminal: ayuda, códigos de salida y datos raros | pendiente |
| BT-26 | Fichas y rondas de `galivelop-system-health` y `galivelop-image-generator` por terminal | pendiente |
| BT-50 | Escenarios «Herramientas», «Velocidad» y «Computación», con scripts que miden y turno en `gvrun` (D-23) | pendiente |

## `0.4` «Más perfiles»

**Se cierra cuando** cada perfil encuentra algo que los otros no; el que no, sale.

| Id | Tarea | Estado |
|---|---|---|
| BT-27 | Los rasgos que faltan: idioma y accesibilidad | pendiente |
| BT-28 | Perfil «Explorador», con cartas a partir de lo que ha cambiado entre versiones | pendiente |
| BT-29 | Perfil «Travieso» | pendiente |
| BT-30 | Perfil «Inspector», con la lista de tipos de problema adaptada | pendiente |
| BT-31 | Perfil «Veterano»: de la versión anterior a la nueva, con sus datos | pendiente |
| BT-51 | Escenarios «Transparencia» y «Anonimización», con datos personales ficticios que se buscan después | pendiente |
| BT-32 | Comparar qué encuentra cada perfil y decidir cuáles se quedan | pendiente |

## `0.5` «Calibrar»

**Se cierra cuando** se sabe qué parte se escapa, por perfil y modelo, y por qué.

| Id | Tarea | Estado |
|---|---|---|
| BT-33 | Batería de defectos a propósito con su síntoma, y una parte reservada que no se usa para ajustar | pendiente |
| BT-34 | Medir si no se llegó al defecto, no se provocó o no se vio | pendiente |
| BT-35 | Hallazgos aceptados frente a rechazados, gravedad propuesta frente a la del repo, y coste por hallazgo | pendiente |
| BT-36 | Comparar modelos para probar y arbitrar, también un árbitro de otro modelo | pendiente |
| BT-52 | Orden que compara dos versiones del método con los mismos defectos, y dice si la diferencia puede ser suerte | pendiente |
| BT-37 | Decidir con la persona si los hallazgos confirmados salen solos (D-8) | pendiente |

## `0.6` «Escritorio»

**Se cierra cuando** un instalador está probado de principio a fin.

| Id | Tarea | Estado |
|---|---|---|
| BT-38 | Conductor de escritorio: pantalla virtual, ratón y teclado dentro de la sala | pendiente |
| BT-39 | Instaladores y AppImage en una sala con una carpeta personal nueva | pendiente |
| BT-40 | Ficha y ronda de `Instalador-WMF-Tarkor` | pendiente |

## `0.7` «Todos»

**Se cierra cuando** cada producto del catálogo tiene su primera ronda.

| Id | Tarea | Estado |
|---|---|---|
| BT-41 | Catálogo completo, con las prohibiciones y sustitutos de cada producto (D-5) | pendiente |
| BT-53 | Escenarios «Servicios» y «Juegos», y los que hayan pedido los productos | pendiente |
| BT-42 | Ronda a petición de un repo, por `gvsd`, antes de publicar una versión (D-10) | pendiente |
| BT-43 | Comparar la ronda de una versión con la anterior: misiones que ahora salen peor | pendiente |
| BT-44 | Primera ronda de cada producto que falte, por lotes | pendiente |

## `1.0` «Estable»

**Se cierra cuando** van varias rondas seguidas sin cambiar el método.

| Id | Tarea | Estado |
|---|---|---|
| BT-45 | Formatos y órdenes fijos, con migración de lo guardado | pendiente |
| BT-46 | README y documentación de uso, en español e inglés | pendiente |
| BT-47 | Ronda de `gvbt` sobre sí mismo, con «Recién llegado» y «Lector» | pendiente |
