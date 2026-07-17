# PROMPT_LOG — ЛР № 9, вариант 4 (средняя сложность)

Лог работы с ИИ-ассистентом (Claude Code) при выполнении лабораторной.
Даты: 2026-07-17 … 2026-07-18. Вербатим-текст промптов студента отмечен `<...>`.

**Окружение:** Windows 11, Go 1.26.1, rustc/cargo 1.94.0, maturin 1.13.1,
Python 3.14.0, pytest 9.0.3, pyo3 0.29.0.

**Выбор заданий:** по таблице индивидуальных вариантов (строка 4), столбцы
средней сложности: Средн.1 = задание 4 (Go), Средн.2 = задание 1 (Go),
Средн.3 = задание 9 (Rust). Повышенная сложность не выполнялась.

---

## Инициализация

| Инструмент | Промпт | Результат | Правки вручную | Время |
|-----------|--------|-----------|----------------|-------|
| Bash | `<выбор лабы 9, корень mitp/lab9>` | Прочитан PDF лабы (pdfplumber), извлечена таблица вариантов, подтверждён вариант 4 = задания 4/1/9 | — | 2026-07-17 |
| Write + Bash | Создать `.gitignore` первым, `git init`, коммит | `.gitignore` из шаблона, `git init`, коммит `chore: add gitignore` | — | 2026-07-17 |

---

## Задание 4 (Go) — Python → Go через JSON (stdin/stdout)

| Инструмент | Промпт | Результат | Правки вручную | Время |
|-----------|--------|-----------|----------------|-------|
| Write | `<...>` (реализовать задание) | `go/jsoncalc/compute.go` (чистая `Compute`), `main.go` (`run(io.Reader, io.Writer)`), `python/caller.py` (subprocess, кроссплатформенный `.exe`) | Сигнатуру `run` заменил с `*os.File` на `io.Reader/io.Writer` для тестируемости | 2026-07-17 |
| Write | Тесты | `compute_test.go` (table-driven, `t.Run`), `tests/test_task_a.py` (реальный вызов бинаря) | — | 2026-07-17 |
| Bash | `go mod init lab9go`, `go vet`, `go test`, `pytest` | Go `ok`, pytest 6/6 | — | 2026-07-17 |

**Коммиты:** `feat: add task 4 (variant 4)`, `test: add tests for task 4`.

### Аудит задания 4
- Тесты зелёные: `go test ./...` ok, pytest 6/6.
- Ошибки Go: все проверены (`main → run → Compute`, `os.Exit(1)`, обёртки `%w`).
- `bare except`: нет; `assert` вне `try`; исключения конкретные (`RuntimeError`,
  `FileNotFoundError`).
- Реальность вызова: Go-бинарь вызывается через `subprocess.run`, не имитация.
- Кроссплатформенность: суффикс через `platform.system()`, без хардкода.
- Краевые случаи: пустой/`nil` ввод → `ErrEmpty`; битый JSON; неверный тип;
  негативы; один элемент; round-trip против ручного вызова; отсутствие бинаря;
  таймаут (`timeout=10`).
- Ресурсы: `subprocess.run` сам ждёт и закрывает пайпы.
- **Багов не найдено**, fix-коммит не потребовался.

---

## Задание 1 (Go) — HTTP-сервер с одним эндпоинтом

| Инструмент | Промпт | Результат | Правки вручную | Время |
|-----------|--------|-----------|----------------|-------|
| Write | `<...>` (реализовать задание) | `go/httpserver/server.go` (`POST /compute`, `computeStats`), `main.go` (graceful shutdown, `ReadHeaderTimeout`, `ADDR`), `python/http_client.py` (urllib) | — | 2026-07-17 |
| Write + Edit | Тесты | `server_test.go` (`httptest`, table-driven), `tests/test_task_b.py` (реальный сервер на свободном порту), фикстуры в `conftest.py` | Убрал импорт в конце файла теста; `os` вынесен наверх conftest вместо костыля | 2026-07-17 |
| Bash | `go vet`, `go test`, `pytest` | Go `ok`, pytest 10/10 | — | 2026-07-17 |

**Коммиты:** `feat: add task 1 (variant 4)`, `test: add tests for task 1`.

### Аудит задания 1
- Тесты зелёные: `go test ./...` ok, pytest 10/10 (реальный HTTP).
- Ошибки Go: `net.Listen`, `srv.Serve` (через буфер-канал — без утечки
  горутины), `Shutdown`, `Decode`, `Encode` (в лог), `log.Fatalf`.
- Методы/статусы: не-POST → 405; битый JSON/неверный тип/пустой список → 400.
- Graceful shutdown по SIGINT/SIGTERM; `ReadHeaderTimeout` против slow-header.
- `bare except`: нет (только точечный `contextlib.suppress(TimeoutExpired)`).
- Реальность: сервер-подпроцесс + urllib, не имитация.
- Ресурсы: сервер всегда убивается в `finally` (+ `kill` fallback + `wait`);
  сокеты через `contextlib.closing`; env подпроцесса = `{**os.environ, ADDR}`
  (не сношу `SYSTEMROOT` на Windows).
- **Багов не найдено**, fix-коммит не потребовался.

---

## Задание 9 (Rust) — сравнение скорости Rust vs Python

| Инструмент | Промпт | Результат | Правки вручную | Время |
|-----------|--------|-----------|----------------|-------|
| Context7 MCP | Актуальные доки PyO3 (Bound API, abi3, crate-type, Python 3.14) | Подтверждён `crate-type=["cdylib","rlib"]`, схема maturin; актуальная версия pyo3 = 0.29.0 | — | 2026-07-18 |
| Write | `<...>` (реализовать задание) | `rustlib/src/lib.rs` (`fastcalc`, `_impl`-паттерн, `Bound<'_, PyModule>`, u128-аккумулятор), `Cargo.toml`, `pyproject.toml`; `python/benchmark.py` | Вместо abi3 использована нативная поддержка 3.14 в pyo3 0.29; `extension-module` вынесен в `[tool.maturin]`, чтобы `cargo test` линковал libpython | 2026-07-18 |
| Bash | `cargo test`, `maturin build`, `pip install`, `pytest`, `benchmark` | Rust 4/4; wheel `cp314`; pytest 21/21; бенчмарк: sum_of_squares 84.7x, count_primes 40.0x | — | 2026-07-18 |
| Write + Bash | Регрессия на краевые вводы | Тесты негатив/float → 25/25 | — | 2026-07-18 |

**Коммиты:** `feat: add task 9 (variant 4)`, `test: add tests for task 9`,
`test: cover negative and non-integer inputs (task 9)`.

### Аудит задания 9
- Тесты зелёные: `cargo test` 4/4; pytest 25/25; бенчмарк — Rust == Python по
  результату, ускорение 40–85×.
- PyO3 современный API: `fn fastcalc(m: &Bound<'_, PyModule>) -> PyResult<()>`
  (не устаревший `&PyModule`); `wrap_pyfunction!(f, m)`;
  `crate-type=["cdylib","rlib"]`; `edition = "2021"`; `_impl`-паттерн;
  Rust unit-тесты `#[cfg(test)] mod tests`.
- Реальность: Rust собран в wheel и импортируется как `fastcalc`; бенчмарк
  вызывает реальный Rust, не имитацию на Python.
- Переполнение: аккумулятор `u128` → результат совпадает с bigint Python даже
  на больших `n` (тест `test_large_input_no_overflow`). Это осознанно заложено,
  чтобы избежать тихого wrap в release-сборке Rust.
- Краевые случаи: `n=0`, `limit<2`, негатив (`OverflowError`), float
  (`TypeError`) — покрыты (пробел покрытия найден на аудите, добавлены тесты).
- Ресурсы: файлы/сокеты не используются.
- **Кода-бага не найдено**; на аудите найден **пробел в тестовом покрытии**
  (краевые вводы) → добавлены регрессионные тесты.

---

## Итоги

- Все три задания варианта 4 (средняя сложность) выполнены и покрыты тестами.
- Финальный прогон: Go — 2 пакета `ok`; Rust — 4 unit-теста; Python — 35 тестов.
- Аудит проведён после каждого задания; критических багов не выявлено, один
  пробел покрытия закрыт регрессионными тестами.
- Коммиты атомарные (Conventional Commits), образы/бинари/`target`/`.venv` в git
  не попадают.
