# 1. Use the official lightweight Python image
FROM python:3.10-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Install system dependencies required by FAISS and Transformers
RUN apt-get update && apt-get install -y \
    build-essential \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# 4. Copy the requirements file first to leverage Docker cache
COPY requirements.txt .

# 5. Install the lightweight CPU-only PyTorch using extra-index-url
RUN pip install --no-cache-dir torch --extra-index-url https://download.pytorch.org/whl/cpu

# 6. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir "numpy<2.0" httpx==0.27.0

# 7. Copy the rest of the application code
COPY . .

# 8. Expose the port FastAPI runs on
EXPOSE 8000

# 9. Command to run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]