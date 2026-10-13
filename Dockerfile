FROM python:3.12-slim

WORKDIR /app

# نصب ابزارهای پایه سیستم‌عامل
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# کپی نیازمندی‌ها و نصب پکیج‌ها
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# کپی کدهای پروژه
COPY . .

# ایجاد دایرکتوری پایدار ذخیره‌سازی داده‌ها
RUN mkdir -p storage/dossiers

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
