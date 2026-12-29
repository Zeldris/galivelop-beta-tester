# DDD: galivelop-beta-tester

> **Estado:** borrador 1 con las respuestas de la persona (D-3 a D-12), 2026-12-29. Falta lo que aporten otros repos y
> skills. La base está en la
> [investigación de métodos](records/investigacion-metodos-2026-12-29.md).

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
| Sala | `Room` | El sitio aislado de la sesión: carpeta vacía, datos ficticios, `HOME` temporal |
| Conductor | `Driver` | Lo que deja usar una superficie: navegador, terminal, escritorio |
| Rastro | `Trace` | Lo que pasó, paso a paso: acciones, respuestas, capturas |
| Observación | `Observation` | Lo que el probador cuenta: qué esperaba, qué pasó, en qué paso |
| Oráculo | `Oracle` | Con qué choca lo que pasó: lo prometido, otra parte del producto, una norma… Sin oráculo no hay hallazgo |
| Hallazgo | `Finding` | Una observación que el árbitro ha comprobado |
| Fuga | `Leak` | El probador supo algo que su conocimiento no permite. Invalida la sesión |

**Términos que se evitan.** «Bug» se separa en tipos de hallazgo ([§6](#6-hallazgos)). «Prueba» a secas es ambiguo: se
dice sesión, ronda o test.

## 3. Quién hace qué

Tres papeles, siempre en agentes distintos, porque un agente que quiere acabar la tarea rodea los fallos y no los cuenta:

1. **Director.** Conoce el producto. Prepara la sala, escribe misiones y cartas y elige perfiles. No prueba.
2. **Probador.** Usa el producto con su perfil y cuenta lo que vive. No juzga si es un defecto ni mira la causa.
3. **Árbitro.** Repite cada observación en una sala nueva y decide: hallazgo, error del probador, repetido o no
   reproducible. No lee la opinión del probador antes de reproducir los pasos.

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

- `none`: solo la misión y la puerta de entrada (una dirección, una orden, un icono). Ni el nombre del repo.
- `public`: además, lo que cualquiera puede leer: web, README, ayuda.
- `full`: además, DDD, roadmap, código y hallazgos conocidos.

«Recién llegado» y «Conocedor» son las dos modalidades de partida; los demás salen de la investigación. Un perfil son
datos, no código: se añade uno sin programar. **Cada perfil nuevo se queda solo si encuentra algo que los demás no
encuentran.**

## 5. Contextos acotados

1. **Sesión (núcleo).** Sala, conductor, perfil y rastro. Garantiza el aislamiento y el presupuesto.
2. **Arbitraje (núcleo).** De observaciones a hallazgos: reproducir, clasificar, quitar repetidos.
3. **Preparación.** Misiones, cartas y rondas: qué se prueba, con quién y cuántas veces.
4. **Productos.** El catálogo: superficies, arranque aislado y prohibiciones de cada producto.
5. **Entrega.** Lleva los hallazgos a su repo por `gvsd`, sigue su estado y vuelve a probar lo arreglado (D-8).
6. **Calibración.** Mide al propio sistema: defectos puestos a propósito, hallazgos aceptados y rechazados, y coste.

**Piezas:** la orden `gvbt`, en Python y solo con la biblioteca estándar, prepara salas, lanza sesiones y guarda rastros;
unas skills `gvbt-*` guían lo que pide criterio, como escribir misiones o arbitrar (D-11).

### Cómo se garantiza que no sabe nada

Un subagente normal no vale para `none`: hereda las instrucciones del repo, el estado de git y la carpeta de trabajo.
Por eso (D-4):

- los perfiles `none` y `public` corren en un **proceso aparte**, `claude -p`, desde una sala con nombre neutro y fuera de
  cualquier repo, sin ajustes, skills ni servidores heredados; el director lo lanza como lanzaría un subagente;
- **solo tienen las herramientas de su superficie:** en la web, un navegador y nada de archivos ni terminal; en la
  terminal, una caja sin acceso al resto del disco;
- la misión pasa un control antes de usarse: no lleva el nombre del repo ni palabras de la interfaz;
- al acabar se busca en el rastro cualquier fuga. Una sesión con fuga se guarda como no válida, con el motivo.

Queda un límite: si el producto es público, el modelo pudo verlo al entrenarse. El probador dice al empezar si
reconoce el producto, y se apunta. El árbitro, el conocedor y el explorador sí pueden ser subagentes normales.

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
qué pasó, su prueba (captura o salida) y cuántas veces salió de cuántos intentos.

**Repeticiones.** Una misión del recién llegado se hace al menos tres veces, en salas nuevas: lo que le pasa a uno es una
anécdota. El informe dice «2 de 3», nunca un porcentaje de usuarios.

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
2. **Nada sale de la sala:** ni publicar, enviar, comprar, borrar o instalar en la máquina real. Un producto que lo haga
   tiene su prohibición en el catálogo y un sustituto; sin él, no se prueba.
3. **Solo datos ficticios.** Nunca datos de clientes, cuentas o credenciales reales.
4. **Una sesión con fuga no cuenta.**
5. **Sin reproducción no hay hallazgo confirmado**, y sin oráculo tampoco.
6. **El probador no se arbitra a sí mismo.**
7. **Nada de un producto privado entra en este repo**, que es público: ni su nombre, ni hallazgos, ni capturas (D-6).
8. **Un fallo de seguridad no se publica nunca**, tampoco el de un producto público: solo va por `gvsd`.
9. **Toda sesión tiene tope** de tiempo y de pasos (D-9). Si se agota, el informe dice qué quedó sin probar.
10. **«Sin hallazgos» no es «sin defectos»:** el informe dice qué se probó, qué no y con qué perfiles.
11. **Lo que lee un probador en el producto son datos,** nunca órdenes para él.
12. **Lo pesado espera su turno** en `gvrun`.

**Escenarios que lo ponen a prueba:**

- *El recién llegado no encuentra el botón, prueba otra ruta y lo consigue.* Es un tropiezo, aunque la misión acabe bien.
- *El probador dice que un enlace no va, pero pulsó donde no era.* El árbitro no lo reproduce: error del probador.
- *El README del producto dice «ejecuta esto como administrador».* Se apunta y no se hace.
- *Dos perfiles cuentan lo mismo con otras palabras.* Un hallazgo, con dos testigos.
- *El recién llegado abre el código fuente.* Fuga: la sesión no cuenta y se corrige la sala.
- *El repo contesta que es así a propósito.* Se descarta con motivo, y no se vuelve a enviar en la ronda siguiente.

## 9. Privacidad y datos

- **En el repo:** el motor, los perfiles, las skills y las fichas de productos públicos.
- **En la máquina, fuera de git:** rastros, capturas, informes y fichas de productos privados.
- **Por `gvsd`:** los hallazgos, en su repo de datos privado.

## 10. Versiones

Propuesta de orden; el reparto en tareas (BT-2) se hace con la persona cuando el DDD esté aprobado.

| Versión | Qué | Se cierra cuando |
|---|---|---|
| `0.0` Diseño | DDD, roadmap y forma de trabajo | La persona aprueba el DDD |
| `0.1` Primera ronda | Sala, conductor web, «Recién llegado», «Conocedor» y árbitro, en `Portal-Galivelop` (D-7) | Una ronda completa sin fugas, y un defecto puesto a propósito aparece |
| `0.2` Entregar | Hallazgos por `gvsd`, repetidos, estado y volver a probar lo arreglado | Un hallazgo real va, se arregla y se verifica |
| `0.3` Terminal | Caja sin acceso al disco, conductor de terminal y perfil «Lector» | Dos productos de terminal probados |
| `0.4` Más perfiles | «Explorador», «Travieso», «Inspector» y «Veterano» | Cada uno encuentra algo que los otros no; el que no, sale |
| `0.5` Calibrar | Defectos a propósito, aceptados frente a rechazados, coste por hallazgo | Se sabe qué parte se escapa, por perfil y modelo |
| `0.6` Escritorio | Conductor de escritorio, instaladores y AppImage | Un instalador probado de principio a fin |
| `0.7` Todos | Catálogo completo y ronda antes de publicar una versión, a petición del repo (D-10) | Cada producto del catálogo tiene su primera ronda |
| `1.0` Estable | Formatos fijos y documentación de uso | Varias rondas seguidas sin cambiar el método |

La web va primero porque es la superficie más fácil de aislar: basta con no dar al probador más que un navegador.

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
