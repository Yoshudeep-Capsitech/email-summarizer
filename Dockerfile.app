FROM python:3.10-slim

WORKDIR /app

# Install Tesseract and dependencies
RUN apt-get update && \
    apt-get install -y tesseract-ocr libgl1 git && \
    rm -rf /var/lib/apt/lists/*

COPY . .

RUN pip install --upgrade pip
RUN pip install -r requirements.txt

EXPOSE 5000

CMD ["python", "main.py"]
