# Система обліку студентів

**Об’єднаний проєкт лабораторних робіт №1–10 з курсу «Професійний Python»**  
**Варіант №1 — «Система обліку студентів»**  
Руссу Анастасія Сергіївна, група ФЕП-32  
Викладач: Свелеба С. А.

## Про проєкт

У цьому репозиторії зібрано результати десяти лабораторних робіт з курсу «Професійний Python». За основу я взяла проєкт із першої лабораторної — систему обліку студентів — і поступово доповнювала його можливостями, які розглядалися в наступних роботах. Тому зараз це одна програма з кількома пов’язаними частинами, а не набір окремих лабораторних проєктів.

У системі зберігаються ім’я, прізвище, група та середній бал студента. Реалізовано додавання й перегляд записів, пошук за ID або прізвищем, фільтрацію за групою, визначення студента з найвищим балом, обчислення середнього бала групи, редагування даних, переведення студента до іншої групи та видалення записів. Для постійного зберігання даних використовується SQLite.

Під час виконання наступних лабораторних до початкової системи було додано потоковий імпорт CSV, перевірку даних, режими strict і tolerant, експорт у JSON, налаштування через YAML, автоматизовані тести, REST API, асинхронні HTTP-запити, профілювання та оптимізацію обчислень. Також у проєкті використано NumPy, багатопотокове й багатопроцесне виконання, кешування, Docker і GitHub Actions.

## Як об’єднано лабораторні роботи

У таблиці коротко показано, які теми кожної лабораторної роботи реалізовано в загальному проєкті.

| Лабораторна | Що додано до проєкту |
|---|---|
| №1 | Початкова система `student_manager`: модель Student, консольне меню, основні операції, структура `src` і робота з Git |
| №2 | `processing.collections`: list, dict, set, Counter, defaultdict, пошук, фільтрація, групування, агрегація, closure і decorator |
| №3 | `processing.iterators` та `processing.pipeline`: ітератори, генератори, lazy CSV pipeline, пакетна обробка й порівняння eager/lazy підходів |
| №4 | `domain`: Grade, GroupValue, AcademicRecord, StudentEntity, Protocol, Generic repository, ABC reports, TypedDict і dependency injection |
| №5 | `import_export`: потокове читання CSV, валідація, strict/tolerant режими, YAML, logging, JSON та atomic export |
| №6 | `tests`: unit-, integration- та API-тести, fixtures, parametrization, Mock, MagicMock, AsyncMock і coverage |
| №7 | `models.py`, `repositories.py`, `services.py`, `migrations`: SQLite, SQLAlchemy, DB-API, CRUD, транзакції та Alembic |
| №8 | `api.py` та `external_api.py`: FastAPI, Pydantic, REST endpoints, HTTPX, asyncio, Task, gather, Semaphore, timeout і retry |
| №9 | `analytics.py`, `performance`, `benchmarks`: NumPy, профілювання, потоки, процеси, Lock, I/O та кешування |
| №10 | `pyproject.toml`, Docker, environment variables, GitHub Actions, packaging і документація |

## Архітектура

Основні частини програми взаємодіють між собою за такою схемою:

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

Для файлової обробки та експериментів використовується спільний immutable `StudentRecord`. У шарі зберігання `Student` і `Group` представлені SQLAlchemy entities. У пакеті `domain` також є `StudentEntity` та value objects, за допомогою яких реалізовано й продемонстровано принципи ООП і dependency inversion. Це окрема domain-модель, а не дубль CSV- чи ORM-реалізації.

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
├── benchmarks/              # експерименти з продуктивністю
├── data/                    # sample.csv, import_students.csv, students.csv
├── config.yaml              # YAML-налаштування імпорту
├── report/Lab_01 ... Lab_10 # звіти до лабораторних робіт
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

## Середовище та встановлення

Для роботи з проєктом використовувався Python 3.11. Локальне середовище — Windows 10/11 і PowerShell. Для контейнеризації потрібен Docker Desktop, а для перевірки CI/CD — репозиторій на GitHub.

Встановлення виконувалося з кореневої папки проєкту, у якій розташований `pyproject.toml`:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Якщо команда `py -3.11` не знаходить інтерпретатор, замість неї можна вказати повний шлях до встановленого `python.exe`. Віртуальне середовище не обов’язково активувати окремо, оскільки в командах використовується Python безпосередньо з `.venv`.

## Запуск системи

Для запуску консольної версії з постійним збереженням даних у SQLite використовується команда:

```powershell
.\.venv\Scripts\python.exe -m student_manager.main
```

REST API запускається через Uvicorn:

```powershell
.\.venv\Scripts\python.exe -m uvicorn student_manager.api:app --reload
```

Після запуску API доступні такі адреси:

- API: `http://127.0.0.1:8000`;
- Swagger UI: `http://127.0.0.1:8000/docs`;
- ReDoc: `http://127.0.0.1:8000/redoc`;
- health check: `http://127.0.0.1:8000/health`.

## База даних і міграції

Для зберігання даних за замовчуванням використовується `sqlite:///./data/students.db`. Структура бази даних керується за допомогою Alembic. Застосування наявних міграцій виконується командою:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Для відкату останньої міграції використовується:

```powershell
.\.venv\Scripts\python.exe -m alembic downgrade -1
```

У базі даних створено пов’язані таблиці `groups` та `students` зі зв’язком one-to-many. Поле `email` додається окремою міграцією. Видалення групи, у якій ще є студенти, не допускається. Масове переведення студентів до іншої групи виконується в межах однієї транзакції; якщо під час операції виникає помилка, зміни відкочуються.

## Імпорт та експорт CSV → JSON

Параметри імпорту задаються у файлі `config.yaml`. У ньому вказуються вхідний і вихідний файли, мінімальний середній бал, спосіб обробки некоректних записів і налаштування logging. Шляхи у конфігурації задаються відносно самого YAML-файла.

Запуск імпорту:

```powershell
.\.venv\Scripts\python.exe -m student_manager.import_export.cli --config config.yaml
```

Під час імпорту передбачено два режими:

- `skip_invalid: true` — tolerant mode: некоректні записи потрапляють до журналу та пропускаються;
- `skip_invalid: false` — strict mode: імпорт зупиняється на першому некоректному записі.

JSON спочатку записується у тимчасовий файл. Основний файл результату замінюється лише після успішного завершення експорту. Функція `import_csv_to_database` використовує той самий reader і validator для транзакційного додавання перевірених записів до спільної SQLite-бази.

У CSV-файлі очікуються поля `student_id,first_name,last_name,group,average_grade`. ID має бути додатним, текстові поля — непорожніми, а середній бал — скінченним числом у межах 0–100.

## ООП та типізація

Для демонстрації dependency injection, Protocol, композиції та наслідування в проєкті є окремий експериментальний модуль. Його запуск:

```powershell
.\.venv\Scripts\python.exe -m student_manager.domain.experiments
```

Також додано приклади перевірки типів за допомогою mypy — з навмисно некоректним і виправленим фрагментами коду:

```powershell
.\.venv\Scripts\python.exe -m student_manager.domain.type_experiment
```

Для цих перевірок мають бути встановлені dev-залежності.

## Тестування

Для перевірки окремих модулів, взаємодії між ними та API використовується pytest. Повний запуск тестів:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Для формування statement і branch coverage:

```powershell
.\.venv\Scripts\python.exe -m pytest --cov=student_manager --cov-branch --cov-report=term-missing --cov-report=html
```

HTML-звіт створюється у `htmlcov/index.html`. У тестах використовуються ізольовані тимчасові бази даних, `tmp_path`, `monkeypatch`, параметризація, `pytest.raises`, `pytest.approx`, `Mock`, `MagicMock` та `AsyncMock`.

## Профілювання й оптимізація

Для запуску скороченого експерименту використовується:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.benchmark --small
```

Повний набір вимірювань запускається командою:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.benchmark --repeats 5
```

Під час експериментів порівнюються звичайна реалізація на Python і NumPy, різна кількість workers для `ThreadPoolExecutor` та `ProcessPoolExecutor`, послідовна й конкурентна обробка файлів, eager/lazy підходи та використання пам’яті. Окремо перевіряються кешування статистики груп, синхронізація через Lock, а також інструменти `timeit`, `cProfile` і `tracemalloc`. Для вимірювань використовуються набори від 100 000 студентів. Час виконання може відрізнятися залежно від процесора, операційної системи та версій Python і NumPy.

## Створення Python-пакета

Для перевірки пакування проєкту створюються wheel і sdist:

```powershell
.\.venv\Scripts\python.exe -m build
```

Зібрані файли з’являються в каталозі `dist/`. Встановлення wheel у чисте віртуальне середовище перевіряється такими командами:

```powershell
py -3.11 -m venv .venv-wheel-check
.\.venv-wheel-check\Scripts\python.exe -m pip install dist\student_manager-1.0.0-py3-none-any.whl
.\.venv-wheel-check\Scripts\python.exe -c "import student_manager; print(student_manager.__version__)"
```

## Docker

Для контейнерної перевірки використовується Docker Desktop. Збірка та запуск контейнера виконуються з кореневої папки проєкту:

```powershell
docker compose build
docker compose up -d
docker compose ps
```

Після запуску доступні `http://127.0.0.1:8000/health` та `http://127.0.0.1:8000/docs`. Для збереження SQLite-файлу між запусками контейнера налаштовано named volume `student_data`. Зупинка контейнера:

```powershell
docker compose down
```

## GitHub Actions

Для автоматичної перевірки проєкту додано workflow `.github/workflows/ci.yml`. Він запускається після `push` і `pull_request` та виконує такі кроки:

1. встановлення пакета й dev-залежностей;
2. Ruff lint і format check;
3. перевірку типів через mypy;
4. запуск pytest із branch coverage;
5. збирання wheel і sdist;
6. побудову Docker image.

Результат виконання workflow відображається у вкладці **Actions** репозиторію GitHub.

## Звіти та методичні матеріали

У каталозі `report/` зібрано звіти до лабораторних робіт №1–10, а в `methodics/` — відповідні PDF-методички. Під час об’єднання програмного коду оригінальні документи не перероблялися.

## Репозиторій GitHub

Для всіх лабораторних робіт використовується один спільний репозиторій — `Professional_Python_Student_Manager`. Така назва відображає те, що в ньому зібрано результати послідовної розробки однієї системи обліку студентів.

Локальний Git-репозиторій пов’язано з віддаленим репозиторієм GitHub за адресою:

`https://github.com/RussuAn/Professional_Python_Student_Manager.git`

Для налаштування remote та надсилання комітів використовуються команди:

```powershell
git remote add origin https://github.com/RussuAn/Professional_Python_Student_Manager.git
git push -u origin main
```

Якщо `origin` уже додано, повторно виконувати `git remote add` не потрібно. Для наступного надсилання змін достатньо команди:

```powershell
git push
```
