<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/bt-4-experimento`, que sale de `version/0.1.0` y vuelve a ella por PR |
| **Fase / tarea** | `0.1` «Primera ronda»: BT-4, sin empezar |
| **Último punto estable** | `0.0` «Diseño» en `main` (PR 5) y `version/0.1.0` abierta desde ahí |
| **Siguiente paso** | BT-4: arrancar Playwright MCP en un contenedor `podman` sin red en SteamOS, manejarlo desde fuera con `claude -p` y medir sus tokens (DDD §5, D-4, D-13 y D-14). Si no sirve, probar agent-browser y cambiar D-14 |
| **Check** | `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`: verde |

## Para la próxima publicación

`version/0.1.0`: nada todavía.

## Hecho (5 últimas)

1. 2026-12-29 — `0.0` «Diseño» llevada a `main` con la confirmación de la persona (PR 5).
2. 2026-12-29 — Retro del cierre de la `0.0` aprobada y aplicada; Petición `P-v7chng` al workflow.
3. 2026-12-29 — BT-3: alta en `gvsd` como `gvbt` y aviso a los dos primeros productos.
4. 2026-12-29 — BT-2: versiones repartidas en tareas, mejora continua y escenarios aprobados (D-21 a D-23), y PR 1 fusionado en `version/0.0.0`.
5. 2026-12-29 — BT-1: DDD aprobado y tarea cerrada.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
