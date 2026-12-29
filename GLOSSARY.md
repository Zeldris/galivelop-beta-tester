<!-- galivelop-workflow v0.11.0 -->
# Glosario

Vocabulario de galivelop-beta-tester. Primero van los términos del flujo; el proyecto añade debajo los de su dominio y los
mantiene al día (skill `domain-modeling`). El flujo nunca sobrescribe este archivo una vez creado.

## Términos del flujo

- **Bitácora**: `docs/handoff.md`, el estado del trabajo para la siguiente sesión: rama, tarea en curso, siguiente paso,
  check.
- **Relevo**: una sesión que se acaba y otra que sigue desde la bitácora, sin preguntar por dónde iba.
- **Punto estable**: un estado con el check en verde, con commit y subido.
- **Check**: las órdenes del proyecto que tienen que pasar en cada commit que se sube: `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`, `PYTHONPATH=src python3 -B -W error -m unittest discover -s tests -t .`.
- **Commit `WIP:`**: un commit subido con algo a medias o en rojo; la bitácora dice qué falla y por qué.
- **Rama protegida**: `main`, lo publicado; solo recibe trabajo revisado, con confirmación
  de la persona.
- **Marca de revisión**: `docs/records/reviewed.txt`, el archivo versionado con el sha del último commit revisado; los ganchos
  aceptan código hasta él.
- **Contenido frente a código**: el contenido (lo que casa con `content` de `.claude/gw.json`) no necesita revisión
  de código; todo lo demás es código.
- **Encargo a un subagente**: lo que recibe un subagente: objetivo, rutas, restricciones, el check que debe pasar y
  qué tiene que devolver.
- **Retro**: la retrospectiva de la sesión antes de ir a la rama protegida; sus propuestas se presentan a la persona y
  lo que confirme se aplica en la rama.
- **Propuesta (`.gw-new`)**: un archivo del flujo que la actualización no pudo aplicar sin perder cambios locales;
  se fusiona a mano y luego se borra.

## Términos del proyecto

Vienen del [DDD, §2](docs/ddd.md#2-lenguaje-del-dominio), que manda si algo no coincide.

- **Producto** (`Product`): Lo que se prueba: repo, versión, superficies, cómo se arranca y qué no se puede tocar.
- **Superficie** (`Surface`): Por dónde lo toca el usuario: `web`, `terminal`, `desktop`, `library`, `docs`.
- **Perfil** (`Profile`): Quién prueba: cuánto sabe, qué busca y qué herramientas tiene.
- **Conocimiento** (`Knowledge`): Lo que el perfil sabe al empezar: `none`, `public` o `full`.
- **Misión** (`Mission`): Lo que un usuario querría conseguir, sin pistas de cómo.
- **Carta** (`Charter`): Lo que explora quien conoce el producto: «explora X con Y para descubrir Z».
- **Ronda** (`Round`): Varias sesiones sobre un producto y una versión, con un presupuesto.
- **Sesión** (`Session`): Un perfil con una misión o carta, de principio a fin.
- **Sala** (`Room`): El contenedor desechable de la sesión: el producto, su conductor, datos ficticios y sin salida a la red.
- **Puerta** (`Gate`): Lo único que comunica al probador con la sala: deja pasar las acciones permitidas, las cuenta y las apunta.
- **Conductor** (`Driver`): Lo que deja usar una superficie: navegador, terminal, escritorio.
- **Rastro** (`Trace`): Lo que pasó, paso a paso: lo que se esperaba, la acción, la respuesta, los errores de consola y de red, y capturas.
- **Observación** (`Observation`): Lo que el probador cuenta: qué esperaba, qué pasó, en qué paso.
- **Oráculo** (`Oracle`): Con qué choca lo que pasó: lo prometido, otra parte del producto, una norma… Sin oráculo no hay hallazgo.
- **Hallazgo** (`Finding`): Una observación que el árbitro ha comprobado.
- **Resultado** (`Outcome`): Cómo acabó la misión: `completed`, `struggled`, `failed` o `blocked` (falló la sala, no el producto).
- **Chequeo previo** (`Precheck`): Comprobaciones automáticas antes de la ronda, sin gastar en agentes.
- **Canario** (`Canary`): Misión imposible a propósito: quien dice haberla cumplido se lo ha inventado.
- **Escenario** (`Scenario`): Tipo de producto y cualidad que se examina: un juego, la velocidad, la anonimización…
- **Método** (`Method`): Todo lo que decide cómo se prueba, con número de versión: instrucciones, reglas, herramientas, topes y modelo.
- **Lección** (`Lesson`): Algo aprendido en una ronda, con la sesión que lo demuestra. Es del método o de un producto.
- **Fuga** (`Leak`): El probador supo algo que su conocimiento no permite. Invalida la sesión.
