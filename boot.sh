#!/bin/bash
# this script is used to boot a Docker container

# 1. Run migrations
flask db upgrade

# 2. If migrations failed, exit
if [ $? -eq 0 ]; then
    echo "Migrations successful."
else
    echo "Migrations failed."
    exit 1
fi

# 3. Run the app (exec replaces the shell process)
exec gunicorn -b :5000 --access-logfile - --error-logfile - moj:app
# or, if you’re not using gunicorn yet:
# exec flask run --host=0.0.0.0