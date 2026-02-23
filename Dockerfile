FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy package, web UI, and config
COPY robotic_hand_controller/ ./robotic_hand_controller/
COPY web_ui/ ./web_ui/
COPY config.json .
COPY setup.py .

# Install package
RUN pip install -e .

# Expose web UI port
EXPOSE 5000

# Default: run web UI
WORKDIR /app
CMD ["python", "web_ui/app.py"]
