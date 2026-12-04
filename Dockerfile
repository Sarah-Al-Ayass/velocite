# Image du service VéloCité : Python 3.12 + dépendances + code + modèle.
FROM python:3.12-slim

WORKDIR /app

# 1. Dépendances d'abord (changent rarement) : profitent du cache Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Code, modèle et version (changent souvent)
COPY src/ src/
COPY app/ app/
COPY models/model.pkl models/
COPY VERSION params.yaml ./

# 3. Bonus : le service ne tourne pas en root
RUN useradd --create-home --uid 10001 velocite && mkdir -p logs && chown -R velocite /app
USER velocite

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
