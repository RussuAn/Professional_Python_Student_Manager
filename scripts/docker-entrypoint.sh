#!/bin/sh
set -eu
python -m alembic upgrade head
exec uvicorn student_manager.api:app --host 0.0.0.0 --port 8000
