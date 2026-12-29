# Investigación: métodos de prueba y agentes como probadores (2026-12-29)

Base del [DDD](../ddd.md). Cada punto dice qué se toma de su fuente. Al final, lo que no se pudo comprobar.

## Métodos con personas

| Método | Qué se toma | Fuente |
|---|---|---|
| Pruebas exploratorias por sesiones | Se reparte el trabajo en sesiones de tiempo limitado con una carta («explora X con Y para descubrir Z»), una hoja de sesión y una revisión al acabar | [Session-based testing](https://en.wikipedia.org/wiki/Session-based_testing), [Satisfice](https://www.satisfice.com/download/session-based-test-management) |
| Oráculos de consistencia (FEW HICCUPPS) | Un problema se justifica diciendo con qué choca: historia, imagen, productos comparables, lo que se promete, deseos del usuario, el propio producto, su propósito, normas, problemas conocidos, si se puede explicar, el mundo real. Son guías que también pueden engañar | [Bolton, 2012](https://developsense.com/blog/2012/07/few-hiccupps) |
| Tareas de usabilidad | Una tarea es realista, pide hacer algo y no da pistas: no usa las palabras de la interfaz ni describe los pasos | [NN/g](https://www.nngroup.com/articles/task-scenarios-usability-testing/) |
| Recorrido cognitivo | En cada paso: ¿busca el resultado correcto?, ¿ve la acción?, ¿la relaciona con lo que quiere?, ¿ve que avanza? Un «no» es un paso fallido | [NN/g](https://www.nngroup.com/articles/cognitive-walkthroughs/) |
| Evaluación heurística | Diez heurísticas; de tres a cinco evaluadores que miran por separado. Encuentra problemas distintos de los que salen al observar a usuarios: hacen falta las dos cosas | [NN/g](https://www.nngroup.com/articles/ten-usability-heuristics/), [Wikipedia](https://en.wikipedia.org/wiki/Heuristic_evaluation) |
| Gravedad | Depende de frecuencia, impacto y persistencia. Un solo evaluador no es fiable: se usa la media de unos tres | [NN/g](https://www.nngroup.com/articles/how-to-rate-the-severity-of-usability-problems/) |

## Agentes como probadores

- **No sustituyen a personas.** Los usuarios sintéticos dan opiniones superficiales o demasiado favorables; sirven para
  generar hipótesis y ensayar un estudio ([NN/g, 2024](https://www.nngroup.com/articles/synthetic-users/)). Aciertan
  tendencias, pero no el tamaño del efecto ni la variedad de la gente
  ([NN/g, 2025](https://www.nngroup.com/articles/ai-simulations-studies/)). UXAgent se presenta también como ensayo
  previo, y sus evaluadores vieron un comportamiento poco humano, demasiado detallado
  ([arXiv 2504.09407](https://arxiv.org/abs/2504.09407)).
- **Fallan de dos maneras al buscar defectos:** por acabar la tarea, rodean el defecto y no lo cuentan; o creen que el
  fallo es suyo y no del producto. Separar a quien navega de quien verifica mejora el resultado: F1 de 48,90 % frente a
  33,35 % ([GUITester, arXiv 2601.04500](https://arxiv.org/abs/2601.04500)). Sigue siendo bajo: un agente que no
  encuentra nada no prueba que no haya nada.
- **Informan de defectos falsos.** De 52 en un estudio con tres aplicaciones, 20 eran sugerencias innecesarias, 14
  invenciones del modelo, 12 venían de ver la interfaz por capturas y 6 de no situar bien un elemento
  ([arXiv 2412.08581](https://arxiv.org/html/2412.08581v1), sección 4.2). Las pruebas manuales no dieron ninguno.

## Aislamiento de un agente que no debe saber nada

- Un subagente de Claude Code recibe por defecto los `CLAUDE.md` y el estado de git, y arranca en la carpeta de la
  sesión principal. `omitClaudeMd: true` quita los primeros; la documentación no dice que quite el resto
  ([subagentes](https://code.claude.com/docs/en/sub-agents)).
- **Prueba propia** (Claude Code 2.1.358, modelo Haiku, una ejecución por caso, `claude -p` desde una carpeta vacía):

  | Caso | Lo que el agente dijo ver |
  |---|---|
  | Sin ajustes | La carpeta, el correo de la cuenta, la ruta de otro repo (viene de los ajustes del usuario) y todas las herramientas |
  | `--setting-sources "" --strict-mcp-config --disable-slash-commands --tools "Read" --system-prompt …` | La carpeta y el correo de la cuenta. Una sola herramienta |

  En los dos casos leyó bien una imagen de prueba. Es lo que el agente declara, no una inspección de su contexto.
- `--bare` aísla más, pero pide clave de API y no vale con la suscripción
  ([modo sin interfaz](https://code.claude.com/docs/en/headless)).
- Con una terminal libre, un agente puede leer el disco. Negar rutas a las herramientas de archivos no basta para las
  órdenes de terminal ([permisos](https://code.claude.com/docs/en/permissions)).

## Lo que ya hay en los repos Galivelop

- **Rondas de pruebas de World-Maker-Fantasy** (`docs/runbooks/rondas-de-pruebas.md`): un subagente por lote de 3 a 5
  comprobaciones; la ronda solo prueba y apunta, no arregla; se mira primero el texto y la captura solo si hace falta.
  Sus probadores siempre están informados.
- **Conductores ya hechos:** navegador (`World-Maker-Fantasy/tools/playwright-e2e/`), terminal
  (`galivelop-terminal/docs/pruebas-manuales.md`) y escritorio (`Instalador-WMF-Tarkor/tools/qa/e2e.sh`).
- **No se ha encontrado** ningún proceso con probadores que no conozcan el producto. No fue una lectura exhaustiva.

## Sin comprobar

- El documento original de las pruebas por sesiones y el modelo de estrategia de Bach no se pudieron leer: solo sus
  páginas de presentación. La carta y la hoja de sesión vienen de fuentes secundarias.
- No se ha encontrado un estudio que mida cuánto se parecen los problemas que halla un agente «sin contexto» a los que
  halla una persona nueva con el mismo producto.
