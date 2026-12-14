# Roguelike на Python с curses

[English version](README.md)

Консольный roguelike со слоистой архитектурой: domain, presentation и datalayer.

## Обзор

- Процедурная генерация уровня и туман войны.
- Враги с AI и поиском пути.
- Бой, предметы, инвентарь и прогрессия.
- Сохранение/загрузка и таблица рекордов.
- Smoke-тесты.

## Результаты

- Domain, presentation и datalayer разделены.
- Генерация уровня через spanning tree и L-коридоры.
- Враги используют BFS-поиск пути.
- Сохранение/загрузка и хранение рекордов реализованы.

## Структура репозитория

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

## Быстрый старт

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python src/main.py
pytest src/tests/ -v
```

## Ограничения

- Использует `curses`; нужен терминал.
- Учебный командный проект, не продакшен-игра.
- Материалы командного задания не включены.

## Документация

[`src/docs/README.md`](src/docs/README.md).

## Лицензия

MIT для оригинального кода игры. См. [LICENSE](LICENSE) и [NOTICE](NOTICE).
