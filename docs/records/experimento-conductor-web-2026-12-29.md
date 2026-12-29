# Experimento: Playwright MCP en una sala sin red (2026-12-29)

BT-4. **Pregunta:** ¿arranca Playwright MCP en un contenedor `podman` sin red en SteamOS, lo maneja un `claude -p` desde
fuera y cuánto gasta? **Respuesta: sí a todo, y D-14 se queda.** No hizo falta probar agent-browser. El código fue de
usar y tirar; lo que sirve para BT-7, BT-8 y BT-9 está aquí.

## Montaje

- SteamOS, `podman` 6.0.2 sin root, Claude Code 2.1.358, producto: el `dist` de `Portal-Galivelop`, copiado en la imagen.
- Imagen: `mcr.microsoft.com/playwright:v1.66.0-noble` más `@playwright/mcp@0.0.87`. **Las dos versiones van juntas:** la
  `0.0.87` pide el Chromium 1259, el que trae la imagen; la `0.0.88` ya es de Playwright 1.67.
- Sala: `--network none --cap-drop all --security-opt no-new-privileges --read-only --shm-size 1g --memory 3g
  --pids-limit 512`, usuario `pwuser`, y `/tmp` y la carpeta personal de `pwuser` como `tmpfs` con `mode=1777`. Sin ese modo la carpeta
  personal es de root y el navegador se cierra al abrir, con un error de `chrome_crashpad_handler` que no lo explica.
- Conductor: `podman exec -i <sala> node …/@playwright/mcp/cli.js --headless --isolated --browser chromium --codegen none
  --viewport-size 1280x800 --output-dir /tmp/out`, por la entrada y salida estándar.
- Probador: `claude -p` con `env -i`, los ajustes de la
  [investigación de reutilización](investigacion-reutilizacion-2026-12-29.md) y `--model sonnet --effort medium
  --max-budget-usd`, desde una carpeta vacía.

## Aislamiento

| Comprobación | Resultado |
|---|---|
| Arranque de la sala | 0,5 s; la primera página, unos 3-4 s más |
| Red | Solo `lo`. Desde la sala, `ENETUNREACH`; en el navegador, `ERR_INTERNET_DISCONNECTED` |
| `file:` en el navegador | Bloqueado por el conductor |
| Disco, permisos y variables | Solo lectura, sin capacidades, sin carpetas de la máquina ni variables de la cuenta |
| Herramientas del probador | Solo las de la sala, en las 5 sesiones |
| Correo de la cuenta en el rastro | No aparece en ninguna de las 5 |
| Ruta personal en el rastro | Solo en el mensaje de inicio de `claude` (`memory_paths`): hay que quitarla al guardar |
| Sandbox propio de Chromium | No arranca en esta sala (`--sandbox` falla): la barrera es el contenedor |

## Gasto

Dólares a precio de lista, tal como los da `claude`; con la suscripción cuentan como uso.

| Sesión | Cómo mira la página | Llamadas | Contexto final | Tiempo | Coste |
|---|---|---:|---:|---:|---:|
| Recién llegado, tres veces la misma misión | Árbol de la página entera | 6 | 28.000 | 23-25 s | 0,14 $ |
| Recién llegado, la misma misión | Capturas y clic por coordenadas | 16 | 20.000 | 36 s | 0,12 $ |
| Repaso largo, de quien conoce la web | Árbol entero, con búsquedas | 42 | 94.000 | 88 s | 0,57 $ |

- Definir las herramientas y las instrucciones cuesta unos 5.400 tokens al empezar.
- **La portada entera son 35.000 caracteres, unos 15.000 tokens; una captura de la ventana, unos 1.500.** El DDD §9 dice lo
  contrario: que la captura gasta mucho más.
- Con diez sesiones (siete de recién llegado y tres largas), una ronda rondaría los 3 $, sin el arbitraje.
- El contexto crece unos 2.000 tokens por llamada en el repaso largo: 300 acciones (D-17) no caben en una sesión así sin
  recortar lo que se lee. Es una extrapolación de una sola sesión.

**Filtrar lo que no se ve.** Con `boxes: true` cada elemento trae su posición, y se puede quitar lo que queda fuera de la
ventana y las líneas `/url:`. Medido sin agente, en caracteres:

| Página | Entera | Solo lo visible |
|---|---:|---:|
| Portada | 34.943 | 3.413 |
| Equipo | 12.272 | 1.899 |
| Novedades | 20.214 | 2.920 |
| Descargas | 10.789 | 2.711 |
| Diario | 21.148 | 3.565 |

## Lo que cambia para el diseño

1. **Con el árbol entero, el recién llegado ve de más.** Las tres sesiones pulsaron un enlace del pie sin bajar por la
   página, y el árbol enseña el destino de cada enlace. Con capturas bajó con la rueda, abrió «Participa» y dudó donde
   dudaría una persona (Q-11).
2. **Tres repeticiones iguales salen casi calcadas:** las mismas seis llamadas en las tres. Repetir así no da tres
   opiniones (Q-12).
3. **La puerta (BT-8) tiene que mirar los argumentos, no solo el nombre de la acción:** `target` acepta selectores además de
   referencias (los probadores usaron `main` aunque tenían prohibidos los selectores), varias acciones aceptan `filename`, y
   `browser_navigate` acepta cualquier dirección.
4. **De las 25 herramientas, 11 se quitaron sin que hicieran falta:** las que ejecutan código, suben archivos, arrastran,
   leen la red o la consola, y cambian o cierran la ventana.
5. Decirle a un probador que «conoce» el producto no basta: contestó que no lo recordaba. El conocedor necesita su material.

**Límites.** Un solo producto, un modelo y una misión corta. La variante de capturas y el repaso largo se hicieron una vez.
El filtro se midió, pero ningún probador lo ha usado. Lo que contaron del portal no lo ha comprobado nadie: no son hallazgos.
