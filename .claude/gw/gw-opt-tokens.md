<!-- galivelop-workflow v0.11.0 -->
# gw-opt-tokens — notas del proyecto

Las lee la skill `gw-opt-tokens` antes de proponer nada, y se actualizan cuando la persona aprueba un cambio. El flujo
las crea una vez; desde entonces son del proyecto.

## Herramientas que ya ahorran

<!-- Una línea cada una, con cómo se corre. -->
- `python3 .claude/gw/scripts/recover.py --state` y `--search "<texto>"`: recuperar lo que se llevó una
  compactación.
- `gw-orchestrate-dealer`: el trabajo de más de un paso, repartido a subagentes de contexto limpio.

## Costes conocidos

- Un `Explore` sin `model` hereda el de la sesión: ponlo siempre, `sonnet` para inventarios y lecturas, y pide la lista
  completa con rutas. En la `0.0`, dos con Opus gastaron 1.580.754 tokens de entrada; uno parecido con Sonnet, 504.279.
- `docs/ddd.md` se lee por su sección y una vez: en la `0.0` se tocó 21 veces y arrastró 95.886 tokens.

## Ajustes en vigor

- Ventana de compactación automática: `CLAUDE_CODE_AUTO_COMPACT_WINDOW` en `.claude/settings.json`.

## Referencias medidas

- 2026-12-29, `0.0` entera (`measure.py --since 94b0b85`): 60 llamadas, contexto medio 107.341, entrada 6.440.477, dos
  compactaciones; sus 7 subagentes, 46 llamadas y entrada 3.769.532. Unos 12,50 $ de referencia.
