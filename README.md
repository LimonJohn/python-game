# Roguelike in Python with curses

[Русская версия](README.ru.md)

Console roguelike with layered architecture: domain, presentation and datalayer.

## Overview

- Procedural level generation and fog of war.
- Enemies with AI and pathfinding.
- Combat, items, inventory and level progression.
- Save/load and high-score records.
- Smoke tests.

## Results

- Domain, presentation and datalayer are separated.
- Level generation uses a spanning tree and L-corridors.
- Enemies use BFS pathfinding.
- Save/load and record storage are implemented.

## Repository layout

```text
.
├── LICENSE
├── NOTICE
├── pyproject.toml
├── requirements.txt
└── src
    ├── datalayer
    ├── domain
    ├── presentation
    ├── tests
    └── docs
```

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python src/main.py
pytest src/tests/ -v
```

## Limitations

- Uses `curses`; a terminal is required.
- Lab team project, not production game.
- Original team assignment materials are not included.

## Documentation

[`src/docs/README.md`](src/docs/README.md).

## License

MIT for the original game code. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
