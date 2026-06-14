FROM python:3.10.12-slim

# Устанавливаем рабочую директорию в контейнере
WORKDIR /opt/tic-app

# Копируем requirements.txt для установки зависимостей
COPY requirements.txt .

# Устанавливаем зависимости из requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Запускаем приложение
CMD ["python", "wait-for-db.py"]