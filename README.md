# galivelop-beta-tester

Probador de productos: agentes que los usan como lo haría una persona. El diseño está en [`docs/ddd.md`](docs/ddd.md).

## Usar

- Desde el repo: `PYTHONPATH=src python3 -m gvbt config`
- Instalado: `uv tool install .` y después `gvbt config`

Requiere Python 3.10 o posterior. `gvbt --help` lista las órdenes; `--lang es|en` elige el idioma y `--json` la salida.

## Configuración

Vive en `config.json`, dentro de `$GVBT_HOME`; si no está definida, de `$XDG_DATA_HOME/gvbt` o `~/.local/share/gvbt`.
Todas las claves son opcionales; una clave desconocida o un valor no válido es un error.

| Clave | Por defecto | Qué es |
| --- | --- | --- |
| `language` | `null` | `es`, `en` o `null` (lo decide el entorno) |
| `round_sessions` | `10` | sesiones como mucho por ronda |
| `session_minutes` | `30` | minutos como mucho por sesión |
| `tester_model` | `"sonnet"` | modelo que prueba |
| `arbiter_model` | `"opus"` | modelo que arbitra |

## Tests

`PYTHONPATH=src python3 -B -W error -m unittest discover -s tests -t .` y `bash scripts/install-smoke.sh`.
