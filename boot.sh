#!/bin/bash
# this script is used to boot a Docker container

echo "Starting boot.sh – running database migrations..."

# 1. Run migrations
flask db upgrade
STATUS=$?

# 2. If migrations failed, exit
if [ $STATUS -eq 0 ]; then
    echo "Migrations successful."
else
    echo "Migrations failed with status $STATUS."
    exit 1
fi

echo "Starting application server..."

# 3. Run the app (exec replaces the shell process)

# --- Extra Credit: use gunicorn instead of flask run ---
exec gunicorn -b :5000 --access-logfile - --error-logfile - moj:app
