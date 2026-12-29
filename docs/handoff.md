<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/bt-1-workflow`, que sale de `version/0.0.0` y vuelve a ella por PR |
| **Fase / tarea** | `0.0` «Diseño»: BT-1, respuestas de la persona pasadas al DDD (D-3 a D-12); en marcha, la búsqueda de skills, herramientas y piezas propias que reutilizar |
| **Último punto estable** | respuestas en el DDD y licencias añadidas, con el check en verde |
| **Siguiente paso** | con la búsqueda de reutilización (skills publicadas, herramientas abiertas, repos propios), escribir el borrador 2 del DDD y presentarlo; si la sesión se cortó, repetir la búsqueda |
| **Check** | `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`: verde |

## Para la próxima publicación

`version/0.0.0`: el workflow, el DDD y el roadmap. Espera a que la persona apruebe el DDD.

## Hecho (5 últimas)

1. 2026-12-29 — BT-1: respuestas a Q-1…Q-10 como decisiones, y licencias.
2. 2026-12-29 — BT-1: borrador 1 del DDD, investigación de métodos y preguntas Q-1 a Q-10.
3. 2026-12-29 — BT-1: repo público creado y workflow v0.11.0 instalado con `gw-init`.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
