# Investigación: qué se puede reutilizar (2026-12-29)

Base del borrador 2 del [DDD](../ddd.md). Se buscaron skills publicadas, herramientas abiertas y piezas de los repos
Galivelop. No se instaló ni se ejecutó nada de fuera. La búsqueda no fue exhaustiva.

**Conclusión:** no se encontró un sistema completo que haga lo de este repo, ni un árbitro que repita cada fallo en una
sala limpia. Sí hay conductores que evitan escribir los nuestros, y reglas de otros probadores que faltaban en el DDD.

## Prueba propia: un probador sin herramientas de más

Claude Code 2.1.358, con la suscripción, desde una carpeta vacía. El probador recibe un servidor MCP nuestro con una
sola acción, `look`, que devuelve una imagen:

| Ajustes | Herramientas que tuvo | Imagen | Lo que sabía de más |
|---|---|---|---|
| `--tools ""`, `--strict-mcp-config`, `--mcp-config`, `--setting-sources=`, `--disable-slash-commands`, `--permission-mode dontAsk`, Sonnet | Solo `look` | La vio bien | Carpeta, fecha, modelo y correo de la cuenta; se cargó un mod de la sesión que lo lanzó |
| Lo mismo con `--restricted` y Sonnet | Solo `look` | La vio bien | Lo mismo |
| Lo anterior con las variables de entorno limpias, Haiku | Solo `look` | La vio bien | El mod ya no se carga; el correo sigue |
| Lo anterior con `--safe-mode`, Haiku | Ninguna | No la vio | El correo sigue. No sirve: quita también nuestro servidor |
| `CLAUDE_CONFIG_DIR` a una carpeta vacía, Sonnet | — | — | No arranca: pierde el inicio de sesión |

Una ejecución por caso. La lista de herramientas sale del mensaje de inicio de la sesión; lo que sabía, de lo que el
agente declara. **El correo de la cuenta llega siempre:** el diseño tiene que contar con ello.

## Se usa como dependencia

Licencias comprobadas en GitHub el 2026-12-29.

| Pieza | Licencia | Para qué | Cuidado |
|---|---|---|---|
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) | Apache-2.0 | Conductor web | Dice que no es una barrera de seguridad y que su lista de orígenes no cubre redirecciones: el límite lo pone la red del contenedor. Se niegan `browser_evaluate` y `browser_run_code_unsafe` |
| `podman` sin root | Apache-2.0 | La sala | Ya está en SteamOS |
| [axe-core](https://github.com/dequelabs/axe-core) | MPL-2.0 | Chequeo previo de accesibilidad | Se usa sin modificar |
| [lychee](https://github.com/lycheeverse/lychee) | Apache-2.0 | Chequeo previo de enlaces | Sale a la red: corre fuera de la sala |

**Alternativas:** [agent-browser](https://github.com/vercel-labs/agent-browser) (Apache-2.0), si Playwright MCP gasta
demasiado; [agent-tty](https://github.com/coder/agent-tty) (Apache-2.0), para el conductor de terminal. Ninguna se ha
medido todavía.

## Se adapta, citando el origen

Lo que se copie o traduzca se apunta en [`THIRD-PARTY.md`](../../THIRD-PARTY.md) en el mismo commit.

| Origen | Licencia | Qué se toma |
|---|---|---|
| [process-inspector](https://github.com/x3kcl/process-inspector), `docs/usability/GOAL-CATALOG.md` | Apache-2.0 | Decir antes de cada acción qué se espera; rendirse con números; canarios; comprobar el estado real; resultado en cuatro valores |
| [fresh-eyes](https://github.com/Theycallmeholla/skills) | MIT | Apuntar la confusión en el momento, antes de resolverla; contar también lo que funcionó |
| [agent-browser](https://github.com/vercel-labs/agent-browser), `skill-data/dogfood` | Apache-2.0 | Lista de tipos de problema para el Inspector |
| [dogfood-simulator](https://github.com/lirrensi/skills-hoard) | MIT | Patrones de confusión: lo que se crea y no se puede borrar, tropiezos pequeños que se acumulan |

## Solo la idea

- [mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) (MIT): clasificar las pruebas sin modelo.
- [GUITAR-Bench](https://arxiv.org/html/2611.35635): 95 defectos puestos en 20 webs. El mejor agente encuentra el 72,6 % (Claude Code con Opus 5.5 y una
  instrucción genérica; el mismo modelo con un manejador simple, el 42,1 %);
  con las primeras 100 acciones, el 37,9 %.
- [GUITestScape](https://arxiv.org/html/2605.29532): separa llegar al defecto, provocarlo y darse cuenta. Lo que más falla
  es darse cuenta: el mejor modelo se queda en el 57,02 %.

## Se descarta

- [GUITestBench](https://github.com/ADaM-BJTU/GUITestBench) y [UXAgent](https://github.com/neuhai/UXAgent): el repo no
  declara licencia, así que no se copia nada.
- Las skills que conducen el navegador real de la persona, con sus sesiones abiertas.
- El planificador de pruebas de Playwright: escribe tests, no usa el producto.
- StrykerJS y mutmut para poner defectos: están hechos para medir tests, y muchos de sus cambios no se ven en pantalla.
- gremlins.js: sin versiones desde 2020.

## Piezas de los repos Galivelop

| Repo | Qué se aprovecha | Versión |
|---|---|---|
| `galivelop-system-health` | Esqueleto mínimo de una orden en Python | `0.1` |
| `galivelop-shared-dealer` | Empaquetar e instalar las skills propias; skills de envío y bandeja | `0.1`, `0.2` |
| `galivelop-artifacts` | Formatos JSON con versión. El espacio `gvbt` hay que pedirlo por `gvsd` | `0.1` |
| `galivelop-runtime` | Turnos para lo pesado, textos en varios idiomas | `0.1` |
| `Galivelop-workflow` | Plantilla de pruebas web con la red limitada y el reloj fijo | `0.1` |
| `galivelop-ade` | Grabar sesiones de `claude` quitando rutas, usuario y máquina | `0.1` |
| `World-Maker-Fantasy` | Números de hallazgo únicos y matriz de cobertura. Su conductor web se queda como referencia: ejecuta código libre | `0.2` |
| `galivelop-terminal` | Trampas de las pruebas de terminal con `tmux` | `0.3` |
| `Instalador-WMF-Tarkor` | Escritorio con `xvfb` y carpeta personal temporal | `0.6` |

**Lecciones de sus rondas que pasan al DDD:** los topes de llamadas se superaban, porque eran una instrucción; las
capturas ocupaban casi todo el contexto; los fallos de la herramienta se confundían con defectos; antes de verificar un
arreglo hay que reiniciar el producto.

## Sin comprobar

- El gasto en tokens de cada conductor web.
- Si `agent-tty` y el escritorio virtual funcionan dentro de un contenedor en SteamOS.
