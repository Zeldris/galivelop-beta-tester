<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/bt-3-cierre-0-0`, que sale de `version/0.0.0` y vuelve a ella por PR |
| **Fase / tarea** | `0.0` «Diseño»: BT-1, BT-2 y BT-3 hechas; queda llevar la versión a `main` |
| **Último punto estable** | BT-3 fusionada en `version/0.0.0`; código revisado (solo configuración) y retro escrita, sin decidir |
| **Siguiente paso** | la persona decide las propuestas P1 a P6 de la [retro](records/retro-2026-12-29-cierre-0-0.md); se aplica lo aprobado, PR a `version/0.0.0`, `reviewed.sh` y, con su confirmación, PR a `main`. Después, `version/0.1.0` con BT-4 |
| **Check** | `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`: verde |

## Para la próxima publicación

`version/0.0.0`: el workflow, el DDD y el roadmap. El DDD está aprobado; faltan la retro y la confirmación de la persona para ir a `main`.

## Hecho (5 últimas)

1. 2026-12-29 — BT-3: alta en `gvsd` como `gvbt` y aviso a los dos primeros productos.
2. 2026-12-29 — BT-2: versiones repartidas en tareas, mejora continua y escenarios aprobados (D-21 a D-23), y PR 1 fusionado en `version/0.0.0`.
3. 2026-12-29 — BT-1: DDD aprobado y tarea cerrada.
4. 2026-12-29 — BT-1: borrador 2 del DDD e investigación de reutilización.
5. 2026-12-29 — BT-1: respuestas a Q-1…Q-10 como decisiones, y licencias.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
