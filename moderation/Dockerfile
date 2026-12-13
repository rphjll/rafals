# rafals - IA de moderation des avis (Detoxify multilingue) et IA « du sens » pour deviner le metier (lot 12.1), sans carte graphique (processeur seulement)
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Telecharge le modele une fois, pendant la construction (environ 1 Go) : rien a telecharger au demarrage
RUN python -c "from detoxify import Detoxify; Detoxify('multilingual')"
# IA « du sens » qui devine le metier d'une demande (lot 12.1) : multilingual-e5-small, licence MIT, telechargee une fois aussi (environ 470 Mo) ; essai du 11/12/2026 : 43 metiers justes sur 50 (31 pour paraphrase-multilingual-MiniLM, nomme dans requirements.txt pour garder le cache)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('intfloat/multilingual-e5-small')"

COPY app.py .

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
