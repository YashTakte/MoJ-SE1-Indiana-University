FROM python:3.10-slim

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app
COPY . .

# Copy boot script and make it executable
COPY boot.sh .
RUN chmod +x boot.sh

# Expose the port Gunicorn/Flask will listen on
EXPOSE 5000

# Use the entrypoint script to run migrations then start the app
CMD ["./boot.sh"]
