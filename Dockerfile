FROM python:3.10
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.lock ./
RUN pip3 install --no-cache-dir -r requirements.lock && pip3 check
COPY . .
CMD ["python3", "bot.py"]
