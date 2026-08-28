#!/bin/sh
# Seed database in background (non-blocking so uvicorn starts immediately)
python scripts/seed_data.py &

# Start the FastAPI server
exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
