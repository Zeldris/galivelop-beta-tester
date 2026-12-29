<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/bt-4-experimento`, que sale de `version/0.1.0` y vuelve a ella por PR |
| **Fase / tarea** | `0.1` «Primera ronda»: BT-4 hecha, con Q-11 y Q-12 respondidas y en el DDD (D-24 y D-25); en PR a `version/0.1.0` |
| **Último punto estable** | BT-4: Playwright MCP sirve y D-14 se queda ([experimento](records/experimento-conductor-web-2026-12-29.md)) |
| **Siguiente paso** | Fusionar el PR de BT-4 en `version/0.1.0` con el CI en verde. Después, BT-5 en `claude/bt-5-esqueleto`, que sale de `version/0.1.0` |
| **Check** | `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`: verde |

## Para la próxima publicación

`version/0.1.0`: experimento del conductor web (BT-4) y decisiones D-24 y D-25; sin código todavía.

## Hecho (5 últimas)

1. 2026-12-29 — BT-4: Playwright MCP en una sala sin red, manejado por `claude -p`; gasto medido, y D-24 y D-25 en el DDD.
2. 2026-12-29 — `0.0` «Diseño» llevada a `main` con la confirmación de la persona (PR 5).
3. 2026-12-29 — Retro del cierre de la `0.0` aprobada y aplicada; Petición `P-v7chng` al workflow.
4. 2026-12-29 — BT-3: alta en `gvsd` como `gvbt` y aviso a los dos primeros productos.
5. 2026-12-29 — BT-2: versiones repartidas en tareas, mejora continua y escenarios aprobados (D-21 a D-23), y PR 1 fusionado en `version/0.0.0`.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
