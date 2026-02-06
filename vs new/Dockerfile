FROM python:3.11-slim

# Install ffmpeg for mp3/m4a/aac decoding
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Ignore any global pip config (avoids unexpected hash enforcement)
ENV PIP_CONFIG_FILE=/dev/null

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --index-url https://pypi.org/simple \
  --extra-index-url https://download.pytorch.org/whl/cpu \
  -r requirements.txt

# Copy project
COPY . .

# Expose API port
EXPOSE 8000

# Start server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
