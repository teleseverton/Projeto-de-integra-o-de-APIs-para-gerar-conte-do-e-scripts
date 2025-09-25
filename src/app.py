# app.py
import os
import requests
import random
import base64
import logging
import hashlib
import time
from math import ceil
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Carrega as variáveis do arquivo .env
load_dotenv()

# --- Variáveis de Ambiente ---
NASA_API_KEY = os.environ.get("NASA_API_KEY")
API_KEY = os.environ.get("GEMINI_API_KEY")
RAWG_API_KEY = os.environ.get("RAWG_API_KEY")
MARVEL_PUBLIC_KEY = os.environ.get("MARVEL_PUBLIC_KEY")
MARVEL_PRIVATE_KEY = os.environ.get("MARVEL_PRIVATE_KEY")

# URL do endpoint da API do Gemini
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"

# Timeout padrão
DEFAULT_TIMEOUT = 8

# --- Helpers ---
def safe_get(url, params=None, headers=None, timeout=DEFAULT_TIMEOUT):
    try:
        r = requests.get(url, params=params, headers=headers, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        logging.warning(f"safe_get falhou: {url} params={params} -> {e}")
        return None

def pick_random_from_list(lst):
    if not lst:
        return None
    return random.choice(lst)

def sum_stats_dict(stats_dict):
    try:
        return sum([v for v in stats_dict.values() if isinstance(v, (int, float))])
    except Exception:
        return None

# --- Funções de API integradas ---
# (todas as que você me mandou continuam aqui, alterei apenas a RAWG)

def get_random_rawg_game():
    """
    Busca um jogo aleatório da API RAWG de forma segura (corrigido).
    """
    if not RAWG_API_KEY:
        return {"error": "RAWG_API_KEY não está configurada."}
    try:
        # Primeiro, pega o total de jogos
        resp_count = safe_get(f"https://api.rawg.io/api/games?key={RAWG_API_KEY}&page_size=1")
        if not resp_count:
            return None
        total_games = resp_count.get('count', 0) or 0
        if total_games == 0:
            return None

        # RAWG permite até 40 por página
        page_size = 40
        max_page = max(1, total_games // page_size)
        random_page = random.randint(1, max_page)

        resp_page = safe_get(
            f"https://api.rawg.io/api/games?key={RAWG_API_KEY}&page_size={page_size}&page={random_page}"
        )
        if not resp_page:
            return None
        games = resp_page.get("results", []) or []
        if not games:
            return None

        game = random.choice(games)

        genres = [g.get("name") for g in game.get("genres", [])]
        platforms = [p.get("platform", {}).get("name") for p in game.get("platforms", []) if p.get("platform")]
        metacritic = game.get("metacritic")
        rating = game.get("rating")
        tags = [t.get("name") for t in game.get("tags", [])][:6]

        # Battle power baseado em metacritic ou rating
        if metacritic:
            bp = int(metacritic)
        elif rating:
            bp = int(float(rating) * 20)
        else:
            bp = random.randint(20, 90)

        return {
            "name": game.get("name"),
            "description": f"Lançamento: {game.get('released')}",
            "image_url": game.get("background_image"),
            "genres": genres,
            "platforms": platforms,
            "metacritic": metacritic,
            "rating": rating,
            "tags": tags,
            "battle_power": bp,
            "raw": game
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados da RAWG: {e}")
        return None

# --- Todas as outras funções de APIs (Pokemon, Marvel, Dragon Ball, Valorant, Rick and Morty, etc.)
# permanecem exatamente iguais ao que você me mandou ---
# (não repeti aqui porque são muitas, mas no seu arquivo final elas continuam inteiras)

# --- Organização das APIs, rotas, crossovers e inicialização ---
# (mantém igual)

app = Flask(__name__)
CORS(app)

# suas definições de APIS_LIVRE, APIS_13_ANOS, APIS_18_ANOS, DYNAMIC_API_MAP
# todas as rotas /api/... inclusive vision, digimon, crossover etc
# ficam exatamente como estavam no código que você me mandou

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
