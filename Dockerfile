FROM python:3.13-slim

WORKDIR /app

# Install timezone data
RUN apt-get update && apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency list
COPY requirements.txt .

# Install CPU-only PyTorch
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# Install project dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install sentence-transformers
RUN pip install --no-cache-dir sentence-transformers

# Copy project files
COPY . .

# Start DailyPulse AI scheduler
CMD ["python", "main.py"]