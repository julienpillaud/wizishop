default:
    just --list

env:
    pass-cli item view "pass://Dev/wizishop/note" | pass-cli inject --force --out-file .env

lint:
    uv run ruff check --fix || true
    uv run ruff format
    uv run ty check

tests *options="":
    uv run pytest {{ options }}
