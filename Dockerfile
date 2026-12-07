FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py rag.py alerts.py streamlit_app.py scraper.py ./
COPY models/ models/
COPY scraped_faqs.json ./

EXPOSE 5000 8501

CMD ["python", "app.py"]