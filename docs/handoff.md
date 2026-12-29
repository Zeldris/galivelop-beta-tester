<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/bt-6-formatos`, que sale de `version/0.1.0` y vuelve a ella por PR |
| **Fase / tarea** | `0.1` «Primera ronda»: BT-6 en curso. Presupuesto de compactaciones: 1 |
| **Último punto estable** | BT-5 fusionada en `version/0.1.0` (PR 7). De BT-6, el contrato de los diez formatos en [formatos](formatos.md) |
| **Siguiente paso** | BT-6: `src/gvbt/formats.py` y sus tests, que cumplan [formatos](formatos.md); revisión, y PR a `version/0.1.0` |
| **Check** | `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`, `PYTHONPATH=src python3 -B -W error -m unittest discover -s tests -t .`: verde |

## Para la próxima publicación

`version/0.1.0`: experimento del conductor web (BT-4), decisiones D-24 y D-25, y el esqueleto de `gvbt` (BT-5).

## Hecho (5 últimas)

1. 2026-12-29 — BT-5: paquete y orden `gvbt`, revisados; la configuración vive en `~/.local/share/gvbt` o en `GVBT_HOME`, y una clave desconocida es un error.
2. 2026-12-29 — BT-4: Playwright MCP en una sala sin red, manejado por `claude -p`; gasto medido, y D-24 y D-25 en el DDD.
3. 2026-12-29 — `0.0` «Diseño» llevada a `main` con la confirmación de la persona (PR 5).
4. 2026-12-29 — Retro del cierre de la `0.0` aprobada y aplicada; Petición `P-v7chng` al workflow.
5. 2026-12-29 — BT-3: alta en `gvsd` como `gvbt` y aviso a los dos primeros productos.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/handoff.py preflight`, `PYTHONPATH=src python3 -B -W error -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
