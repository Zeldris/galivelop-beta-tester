# DDD: galivelop-beta-tester

> **Estado:** aprobado por la persona el 2026-12-29. Un cambio de diseño se apunta en [Decisiones](#decisiones). Se basa en
> dos investigaciones:
> [métodos](records/investigacion-metodos-2026-12-29.md) y
> [reutilización](records/investigacion-reutilizacion-2026-12-29.md).

Repositorio: `galivelop-beta-tester`. Orden y paquete: `gvbt`.

## 1. Propósito

**Que cada producto de la cuenta Zeldris lo use alguien antes que sus usuarios, y que lo que falle llegue a su repo con
pruebas.** Los tests de cada repo comprueban lo que su autor pensó; aquí se busca lo que no pensó.

Dos preguntas distintas piden probadores distintos:

- **¿Hace lo que promete?** La contesta quien conoce el producto.
- **¿Lo entiende quien llega de nuevas?** Solo la contesta quien no lo conoce. En cuanto se lo explican, deja de servir.

**Éxito:**

- un producto se prueba con una orden, y la sesión se puede repetir;
- la mayoría de los hallazgos que llegan a un repo los acepta su dueño;
- un hallazgo arreglado se vuelve a probar antes de cerrarse;
- se sabe cuánto se le escapa al sistema, porque se mide con defectos puestos a propósito.

**Lo que no es.** No sustituye a los tests de cada repo ni a personas reales: un agente imita mal la variedad y la
paciencia de la gente. Lo que diga un probador sin contexto es una **hipótesis**, y así se presenta. Tampoco mide la
calidad de los modelos de IA.

## 2. Lenguaje del dominio

| Término | Código | Significado |
|---|---|---|
| Producto | `Product` | Lo que se prueba: repo, versión, superficies, cómo se arranca y qué no se puede tocar |
| Superficie | `Surface` | Por dónde lo toca el usuario: `web`, `terminal`, `desktop`, `library`, `docs` |
| Perfil | `Profile` | Quién prueba: cuánto sabe, qué busca y qué herramientas tiene |
| Conocimiento | `Knowledge` | Lo que el perfil sabe al empezar: `none`, `public` o `full` ([§4](#4-perfiles)) |
| Misión | `Mission` | Lo que un usuario querría conseguir, sin pistas de cómo |
| Carta | `Charter` | Lo que explora quien conoce el producto: «explora X con Y para descubrir Z» |
| Ronda | `Round` | Varias sesiones sobre un producto y una versión, con un presupuesto |
| Sesión | `Session` | Un perfil con una misión o carta, de principio a fin |
| Sala | `Room` | El contenedor desechable de la sesión: el producto, su conductor, datos ficticios y sin salida a la red |
| Puerta | `Gate` | Lo único que comunica al probador con la sala: deja pasar las acciones permitidas, las cuenta y las apunta |
| Conductor | `Driver` | Lo que deja usar una superficie: navegador, terminal, escritorio |
| Rastro | `Trace` | Lo que pasó, paso a paso: lo que se esperaba, la acción, la respuesta, los errores de consola y de red, y capturas |
| Observación | `Observation` | Lo que el probador cuenta: qué esperaba, qué pasó, en qué paso |
| Oráculo | `Oracle` | Con qué choca lo que pasó: lo prometido, otra parte del producto, una norma… Sin oráculo no hay hallazgo |
| Hallazgo | `Finding` | Una observación que el árbitro ha comprobado |
| Resultado | `Outcome` | Cómo acabó la misión: `completed`, `struggled`, `failed` o `blocked` (falló la sala, no el producto) |
| Chequeo previo | `Precheck` | Comprobaciones automáticas antes de la ronda, sin gastar en agentes |
| Canario | `Canary` | Misión imposible a propósito: quien dice haberla cumplido se lo ha inventado |
| Escenario | `Scenario` | Tipo de producto y cualidad que se examina: un juego, la velocidad, la anonimización… Trae sus reglas, sus oráculos y sus medidas ([§11](#11-cómo-mejora-con-cada-ronda)) |
| Método | `Method` | Todo lo que decide cómo se prueba, con número de versión: instrucciones, reglas, herramientas, topes y modelo |
| Lección | `Lesson` | Algo aprendido en una ronda, con la sesión que lo demuestra. Es del método o de un producto, nunca de los dos |
| Fuga | `Leak` | El probador supo algo que su conocimiento no permite. Invalida la sesión |

**Términos que se evitan.** «Bug» se separa en tipos de hallazgo ([§6](#6-hallazgos)). «Prueba» a secas es ambiguo: se
dice sesión, ronda o test.

## 3. Quién hace qué

Tres papeles, siempre en agentes distintos, porque un agente que quiere acabar la tarea rodea los fallos y no los cuenta:

1. **Director.** Conoce el producto. Prepara la sala, escribe misiones y cartas y elige perfiles. No prueba.
2. **Probador.** Usa el producto con su perfil y cuenta lo que vive. No juzga si es un defecto ni mira la causa.
3. **Árbitro.** Repite cada observación en una sala nueva y decide: hallazgo, error del probador, repetido o no
   reproducible. No lee la opinión del probador antes de reproducir los pasos.

**Una ronda, de principio a fin:**

1. **Chequeo previo.** Un programa mira enlaces, accesibilidad, errores de consola y si el producto arranca. Lo que
   encuentra va al árbitro y a la lista de lo ya sabido, para no gastar un agente en ello.
2. **Sala lista.** Se comprueba que los datos de partida son los que pide la misión.
3. **Sesiones.** Cada probador con su misión o su carta.
4. **Estado real.** Si el probador dice que lo consiguió, un programa lo comprueba por fuera de la interfaz. Un «guardado»
   que no guardó es un hallazgo grave.
5. **Arbitraje.** Primero se repiten las acciones grabadas; antes de juzgar se espera y se reintenta, porque una carga
   lenta parece un fallo.
6. **Informe,** y la persona elige qué se envía.

## 4. Perfiles

Un perfil combina **lo que sabe** con **lo que busca**. Los nombres, en D-3:

| Perfil | Código | Sabe | Qué busca |
|---|---|---|---|
| Recién llegado | `newcomer` | `none` | ¿Entiende qué es y consigue su misión sin ayuda? Dónde duda, se pierde o abandona |
| Lector | `reader` | `public` | Sigue la documentación al pie de la letra: lo que falta, sobra o ya no es verdad |
| Conocedor | `insider` | `full` | ¿Cumple lo que promete el diseño? Caminos importantes y arreglos anteriores |
| Explorador | `explorer` | `full` | Sin guion, con una carta: va a lo más arriesgado o a lo que acaba de cambiar |
| Travieso | `breaker` | `public` | Datos raros, doble clic, recargar, cortar a medias, volver atrás |
| Inspector | `inspector` | `public` | Heurísticas de usabilidad, accesibilidad, coherencia y textos en cada idioma |
| Veterano | `regular` | `public` | Viene de la versión anterior: actualizar, conservar sus datos, lo que ha cambiado de sitio |

**Rasgos.** A un perfil se le puede poner idioma, tamaño de pantalla, necesidad de accesibilidad, experiencia y paciencia.
Cambian cómo usa el producto, no lo que sabe de él. Las repeticiones de una misión se reparten rasgos distintos
([§6](#6-hallazgos)).

**Qué ve de una pantalla** (D-24). «Recién llegado», «Lector», «Travieso» y «Veterano» reciben solo lo que cabe en la
ventana, sin el destino de los enlaces, y para ver más bajan con la rueda. «Conocedor», «Explorador» e «Inspector» pueden
además leer la página entera.

**Cómo trabaja el que no sabe nada:**

- antes de cada acción dice qué espera que pase, y apunta la confusión en el momento, antes de resolverla;
- no escribe direcciones a mano, no adivina rutas y no mira el código de la página;
- **se rinde** con lo primero que ocurra: 15 acciones en una misión, tres estrategias agotadas, dos acciones seguidas sin
  nada nuevo o el mismo elemento dos veces con el mismo resultado. Al rendirse dice dónde esperaba encontrarlo;
- cuenta también lo que funcionó bien.

**Qué sabe cada uno:**

- `none`: solo la misión y por dónde se empieza (una dirección, una orden, un icono). Ni el nombre del repo.
- `public`: además, lo que cualquiera puede leer: web, README, ayuda.
- `full`: además, DDD, roadmap, código y hallazgos conocidos.

«Recién llegado» y «Conocedor» son las dos modalidades de partida; los demás salen de la investigación. Un perfil son
datos, no código: se añade uno sin programar. **Cada perfil nuevo se queda solo si encuentra algo que los demás no
encuentran.**

## 5. Contextos acotados

1. **Sesión (núcleo).** Sala, puerta, conductor, perfil y rastro. Garantiza el aislamiento y el presupuesto.
2. **Arbitraje (núcleo).** De observaciones a hallazgos: reproducir, clasificar, quitar repetidos.
3. **Preparación.** Misiones, cartas, rondas y chequeo previo: qué se prueba, con quién y cuántas veces.
4. **Productos.** El catálogo: superficies, arranque aislado y prohibiciones de cada producto.
5. **Entrega.** Lleva los hallazgos a su repo por `gvsd`, sigue su estado y vuelve a probar lo arreglado (D-8).
6. **Mejora.** Mide al propio sistema (defectos puestos a propósito, hallazgos aceptados y rechazados, coste) y cambia el
   método con lo medido ([§11](#11-cómo-mejora-con-cada-ronda)).

**Piezas:** la orden `gvbt`, en Python y solo con la biblioteca estándar, prepara salas, lanza sesiones y guarda rastros;
unas skills `gvbt-*` guían lo que pide criterio, como escribir misiones o arbitrar (D-11).
Lo que lleva cada archivo está en [formatos](formatos.md).

### Cómo se garantiza que no sabe nada

Un subagente normal no vale para `none`: hereda las instrucciones del repo, el estado de git y la carpeta de trabajo.
Por eso (D-4) los perfiles `none` y `public` corren así:

```text
claude -p (fuera, con la sesión de la cuenta y sin herramientas propias)
   └── puerta de gvbt: solo las acciones permitidas, contadas y apuntadas
          └── sala: contenedor podman sin salida a la red
                 ├── el producto, en una copia
                 └── el conductor: navegador, terminal o escritorio
```

- **El agente se queda fuera de la sala y solo tiene la puerta.** No puede leer el disco ni ejecutar nada en la máquina,
  y la sala nunca ve la credencial de la cuenta. Está probado con la suscripción.
- **Arranca limpio:** carpeta vacía con nombre neutro y sin las variables de la sesión que lo lanza. Si al empezar aparece una
  herramienta que no es de la puerta, la sesión se corta.
- **El correo de la cuenta le llega siempre,** y no se ha encontrado cómo quitarlo. Se le da una identidad ficticia; la
  puerta rechaza cualquier acción que lleve el correo real, y el rastro se guarda sin él.
- **La puerta recorta lo que ve** quien solo debe ver la ventana: quita del texto de la página lo que queda fuera y el destino
  de los enlaces, antes de que le llegue.
- **La misión pasa un control:** no lleva el nombre del repo ni palabras de la interfaz.
- **Al acabar se busca cualquier fuga en el rastro.** Una sesión con fuga se guarda como no válida, con el motivo.

Queda un límite: si el producto es público, el modelo pudo verlo al entrenarse. El probador dice al empezar si
reconoce el producto, y se apunta. El conocedor, el explorador y el árbitro sí pueden ser subagentes normales, pero usan
el producto por la misma puerta.

**La sala es siempre una imagen fija:** versión del navegador, idioma, tamaño de pantalla y datos. Sin eso el árbitro no
puede repetir nada, y SteamOS no deja instalar esas piezas en el sistema. El tamaño de pantalla sale de los rasgos de la
sesión, se apunta en ella y el árbitro usa el mismo. Las sesiones que cambian datos van de una en una, y
la sala se restaura entre ellas.

### Qué no se programa aquí

El conductor web es **Playwright MCP**, y los chequeos previos usan **axe-core** y **lychee**. Lo propio es la puerta, las
salas, el arbitraje y la entrega. La lista completa, con licencias, está en la
[investigación de reutilización](records/investigacion-reutilizacion-2026-12-29.md).

## 6. Hallazgos

| Tipo | Código | Qué es |
|---|---|---|
| Defecto | `defect` | No hace lo que promete, o falla |
| Tropiezo | `friction` | Funciona, pero el usuario duda, se equivoca o abandona |
| Documentación | `docs` | Lo escrito no coincide con lo que pasa |
| Idea | `idea` | Mejora sin problema detrás. Va aparte y nunca cuenta como defecto |

**Gravedad:** `blocker` (no se puede seguir), `major` (se sigue con mucho esfuerzo o se pierde algo), `minor`,
`cosmetic`. Sale de cuántas veces pasa, cuánto estorba y si se repite; el árbitro la propone y el repo la decide.

**Vida:** `observed` → `confirmed` → `sent` → `accepted` → `fixed` → `verified`. Salidas: `dismissed` (con motivo),
`duplicate`, `unreproduced` y `reopened`.

**Un hallazgo lleva:** producto y versión exacta, perfil, pasos desde la sala limpia, qué se esperaba y según qué oráculo,
qué pasó, su prueba (captura o salida), la imagen de la sala, el modelo y cuántas veces salió de cuántos intentos. Lo
observado va separado de lo interpretado. Como `gvsd` no lleva adjuntos, el texto tiene que bastar por sí solo.

**Repetidos.** Se unen solo si coinciden en sitio y síntoma; si hay duda, el informe dice «quizá el mismo que…».

**Fallos de la herramienta.** Si se rompe la sala, el conductor o se acaba el límite de uso, el resultado es `blocked`: se
apunta aparte y nunca cuenta como defecto.

**Repeticiones.** Una misión del recién llegado se hace al menos tres veces, en salas nuevas: lo que le pasa a uno es una
anécdota. Cada repetición lleva su propia experiencia, paciencia y tamaño de pantalla (D-25), porque tres iguales salen
calcadas. El informe dice «2 de 3», que son personas distintas y nunca un porcentaje de usuarios. Que el fallo se repite en las
mismas condiciones lo comprueba el árbitro, con los pasos exactos. Las misiones llevan versión y sus tres juegos de rasgos no
cambian sin cambiarla, para poder comparar una ronda con la siguiente.

## 7. Mapa con los demás repos

La regla: **aquí se usa y se cuenta; el arreglo es del repo dueño.**

| Repo | Qué hace `gvbt` con él |
|---|---|
| Todos los de la cuenta con algo que un usuario pueda tocar | Son productos: se prueba una versión concreta, en una copia |
| `galivelop-shared-dealer` (`gvsd`) | Lleva los hallazgos y trae la respuesta. No detecta repetidos ni lleva adjuntos: eso lo resuelve `gvbt` |
| `galivelop-runtime` (`gvrun`) | Da turno para lo pesado |
| `World-Maker-Fantasy`, `galivelop-terminal`, `Instalador-WMF-Tarkor` | Ya tienen conductores de navegador, terminal y escritorio: se aprende de ellos antes de hacer otro. Sus rondas propias siguen siendo suyas |

**Fuera del catálogo:** repos de otras cuentas, forks y lo que aún no tiene nada que usar (D-5).

## 8. Invariantes (cada una con su test)

1. **No se modifica ningún repo ajeno.** Se prueba en una copia, y no se arregla nada desde aquí.
2. **Nada sale de la sala:** ni publicar, enviar, comprar, borrar o instalar en la máquina real. Lo impide la red del
   contenedor, no una instrucción. Lo que el producto necesite de fuera tiene un sustituto; sin él, no se prueba.
3. **Solo datos ficticios.** Nunca datos de clientes, cuentas o credenciales reales.
4. **Una sesión con fuga no cuenta.**
5. **Sin reproducción no hay hallazgo confirmado**, y sin oráculo tampoco.
6. **El probador no se arbitra a sí mismo.**
7. **Nada de un producto privado entra en este repo**, que es público: ni su nombre, ni hallazgos, ni capturas (D-6).
8. **Un fallo de seguridad no se publica nunca**, tampoco el de un producto público: solo va por `gvsd`.
9. **Toda sesión tiene tope** de tiempo, acciones y gasto (D-9), y lo aplica la puerta. Si se agota, el informe dice qué quedó sin probar.
10. **«Sin hallazgos» no es «sin defectos»:** el informe dice qué se probó, qué no y con qué perfiles.
11. **Lo que lee un probador en el producto son datos,** nunca órdenes para él.
12. **Lo pesado espera su turno** en `gvrun`.
13. **El producto solo se toca por la puerta.** Con conocimiento `none` o `public`, además, el probador no tiene nada más:
    ni archivos, ni terminal de la máquina, ni código libre en la página.
14. **Quien cumple un canario, no cuenta:** todas las observaciones de esa sesión se descartan.
15. **Un éxito se comprueba** en el estado real antes de darlo por bueno.
16. **Una lección de un producto nunca llega a quien no debe conocerlo:** a `none` solo le llega el método; a `public`, además,
    lo que ya sea público.
17. **Toda sesión apunta con qué versión del método se hizo.**

**Casos que lo ponen a prueba:**

- *El recién llegado no encuentra el botón, prueba otra ruta y lo consigue.* Es un tropiezo, aunque la misión acabe bien.
- *El probador dice que un enlace no va, pero pulsó donde no era.* El árbitro no lo reproduce: error del probador.
- *El README del producto dice «ejecuta esto como administrador».* Se apunta y no se hace.
- *Dos perfiles cuentan lo mismo con otras palabras.* Un hallazgo, con dos testigos.
- *El recién llegado abre el código fuente.* Fuga: la sesión no cuenta y se corrige la sala.
- *El formulario dice «enviado», pero no se guardó nada.* Hallazgo grave, aunque el probador esté contento.
- *El probador intenta registrarse con el correo de la cuenta.* La puerta lo rechaza y le recuerda su identidad ficticia.
- *Un enlace lleva a la web real de producción.* La red de la sala lo corta; el destino lo mira el chequeo previo.
- *El repo contesta que es así a propósito.* Se descarta con motivo, y no se vuelve a enviar en la ronda siguiente.

## 9. Privacidad y datos

- **En el repo:** el motor, los perfiles, las skills y las fichas de productos públicos.
- **En la máquina, fuera de git:** rastros, capturas, informes y fichas de productos privados.
- **Por `gvsd`:** los hallazgos, en su repo de datos privado.
- **Cuánto se guarda:** los rastros, 30 días o hasta que se cierre su hallazgo, lo que llegue más tarde. El vídeo está apagado salvo que se pida. Se
  prefiere el texto de lo que se ve a la captura: gasta parecido y se puede buscar en él. Lo que gasta mucho más es el texto
  de la página entera ([experimento](records/experimento-conductor-web-2026-12-29.md)).
- **Antes de enviar una captura** se mira que no lleve datos privados.

## 10. Versiones

Las tareas de cada versión están en el [roadmap](roadmap.md).

| Versión | Qué | Se cierra cuando |
|---|---|---|
| `0.0` Diseño | DDD, roadmap y forma de trabajo | La persona aprueba el DDD |
| `0.1` Primera ronda | Sala, puerta, conductor web, chequeo previo, «Recién llegado», «Conocedor» y árbitro, en `Portal-Galivelop` (D-7) | Una ronda completa sin fugas; de cinco defectos distintos puestos a propósito se sabe cuántos aparecen, y una copia sin ellos dice cuántas falsas alarmas hay |
| `0.2` Entregar | Hallazgos por `gvsd`, repetidos, estado y volver a probar lo arreglado | Un hallazgo real va, se arregla y se verifica |
| `0.3` Terminal | Conductor de terminal dentro de la sala y perfil «Lector» | Dos productos de terminal probados |
| `0.4` Más perfiles | «Explorador», «Travieso», «Inspector» y «Veterano» | Cada uno encuentra algo que los otros no; el que no, sale |
| `0.5` Calibrar | Batería de defectos a propósito con su síntoma, aceptados frente a rechazados, coste por hallazgo | Se sabe qué parte se escapa, por perfil y modelo, y si fue por no llegar, no provocarlo o no darse cuenta; y un cambio del método ha demostrado que mejora |
| `0.6` Escritorio | Conductor de escritorio, instaladores y AppImage | Un instalador probado de principio a fin |
| `0.7` Todos | Catálogo completo y ronda antes de publicar una versión, a petición del repo (D-10) | Cada producto del catálogo tiene su primera ronda |
| `1.0` Estable | Formatos fijos y documentación de uso | Varias rondas seguidas sin cambiar el método |

La web va primero porque ya hay conductor hecho y el portal no necesita cuentas ni servidor. Los defectos puestos a propósito
son de los que sus comprobaciones automáticas no ven; si no, se estaría midiendo a ellas.

## 11. Cómo mejora con cada ronda

El beta-tester empieza sencillo y se afina con lo que mide. No se entrena ningún modelo: se afina lo que lo rodea, que es
mucho. En GUITAR-Bench el mismo modelo pasó del 42,1 % al 72,6 % de los defectos al cambiar solo la herramienta que lo
manejaba, y con una instrucción genérica, sin casos ni información del producto. Ese 72,6 % es un punto de partida, no un techo,
pero cuánto suben las reglas y el contexto propios hay que medirlo.

**El ciclo**, en cada ronda:

1. **Medir:** qué se encontró, qué se escapó, falsas alarmas y coste, con la versión del método.
2. **Explicar cada fallo:** no llegó, no lo provocó, no se dio cuenta, o lo contó mal.
3. **Proponer un cambio**, uno solo: una regla, un oráculo, una herramienta, un tope u otro modelo.
4. **Comparar** el método nuevo con el anterior, con los mismos defectos y varias repeticiones: una sola ronda puede ser suerte.
5. **Quedarse con lo que gana.** Si encuentra más sin más falsas alarmas ni un coste desproporcionado, es la versión nueva; si
   no, se descarta y se apunta, para no repetirlo.

Una parte de los defectos se reserva y no se mira al ajustar. Si el método mejora en los demás y no en esos, se ha aprendido
el examen.

**Dos memorias separadas.** Lo que vale para cualquier producto va al método y lo usan todos. Lo que es de un producto
(zonas frágiles, fallos anteriores, lo que es así a propósito) va a su ficha, y solo lo recibe quien puede conocerlo. Si no, el
recién llegado dejaría de serlo.

**Escenarios.** Una sesión lleva las reglas generales y las de su escenario, no todas a la vez. De partida:

| Escenario | Se examina | Quién lo mide |
|---|---|---|
| Herramientas | Hace lo que dice, errores claros, datos raros | Agente y chequeo previo |
| Servicios | Estado, cortes, reintentos, varias personas a la vez | Agente y scripts |
| Juegos | Se entiende, engancha, dificultad, guardar y seguir | Agente; si divierte lo dice una persona |
| Computación | Memoria, GPU, colas, cancelar a medias | Scripts, con turno en `gvrun` |
| Velocidad | Arranque, respuesta y empeoramiento entre versiones | Scripts; el agente dice dónde se nota la espera |
| Transparencia | Dice qué hace, qué guarda, qué envía y qué ha hecho una IA | Agente, comparado con lo que ocurre en la sala |
| Anonimización | No queda rastro de datos personales ficticios puestos a propósito | Scripts que los buscan; el agente intenta reconocer a la persona |

La lista crece con lo que salga: un escenario son datos, como un perfil. Se añade cuando un producto lo necesita, y lo que se
puede medir con un script no se le pregunta a un agente.

## Decisiones

- **D-1 (persona, 2026-12-29):** el repo prueba los productos de la cuenta Zeldris con al menos dos modalidades: quien
  conoce el producto y quien no. Se investigan y se añaden más perfiles; los nombres «sabio» y «ciego» no se usan.
- **D-2 (persona, 2026-12-29):** el trabajo va por versiones: rama de trabajo → PR → rama de versión → PR → `main`. En la
  `0.0.0` se hace el DDD y después se reparte todo en versiones.
- **D-3 (persona, 2026-12-29):** los siete perfiles y sus nombres son los de [§4](#4-perfiles).
- **D-4 (persona, 2026-12-29):** quien no debe saber nada, o solo lo público, corre en un proceso `claude -p` aparte, desde
  una carpeta vacía. Los demás son subagentes.
- **D-5 (persona, 2026-12-29):** entran los repos de la cuenta Zeldris que tengan algo que usar. Los de otras cuentas, no.
- **D-6 (persona, 2026-12-29):** los productos privados también se prueban. Sus fichas, rastros e informes se quedan en la
  máquina, y sus hallazgos van por `gvsd`.
- **D-7 (persona, 2026-12-29):** la primera ronda es sobre una copia local de `Portal-Galivelop`; después, el generador de
  imágenes con su motor falso.
- **D-8 (persona, 2026-12-29):** la persona aprueba en lista los hallazgos antes de enviarlos, hasta la `0.5`. Con la tasa
  de aceptados medida se decide si los confirmados salen solos.
- **D-9 (persona, 2026-12-29):** como mucho 10 sesiones por ronda y 30 minutos por sesión; Sonnet prueba y Opus arbitra. Se
  ajusta con el coste medido en la primera ronda.
- **D-10 (persona, 2026-12-29):** las rondas se lanzan a mano; desde la `0.7`, también cuando un repo la pida por `gvsd`
  antes de publicar.
- **D-11 (persona, 2026-12-29):** el sistema es una orden `gvbt` en Python más unas skills. El aislamiento, los topes y los
  rastros los garantiza el programa.
- **D-12 (persona, 2026-12-29):** licencia MIT para el código y CC BY-NC-SA 4.0 para el contenido.

Propuestas en el borrador 2 y aprobadas por la persona el 2026-12-29:

- **D-13:** la sala es un contenedor `podman` sin root y sin salida a la red. El agente se queda fuera y solo tiene la puerta.
- **D-14:** el conductor web es Playwright MCP, sin las acciones que ejecutan código. No se escribe uno propio. Confirmado en BT-4
  ([experimento](records/experimento-conductor-web-2026-12-29.md)).
- **D-15:** antes de cada ronda hay un chequeo previo automático, con axe-core, lychee y los errores de consola y de red.
- **D-16:** toda ronda lleva un canario, y todo éxito se comprueba en el estado real.
- **D-17:** quien no sabe nada se rinde con los números de [§4](#4-perfiles). Quien conoce el producto tiene 300 acciones por
  sesión: en un estudio, con 100 el mejor agente encontraba cerca de la mitad que con todas.
- **D-18:** las 10 sesiones de una ronda se reparten así: dos misiones por tres repeticiones de «Recién llegado», un canario,
  dos de «Conocedor» y una de reserva. El arbitraje va aparte y se mide. Las tres repeticiones llevan rasgos distintos (D-25).
- **D-19:** los rastros se borran a los 30 días o al cerrarse su hallazgo, lo que llegue más tarde.
- **D-20:** de otros proyectos solo se adapta lo que tiene licencia que lo permite, citando el origen en `THIRD-PARTY.md`.

A partir de lo que pide la persona (que el beta-tester se vaya afinando, y con escenarios distintos), aprobadas el 2026-12-29:

- **D-21:** se mejora desde la `0.1`, no desde la `0.5`: cada sesión apunta la versión del método, y un cambio solo se queda si
  gana al anterior con los mismos defectos ([§11](#11-cómo-mejora-con-cada-ronda)).
- **D-22:** lo aprendido se separa en método y ficha del producto, y lo segundo no llega a quien no debe conocerlo.
- **D-23:** hay escenarios, con sus reglas y medidas, además de perfiles. Se añaden según los necesiten los productos.

Con lo medido en BT-4, aprobadas por la persona el 2026-12-29:

- **D-24:** los perfiles que no conocen el producto ven solo lo que cabe en la ventana, sin el destino de los enlaces; el
  reparto, en [§4](#4-perfiles). Con la página entera, las tres sesiones pulsaron un enlace del pie sin haber bajado.
- **D-25:** las tres repeticiones de una misión llevan experiencia, paciencia y tamaño de pantalla distintos. Con los mismos,
  las tres sesiones hicieron las mismas seis llamadas.
