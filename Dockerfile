FROM python:3.11-slim

WORKDIR /app

# Install system dependencies 
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install uv -i https://pypi.tuna.tsinghua.edu.cn/simple

RUN uv pip install --system --no-cache-dir torch \
    --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .

RUN uv pip install --system --no-cache-dir  \
    -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

COPY src ./src
COPY main.py config.py ./

ENV PYTHONPATH=/app:/app/src

RUN mkdir -p assets/uploads

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]