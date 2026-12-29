<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/bt-2-versiones`, que sale de `version/0.0.0` y vuelve a ella por PR |
| **Fase / tarea** | `0.0` «Diseño»: BT-2 hecha, versiones repartidas en tareas; queda BT-3 |
| **Último punto estable** | roadmap con las tareas de la `0.1` a la `1.0`, con el check en verde |
| **Siguiente paso** | BT-3 en `claude/bt-3-alta-gvsd`, desde `version/0.0.0`: enseñar a la persona el mensaje y los destinatarios antes de dar el alta en `gvsd` y enviar; después, la retro y el PR a `main`, y abrir `version/0.1.0` con BT-4 |
| **Check** | `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`: verde |

## Para la próxima publicación

`version/0.0.0`: el workflow, el DDD y el roadmap. El DDD está aprobado; faltan BT-3, la retro y la confirmación de la persona para ir a `main`.

## Hecho (5 últimas)

1. 2026-12-29 — BT-2: versiones repartidas en tareas, mejora continua y escenarios aprobados (D-21 a D-23), y PR 1 fusionado en `version/0.0.0`.
2. 2026-12-29 — BT-1: DDD aprobado y tarea cerrada.
3. 2026-12-29 — BT-1: borrador 2 del DDD e investigación de reutilización.
4. 2026-12-29 — BT-1: respuestas a Q-1…Q-10 como decisiones, y licencias.
5. 2026-12-29 — BT-1: borrador 1 del DDD, investigación de métodos y preguntas Q-1 a Q-10.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
