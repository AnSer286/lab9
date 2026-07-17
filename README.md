# Лабораторная работа № 9 — Мультиязычное программирование (Python + Go + Rust)

- **Студент:** Сергейчева Анастасия Сергеевна
- **Группа:** 221331
- **Вариант:** 4
- **Сложность:** средняя

## Выполненные задания

Задания взяты по таблице индивидуальных вариантов (строка варианта 4), столбцы
средней сложности. Повышенная сложность не выполнялась.

| Слот           | № задания | Язык | Что сделано |
|----------------|-----------|------|-------------|
| Средн.1        | 4         | Go   | Передача данных Python → Go через JSON (stdin/stdout), вызов из Python через `subprocess` |
| Средн.2        | 1         | Go   | Простой HTTP-сервер на Go с одним эндпоинтом `POST /compute` |
| Средн.3 (Rust) | 9         | Rust | Сравнение скорости Rust-функции (PyO3) и аналога на чистом Python |

## Структура

```
mitp/lab9/
├── go/                     # один Go-модуль (lab9go), два бинаря
│   ├── go.mod
│   ├── jsoncalc/           # задание 4: JSON stdin → расчёт → JSON stdout
│   └── httpserver/         # задание 1: HTTP-сервер, POST /compute
├── rustlib/                # задание 9: PyO3-крейт fastcalc
│   ├── Cargo.toml
│   ├── pyproject.toml      # build-backend = maturin
│   └── src/lib.rs
├── python/
│   ├── caller.py           # вызов Go-бинаря jsoncalc через subprocess
│   ├── http_client.py      # HTTP-клиент к Go-серверу (stdlib urllib)
│   └── benchmark.py        # бенчмарк Rust vs Python
├── tests/                  # pytest: conftest + по тесту на задание
├── bin/                    # собранные бинари (git-ignored)
└── .gitignore
```

## Требования

- Go 1.26+
- Rust 1.94+ (cargo) и [maturin](https://www.maturin.rs/) 1.7+
- Python 3.9+ (проверено на 3.14), `pytest`

## Сборка и запуск

Ниже команды для Windows PowerShell / Git Bash. На Linux/macOS у бинарей нет
суффикса `.exe` — Python-код определяет его сам через `platform.system()`.

### Задание 4 — Go JSON (stdin/stdout)

```bash
cd go
go build -o ../bin/jsoncalc ./jsoncalc      # на Windows: ../bin/jsoncalc.exe
echo '{"numbers":[1,2,3,4,5]}' | ../bin/jsoncalc
# -> {"count":5,"sum":15,"sum_squares":55,"min":1,"max":5,"mean":3}
python ../python/caller.py
```

### Задание 1 — Go HTTP-сервер

```bash
cd go
go build -o ../bin/httpserver ./httpserver
ADDR=127.0.0.1:8080 ../bin/httpserver &
curl -s -X POST http://127.0.0.1:8080/compute -d '{"numbers":[1,2,3,4]}'
# -> {"count":4,"sum":10,"min":1,"max":4,"mean":2.5}
```

### Задание 9 — Rust (PyO3) + бенчмарк

```bash
cd rustlib
cargo test                                   # Rust unit-тесты
maturin build --release                      # собрать wheel
python -m pip install --force-reinstall --no-index \
    --find-links target/wheels fastcalc      # установить в текущий Python
python ../python/benchmark.py
```

Пример вывода бенчмарка (Python 3.14, release-сборка Rust):

```
function               arg    rust (s)   python (s)   speedup
-------------------------------------------------------------
sum_of_squares     5000000      0.0033       0.2791     84.7x
count_primes        200000      0.0059       0.2364     40.0x
```

Как альтернатива установке wheel — `maturin develop` внутри виртуального
окружения (`python -m venv .venv`).

## Тесты

```bash
# Go (оба пакета)
cd go && go test ./...

# Rust
cd rustlib && cargo test

# Python (нужны: go в PATH для сборки бинарей заданий 4/1 и установленный
# модуль fastcalc для задания 9)
python -m pytest tests/ -v
```

Итог: Go — 2 пакета `ok`; Rust — 4 unit-теста; Python — 35 тестов.
Тесты заданий 4 и 1 собирают и вызывают **реальные** Go-бинарь/HTTP-сервер;
тесты задания 9 вызывают **реальный** Rust-модуль и сверяют результат с
эталоном на чистом Python. Если `fastcalc` не собран, тесты задания 9
пропускаются (`importorskip`) с пояснением, а не падают.
