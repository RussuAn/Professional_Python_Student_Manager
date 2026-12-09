# Система обліку студентів

**Єдиний проєкт лабораторних робіт №1–10 з курсу «Професійний Python»**  
**Варіант №1 — «Система обліку студентів»**  
Руссу Анастасія Сергіївна, група ФЕП-32  
Викладач: Свелеба С. А.

## Про проєкт

Це одна система обліку студентів, яка послідовно розвивається протягом десяти лабораторних робіт. Кожна наступна робота додає новий шар до початкової предметної області, а не створює окрему програму.

Система зберігає ім’я, прізвище, групу та середній бал студента. Підтримуються додавання, перегляд, пошук за ID і прізвищем, фільтрація за групою, визначення найкращого студента, обчислення середнього бала групи, редагування, переведення між групами та видалення. Дані зберігаються у SQLite.

Додаткові можливості: потоковий імпорт CSV, валідація зовнішніх записів, strict/tolerant режими, атомарний JSON-експорт, YAML-конфігурація, автоматизовані тести, REST API, асинхронні HTTP-запити, профілювання, NumPy, багатопотокове та багатопроцесне виконання, кешування, пакування Python-пакета, Docker і GitHub Actions.

## Як лабораторні об’єднані в один проєкт

| Лабораторна | Реалізація в спільному проєкті |
|---|---|
| №1 | `student_manager`: початкова модель Student, консольне меню, базові операції, src-layout і Git |
| №2 | `processing.collections`: list, dict, set, Counter, defaultdict, пошук, фільтрація, групування, агрегація, closure і decorator |
| №3 | `processing.iterators` та `processing.pipeline`: ітератори, генератори, lazy CSV pipeline, пакетна обробка й eager/lazy порівняння |
| №4 | `domain`: Grade, GroupValue, AcademicRecord, StudentEntity, Protocol, Generic repository, ABC reports, TypedDict і dependency injection |
| №5 | `import_export`: потокове читання CSV, валідація, strict/tolerant, YAML, logging, JSON та atomic export |
| №6 | `tests`: unit/integration/API перевірки, fixtures, parametrization, Mock, MagicMock, AsyncMock і coverage |
| №7 | `models.py`, `repositories.py`, `services.py`, `migrations`: SQLite, SQLAlchemy, DB-API, CRUD, транзакції та Alembic |
| №8 | `api.py` та `external_api.py`: FastAPI, Pydantic, REST endpoints, HTTPX, asyncio, Task, gather, Semaphore, timeout і retry |
| №9 | `analytics.py`, `performance`, `benchmarks`: NumPy, профілювання, потоки, процеси, Lock, I/O та кешування |
| №10 | `pyproject.toml`, Docker, environment variables, GitHub Actions, packaging і документація |

## Архітектура

```text
HTTP client / Console CLI / CSV import
                 |
                 v
       API / Application services
                 |
        +--------+---------+
        |                  |
        v                  v
   Repositories       Import pipeline
        |             CSV -> validation
        v             -> StudentRecord
   SQLAlchemy         -> JSON export
        |
        v
     SQLite

Analytics / NumPy / Cache / Profiling / Executors
```

У файловому конвеєрі та експериментах використовується спільний immutable `StudentRecord`. У шарі зберігання `Student` і `Group` є SQLAlchemy entities. Domain-пакет містить `StudentEntity` та value objects для демонстрації ООП і dependency inversion; це окрема domain-модель, а не дубль CSV чи ORM-реалізації.

## Структура репозиторію

```text
Professional_Python_Student_Manager/
├── .github/workflows/ci.yml
├── src/student_manager/
│   ├── domain/              # ООП, value objects, Protocol, ABC, DI
│   ├── processing/          # структури даних, ітератори та lazy pipeline
│   ├── import_export/       # CSV, YAML, JSON, logging, exceptions
│   ├── performance/         # cache, parallel, profiling
│   ├── models.py            # SQLAlchemy Group і Student
│   ├── repositories.py      # GroupRepository і StudentRepository
│   ├── services.py          # бізнес-операції та транзакційне переведення
│   ├── schemas.py           # Pydantic-схеми API
│   ├── api.py               # FastAPI REST API
│   ├── external_api.py      # async HTTPX client
│   ├── analytics.py         # Python/NumPy статистика
│   └── main.py              # консольна точка входу
├── tests/
│   ├── unit/
│   ├── integration/
│   └── api/
├── migrations/              # Alembic migrations
├── benchmarks/              # відтворювані експерименти
├── data/                    # sample.csv, import_students.csv, students.csv
├── config.yaml              # YAML налаштування імпорту
├── report/Lab_01 ... Lab_10 # звіти попередніх робіт
├── methodics/Lab_01 ... Lab_10.pdf
├── evidence/                # збережені результати експериментів
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.example
├── alembic.ini
├── pyproject.toml
└── README.md
```

## Вимоги

- Python 3.11 або новіший;
- Git;
- Windows 10/11 із PowerShell для локального запуску;
- Docker Desktop — для контейнерної перевірки;
- обліковий запис GitHub — для перевірки GitHub Actions.

## Встановлення у Windows PowerShell

Відкрий PowerShell у кореневій папці, де розташований `pyproject.toml`.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Якщо `py -3.11` не знаходить інтерпретатор, можна використати повний шлях до встановленого `python.exe`. Активація середовища необов’язкова: команди вище запускають Python безпосередньо з `.venv`.

## Запуск системи

Інтерактивне консольне меню з постійним зберіганням у SQLite:

```powershell
.\.venv\Scripts\python.exe -m student_manager.main
```

REST API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn student_manager.api:app --reload
```

Після запуску відкрий:

- API: `http://127.0.0.1:8000`;
- Swagger UI: `http://127.0.0.1:8000/docs`;
- ReDoc: `http://127.0.0.1:8000/redoc`;
- health check: `http://127.0.0.1:8000/health`.

## База даних і міграції

За замовчуванням використовується `sqlite:///./data/students.db`. Створення схеми через Alembic:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Відкат останньої міграції:

```powershell
.\.venv\Scripts\python.exe -m alembic downgrade -1
```

У БД є пов’язані таблиці `groups` та `students` (one-to-many). Поле `email` додається другою міграцією. Для групи не дозволено видалення, якщо в ній залишилися студенти. Масове переведення студентів виконується однією транзакцією з rollback у разі помилки.

## Імпорт та експорт CSV → JSON

YAML-файл `config.yaml` визначає input/output, мінімальний середній бал, політику пропуску некоректних записів та logging. Шляхи у конфігурації задаються відносно самого YAML-файла.

```powershell
.\.venv\Scripts\python.exe -m student_manager.import_export.cli --config config.yaml
```

- `skip_invalid: true` — tolerant mode: некоректні записи реєструються в журналі та пропускаються;
- `skip_invalid: false` — strict mode: імпорт переривається на першому некоректному записі;
- JSON записується у тимчасовий файл і замінює попередній output лише після успішного завершення.
- Функція `import_csv_to_database` використовує той самий reader і validator для транзакційного імпорту перевірених записів у спільну SQLite-БД.

У CSV очікуються поля `student_id,first_name,last_name,group,average_grade`. Бал має бути скінченним числом у межах 0–100, ID — додатним, текстові поля — непорожніми.

## ООП- та типізаційні експерименти

Демонстрація dependency injection, Protocol, композиції й наслідування:

```powershell
.\.venv\Scripts\python.exe -m student_manager.domain.experiments
```

Перевірка навмисно некоректного й виправленого фрагментів через mypy (потрібно встановити dev-залежності):

```powershell
.\.venv\Scripts\python.exe -m student_manager.domain.type_experiment
```

## Тестування

Повний набір тестів:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Statement і branch coverage:

```powershell
.\.venv\Scripts\python.exe -m pytest --cov=student_manager --cov-branch --cov-report=term-missing --cov-report=html
```

HTML-звіт з’явиться у `htmlcov/index.html`. Тести використовують ізольовані тимчасові бази, `tmp_path`, `monkeypatch`, параметризацію, `pytest.raises`, `pytest.approx`, `Mock`, `MagicMock` та `AsyncMock`.

## Профілювання й оптимізація

Коротка перевірка:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.benchmark --small
```

Повний експеримент:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.benchmark --repeats 5
```

Сценарій порівнює Python baseline і NumPy, 1/2/4 workers для ThreadPoolExecutor та ProcessPoolExecutor, послідовну й конкурентну обробку файлів, eager/lazy обробку та використання пам’яті, кеш статистики групи, Lock, timeit, cProfile і tracemalloc. Набори даних включають 100 000 і більше студентів. Часові результати залежать від CPU, ОС і версій Python та NumPy.

## Packaging

Створення wheel і sdist:

```powershell
.\.venv\Scripts\python.exe -m build
```

Результати будуть у `dist/`. Перевірка встановлення wheel у чистому середовищі:

```powershell
py -3.11 -m venv .venv-wheel-check
.\.venv-wheel-check\Scripts\python.exe -m pip install dist\student_manager-1.0.0-py3-none-any.whl
.\.venv-wheel-check\Scripts\python.exe -c "import student_manager; print(student_manager.__version__)"
```

## Docker Desktop для Windows

З кореня проєкту:

```powershell
docker compose build
docker compose up -d
docker compose ps
```

Перевір `http://127.0.0.1:8000/health` та `http://127.0.0.1:8000/docs`. Дані SQLite зберігаються у named volume `student_data`. Зупинити контейнер:

```powershell
docker compose down
```

## GitHub Actions

Workflow `.github/workflows/ci.yml` запускається після `push` і `pull_request` та виконує:

1. встановлення пакета й dev-залежностей;
2. Ruff lint і format check;
3. mypy;
4. pytest із branch coverage;
5. build wheel/sdist;
6. Docker image build.

Реальний статус workflow перевіряється у вкладці **Actions** після push до GitHub.

## Звіти та методички

У `report/` збережено надані звіти лабораторних робіт №1–10. У `methodics/` зібрано відповідні PDF-методички. Оригінальні документи не перероблялися під час об’єднання коду.

## Репозиторій GitHub

Рекомендована назва одного спільного репозиторію: `Professional_Python_Student_Manager`.

Після створення порожнього репозиторію на GitHub додай remote і виконай push:

```powershell
git remote add origin https://github.com/RussuAn/Professional_Python_Student_Manager.git
git push -u origin main
```
