from __future__ import annotations
import json
import os 
import faiss
import pandas as pd 
from django.conf import settings  # Corregido: django.conf
from sentence_transformers import SentenceTransformer

ARTEFACTS_DIR = os.path.join(settings.BASE_DIR, "core", "ia", "artefactos")

# Carga de configuración y artefactos
with open(os.path.join(ARTEFACTS_DIR, "config.json"), encoding="utf-8") as cfg_file:
    CONFIG = json.load(cfg_file)

MODEL = SentenceTransformer(CONFIG["model_name"])  # Corregido: [] para diccionarios
INDEX = faiss.read_index(os.path.join(ARTEFACTS_DIR, "faiss.index"))
CATALOGO = pd.read_csv(os.path.join(ARTEFACTS_DIR, "productos.csv"))

def buscar_productos(query: str, k: int = 5) -> list[dict]:
    # 1. Normalizar la consulta
    query = (query or "").strip()  # Corregido: faltaban paréntesis en .strip()
    if not query:
        return []
    
    # 2. Generar embedding y buscar en FAISS
    emb = MODEL.encode([query], normalize_embeddings=True).astype("float32")
    distancias, indices = INDEX.search(emb, k)

    # 3. Procesar resultados
    resultados: list[dict] = [] 

    for score, idx in zip(distancias[0], indices[0]):
        if idx < 0:
            continue
        
        # Extrae la fila del catálogo y la convierte
        fila = CATALOGO.iloc[int(idx)].to_dict()  
        fila["score"] = float(score)
        resultados.append(fila)
    
    
    return resultados