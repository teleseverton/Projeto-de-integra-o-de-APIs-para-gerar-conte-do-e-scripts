# app.py
import os
import requests
import random
import base64
import logging
import hashlib
import time
from math import ceil
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Carrega as variáveis do arquivo .env
load_dotenv()

# --- Importações do Flask com tratamento de erro ---
try:
    from flask import Flask, jsonify, render_template, request
    from flask_cors import CORS
except ImportError as e:
    logging.error(f"Erro na importação: {e}")
    logging.error("Instale as dependências com: pip install -r requirements.txt")
    exit(1)

# --- Variáveis de Ambiente ---
NASA_API_KEY = os.environ.get("NASA_API_KEY")
API_KEY = os.environ.get("GEMINI_API_KEY")
RAWG_API_KEY = os.environ.get("RAWG_API_KEY")
MARVEL_PUBLIC_KEY = os.environ.get("MARVEL_PUBLIC_KEY")
MARVEL_PRIVATE_KEY = os.environ.get("MARVEL_PRIVATE_KEY")
SUPERHERO_API_KEY = os.environ.get("SUPERHERO_API_KEY")

# Debug das variáveis de ambiente
logging.info("=== VERIFICAÇÃO DE VARIÁVEIS DE AMBIENTE ===")
logging.info(f"NASA_API_KEY: {'***' if NASA_API_KEY else 'NÃO CONFIGURADA'}")
logging.info(f"GEMINI_API_KEY: {'***' if API_KEY else 'NÃO CONFIGURADA'}")
logging.info(f"RAWG_API_KEY: {'***' if RAWG_API_KEY else 'NÃO CONFIGURADA'}")
logging.info(f"MARVEL_PUBLIC_KEY: {'***' if MARVEL_PUBLIC_KEY else 'NÃO CONFIGURADA'}")
logging.info(f"SUPERHERO_API_KEY: {'***' if SUPERHERO_API_KEY else 'NÃO CONFIGURADA'}")

# URL do endpoint da API do Gemini para texto e visão
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"

# Timeout padrão para requests externas
DEFAULT_TIMEOUT = 10

# --- Inicialização do Flask com CORS ---
app = Flask(__name__)

# Configuração do CORS para Flask-CORS 6.0.1
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:3000", "http://127.0.0.1:3000", "*"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# --- Helpers ---
def safe_get(url, params=None, headers=None, timeout=DEFAULT_TIMEOUT):
    """Faz GET com timeout e captura erros, retornando JSON ou None."""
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

# --- FUNÇÕES DE API EXISTENTES (MANTIDAS) ---

def get_random_valorant_agent():
    """
    Busca um agente aleatório do Valorant com detalhes (habilidades, role).
    """
    try:
        root = safe_get("https://valorant-api.com/v1/agents?isPlayableCharacter=true")
        if not root:
            return {"error": "Não foi possível conectar à API do Valorant"}
        agents = root.get('data', []) or []
        # filtra apenas jogáveis
        playable = [a for a in agents if a.get("isPlayableCharacter")]
        if not playable:
            return {"error": "Nenhum agente jogável encontrado"}
        random_agent_data = random.choice(playable)
        agent_uuid = random_agent_data.get('uuid')
        details_json = safe_get(f"https://valorant-api.com/v1/agents/{agent_uuid}?language=pt-BR") or {}
        agent_details = details_json.get('data', random_agent_data)

        abilities = agent_details.get("abilities", []) or []
        ab_list = []
        for a in abilities:
            ab_list.append({
                "name": a.get("displayName"),
                "description": a.get("description"),
                "slot": a.get("slot"),
                "icon": a.get("displayIcon")
            })

        bp = max(30, len(ab_list) * 25)

        return {
            "name": agent_details.get("displayName"),
            "description": agent_details.get("description") or "",
            "image_url": agent_details.get("fullPortrait") or agent_details.get("displayIcon"),
            "abilities": ab_list,
            "role": agent_details.get("role", {}).get("displayName") if agent_details.get("role") else None,
            "battle_power": bp,
            "raw": agent_details
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados do Valorant: {e}")
        return {"error": f"Erro na API Valorant: {str(e)}"}

def get_random_rick_and_morty_character_real():
    """
    Busca um personagem aleatório da API de Rick and Morty com contagem de episódios.
    """
    try:
        root = safe_get("https://rickandmortyapi.com/api/character")
        if not root:
            return {"error": "Não foi possível conectar à API de Rick and Morty"}
        total_pages = root.get('info', {}).get('pages', 1)
        random_page = random.randint(1, max(1, total_pages))
        page_response = safe_get(f"https://rickandmortyapi.com/api/character/?page={random_page}")
        if not page_response:
            return {"error": "Não foi possível obter página de personagens"}
        characters = page_response.get('results', []) or []
        character = pick_random_from_list(characters)
        if not character:
            return {"error": "Nenhum personagem encontrado"}

        episodes = character.get("episode", []) or []
        ep_count = len(episodes)

        origin_url = character.get("origin", {}).get("url")
        origin_name = character.get("origin", {}).get("name")
        origin_res = safe_get(origin_url) if origin_url else None
        origin_detail = origin_res.get("name") if origin_res else origin_name

        bp = ep_count * 10 + (50 if character.get("status") == "Alive" else 0)

        return {
            "name": character.get("name"),
            "description": f"Espécie: {character.get('species')}, Status: {character.get('status')}, Origem: {origin_detail}",
            "image_url": character.get("image"),
            "species": character.get("species"),
            "status": character.get("status"),
            "origin": origin_detail,
            "episode_count": ep_count,
            "battle_power": bp,
            "raw": character
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Rick and Morty: {e}")
        return {"error": f"Erro na API Rick and Morty: {str(e)}"}

def get_random_naruto_character_real():
    """
    Busca um personagem aleatório real da API de Naruto.
    """
    try:
        response = safe_get("https://dattebayo-api.onrender.com/characters")
        if not response:
            return {"error": "Não foi possível conectar à API de Naruto"}
        characters = response.get("characters", []) or []
        if not characters:
            return {"error": "Nenhum personagem de Naruto encontrado"}

        random_character = pick_random_from_list(characters)
        clan = random_character.get("clan") or []
        affiliation = random_character.get("affiliation") or []
        images = random_character.get("images") or []
        jutsus = random_character.get("jutsus") or random_character.get("jutsu") or []
        jutsu_count = len(jutsus)

        bp = jutsu_count * 20 + (50 if random_character.get("rank") else 0)

        return {
            "name": random_character.get("name"),
            "description": f"Clã: {', '.join(clan) if isinstance(clan, list) else clan}, Afiliação: {', '.join(affiliation) if isinstance(affiliation, list) else affiliation}",
            "image_url": images[0] if images else None,
            "clan": clan,
            "affiliation": affiliation,
            "jutsus": jutsus,
            "battle_power": bp,
            "raw": random_character
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Naruto: {e}")
        return {"error": f"Erro na API Naruto: {str(e)}"}

def get_random_dragonball_character_real():
    """
    Busca um personagem aleatório real da API de Dragon Ball.
    """
    try:
        response = safe_get("https://dragonball-api.com/api/characters")
        if not response:
            return {"error": "Não foi possível conectar à API de Dragon Ball"}
        characters = response.get("items", []) or []
        if not characters:
            return {"error": "Nenhum personagem de Dragon Ball encontrado"}

        random_character = pick_random_from_list(characters)
        ki = random_character.get("ki") or random_character.get("powerLevel") or None
        bp = None
        try:
            if ki:
                bp = float(ki)
            else:
                bp = random.randint(50, 500)
        except Exception:
            bp = random.randint(50, 500)

        return {
            "name": random_character.get("name"),
            "description": f"Raça: {random_character.get('race')}, Ki: {ki or 'N/A'}",
            "image_url": random_character.get("image"),
            "race": random_character.get("race"),
            "ki": ki,
            "battle_power": bp,
            "raw": random_character
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Dragon Ball: {e}")
        return {"error": f"Erro na API Dragon Ball: {str(e)}"}

def get_random_star_wars_people_real():
    """
    Busca uma pessoa aleatória da API de Star Wars, lidando com paginação e resolvendo homeworld.
    """
    try:
        root = safe_get("https://swapi.dev/api/people/")
        if not root:
            return {"error": "Não foi possível conectar à API de Star Wars"}
        count = root.get("count", 0) or 1
        # escolhe um id aleatório entre 1 e count
        random_id = random.randint(1, max(1, count))
        person = safe_get(f"https://swapi.dev/api/people/{random_id}/")
        if not person:
            return {"error": "Nenhum personagem de Star Wars encontrado"}
        homeworld_url = person.get("homeworld")
        homeworld_name = None
        if homeworld_url:
            hw = safe_get(homeworld_url)
            homeworld_name = hw.get("name") if hw else homeworld_url

        # tenta transformar mass em número para power
        bp = None
        mass = person.get("mass")
        try:
            bp = float(str(mass).replace(",", "")) if mass and str(mass).replace(",", "").replace(".", "").isdigit() else None
        except Exception:
            bp = None
        if bp is None:
            bp = random.randint(20, 150)

        return {
            "name": person.get("name"),
            "description": f"Gênero: {person.get('gender')}, Planeta Natal: {homeworld_name or 'N/A'}",
            "image_url": "https://placehold.co/128x128/000080/FFFFFF?text=Star+Wars",
            "homeworld": homeworld_name,
            "mass": mass,
            "battle_power": bp,
            "raw": person
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Star Wars People: {e}")
        return {"error": f"Erro na API Star Wars: {str(e)}"}

def get_nasa_apod(key):
    """
    Busca a Imagem Astronômica do Dia da NASA - CORRIGIDA
    """
    try:
        if not key:
            return {"error": "NASA_API_KEY não configurada."}
        
        # Usar parâmetros em vez de concatenar na URL
        params = {"api_key": key, "thumbs": "True"}
        apod_data = safe_get("https://api.nasa.gov/planetary/apod", params=params)
        
        if not apod_data:
            return {"error": "Não foi possível obter dados da NASA APOD"}
        
        bp = 30
        return {
            "name": apod_data.get("title", "NASA Astronomy Picture of the Day"),
            "description": apod_data.get("explanation", "Imagem astronômica do dia"),
            "image_url": apod_data.get("url") or apod_data.get("hdurl"),
            "hdurl": apod_data.get("hdurl"),
            "date": apod_data.get("date"),
            "copyright": apod_data.get("copyright", "NASA"),
            "battle_power": bp,
            "raw": apod_data
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados do NASA APOD: {e}")
        return {"error": f"Erro na API NASA: {str(e)}"}

def get_random_pokemon_details():
    """
    Busca um Pokémon aleatório da PokeAPI com tipos, abilities, stats e flavor text.
    """
    try:
        root = safe_get("https://pokeapi.co/api/v2/pokemon?limit=1")
        total = root.get("count", 898) if root else 898
        random_id = random.randint(1, max(1, total))

        p = safe_get(f"https://pokeapi.co/api/v2/pokemon/{random_id}")
        if not p:
            return {"error": "Não foi possível conectar à PokeAPI"}

        species = safe_get(p.get("species", {}).get("url")) or {}
        types = [t["type"]["name"] for t in p.get("types", [])]
        abilities = [a["ability"]["name"] for a in p.get("abilities", [])]
        stats = {s["stat"]["name"]: s["base_stat"] for s in p.get("stats", [])}
        moves = [m["move"]["name"] for m in p.get("moves", [])]
        move = pick_random_from_list(moves)
        flavor_entries = species.get("flavor_text_entries", []) if species else []
        flavor = None
        for entry in flavor_entries:
            if entry.get("language", {}).get("name") == "en":
                flavor = entry.get("flavor_text")
                break
        if not flavor and flavor_entries:
            flavor = flavor_entries[0].get("flavor_text")

        artwork = p.get("sprites", {}).get("other", {}).get("official-artwork", {}).get("front_default") or \
                  p.get("sprites", {}).get("front_default")

        bp = sum_stats_dict(stats) or random.randint(30, 300)

        return {
            "name": p.get("name", "").capitalize(),
            "description": flavor or f"Tipos: {', '.join(types)}",
            "image_url": artwork,
            "types": types,
            "abilities": abilities,
            "stats": stats,
            "sample_move": move,
            "battle_power": bp,
            "raw": p
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados do Pokémon: {e}")
        return {"error": f"Erro na PokeAPI: {str(e)}"}

def get_dnd_races_real():
    try:
        root = safe_get("https://www.dnd5eapi.co/api/races")
        if not root:
            return {"error": "Não foi possível conectar à API de D&D"}
        results = root.get("results", []) or []
        r = pick_random_from_list(results)
        if not r:
            return {"error": "Nenhuma raça de D&D encontrada"}
        detail = safe_get(f"https://www.dnd5eapi.co{r.get('url')}")
        if not detail:
            return {"name": r.get("name"), "description": "Raça (detalhes indisponíveis).", "image_url": "https://placehold.co/128x128/8B4513/FFFFFF?text=D&D"}
        traits = detail.get("traits", []) or []
        speed = detail.get("speed") or 30
        bp = (speed or 30) + len(traits) * 5
        return {
            "name": detail.get("name"),
            "description": detail.get("alignment") or detail.get("language_desc") or "Raça de D&D",
            "traits": [t.get("name") for t in traits],
            "speed": speed,
            "battle_power": bp,
            "raw": detail
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de D&D Races: {e}")
        return {"error": f"Erro na API D&D: {str(e)}"}

def get_dnd_classes_real():
    try:
        root = safe_get("https://www.dnd5eapi.co/api/classes")
        if not root:
            return {"error": "Não foi possível conectar à API de D&D"}
        results = root.get("results", []) or []
        c = pick_random_from_list(results)
        if not c:
            return {"error": "Nenhuma classe de D&D encontrada"}
        detail = safe_get(f"https://www.dnd5eapi.co{c.get('url')}")
        if not detail:
            return {"name": c.get("name"), "description": "Classe (detalhes indisponíveis).", "image_url": "https://placehold.co/128x128/4B0082/FFFFFF?text=D&D"}
        hit_die = detail.get("hit_die") or 6
        profs = detail.get("proficiencies", []) or []
        bp = hit_die * 10 + len(profs) * 2
        return {
            "name": detail.get("name"),
            "description": detail.get("name") + " - " + (detail.get("desc", [None])[0] or ""),
            "hit_die": hit_die,
            "proficiencies": [p.get("name") for p in profs],
            "battle_power": bp,
            "raw": detail
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de D&D Classes: {e}")
        return {"error": f"Erro na API D&D: {str(e)}"}

def get_dnd_spells_real():
    try:
        root = safe_get("https://www.dnd5eapi.co/api/spells")
        if not root:
            return {"error": "Não foi possível conectar à API de D&D"}
        results = root.get("results", []) or []
        s = pick_random_from_list(results)
        if not s:
            return {"error": "Nenhum feitiço de D&D encontrado"}
        detail = safe_get(f"https://www.dnd5eapi.co{s.get('url')}")
        if not detail:
            return {"name": s.get("name"), "description": "Feitiço (detalhes indisponíveis).", "image_url": "https://placehold.co/128x128/800080/FFFFFF?text=Spell"}
        level = detail.get("level") or 0
        school = detail.get("school", {}).get("name") if isinstance(detail.get("school"), dict) else detail.get("school")
        components = detail.get("components", []) or []
        bp = level * 10 + (15 if school and school.lower() in ["evocation", "necromancy", "conjuration"] else 0)
        return {
            "name": detail.get("name"),
            "description": detail.get("desc", [None])[0] if isinstance(detail.get("desc"), list) else detail.get("desc") or "",
            "level": level,
            "school": school,
            "components": components,
            "battle_power": bp,
            "raw": detail
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de D&D Spells: {e}")
        return {"error": f"Erro na API D&D: {str(e)}"}

def get_random_ghibli_film_real():
    try:
        films = safe_get("https://ghibliapi.vercel.app/films")
        if not films:
            return {"error": "Não foi possível conectar à API do Studio Ghibli"}
        film = pick_random_from_list(films)
        rt = None
        try:
            rt = int(film.get("rt_score")) if film.get("rt_score") else None
        except Exception:
            rt = None
        bp = rt or random.randint(10, 90)
        return {
            "name": film.get("title"),
            "description": film.get("description"),
            "image_url": film.get("image"),
            "director": film.get("director"),
            "producer": film.get("producer"),
            "rt_score": film.get("rt_score"),
            "battle_power": bp,
            "raw": film
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Ghibli Films: {e}")
        return {"error": f"Erro na API Studio Ghibli: {str(e)}"}

def get_random_amiibo_real():
    try:
        response = safe_get("https://www.amiiboapi.com/api/amiibo/")
        if not response:
            return {"error": "Não foi possível conectar à API de Amiibo"}
        amiibos = response.get("amiibo", []) or []
        random_amiibo = pick_random_from_list(amiibos)
        bp = 40
        return {
            "name": random_amiibo.get('name'),
            "description": f"Série de Jogo: {random_amiibo.get('gameSeries')}",
            "image_url": random_amiibo.get("image"),
            "gameSeries": random_amiibo.get("gameSeries"),
            "type": random_amiibo.get("type"),
            "release": random_amiibo.get("release"),
            "battle_power": bp,
            "raw": random_amiibo
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Amiibo: {e}")
        return {"error": f"Erro na API Amiibo: {str(e)}"}

# --- FUNÇÃO RAWG ATUALIZADA COM OPÇÕES ---
def get_random_rawg_game(category="default"):
    """
    Busca um jogo aleatório da API RAWG com diferentes categorias.
    
    Args:
        category (str): Tipo de jogo a buscar
            - "default": Jogos populares aleatórios
            - "latest": Últimos lançamentos
            - "top-rated": Melhores avaliados
            - "retro": Jogos retro bem avaliados
    """
    try:
        # Verificação robusta da chave
        if not RAWG_API_KEY or RAWG_API_KEY == "sua_chave_rawg_aqui":
            logging.error("RAWG_API_KEY não configurada ou está com valor padrão")
            return {
                "name": "The Witcher 3: Wild Hunt",
                "description": "RPG de mundo aberto aclamado pela crítica - Chave RAWG não configurada no servidor",
                "image_url": "https://media.rawg.io/media/games/618/618c2031a07bbff6b4f611f10b6bcdbc.jpg",
                "universe": "RAWG Game",
                "battle_power": 92,
                "isFallback": True,
                "fallbackReason": "RAWG_API_KEY não configurada no servidor"
            }
        
        logging.info(f"Usando RAWG_API_KEY: {RAWG_API_KEY[:8]}...")  # Log parcial para debug
        
        # Configurações por categoria
        category_configs = {
            "default": {
                "ordering": "-rating",
                "page_size": 20,
                "page_range": (1, 10),
                "description_prefix": "🎮 Jogo Popular"
            },
            "latest": {
                "ordering": "-released",
                "page_size": 15,
                "page_range": (1, 5),
                "description_prefix": "🆕 Último Lançamento"
            },
            "top-rated": {
                "ordering": "-metacritic",
                "page_size": 15,
                "page_range": (1, 3),
                "description_prefix": "⭐ Melhor Avaliado"
            },
            "retro": {
                "ordering": "-metacritic",
                "page_size": 20,
                "page_range": (1, 8),
                "dates": "1980-01-01,2005-12-31",
                "description_prefix": "👾 Jogo Retro"
            }
        }
        
        config = category_configs.get(category, category_configs["default"])
        
        # Parâmetros base
        params = {
            "key": RAWG_API_KEY,
            "page_size": config["page_size"],
            "page": random.randint(*config["page_range"]),
            "ordering": config["ordering"],
        }
        
        # Adicionar filtro de datas para jogos retro
        if category == "retro" and "dates" in config:
            params["dates"] = config["dates"]
        
        logging.info(f"Buscando jogos RAWG da categoria: {category}")
        logging.info(f"Params: {params}")
        
        # Fazer requisição com timeout maior
        resp = safe_get("https://api.rawg.io/api/games", params=params, timeout=20)
        
        if not resp:
            logging.error("Resposta vazia da API RAWG")
            return get_rawg_fallback_game(category)
            
        # Verificar se há erro na resposta
        if "error" in resp:
            logging.error(f"Erro da API RAWG: {resp['error']}")
            return get_rawg_fallback_game(category, f"Erro na API: {resp['error']}")
            
        results = resp.get('results', [])
        if not results:
            logging.warning("Nenhum resultado encontrado na API RAWG")
            return get_rawg_fallback_game(category, "Nenhum jogo encontrado")
            
        # Escolher um jogo aleatório
        game = random.choice(results)
        
        # Extrair informações com fallbacks robustos
        name = game.get("name", "Jogo desconhecido")
        released = game.get("released", "Data desconhecida")
        background_image = game.get("background_image")
        
        # Extrair gêneros com tratamento seguro
        genres = []
        for genre in game.get("genres", [])[:3]:
            genre_name = genre.get("name")
            if genre_name:
                genres.append(genre_name)
        
        # Extrair plataformas com tratamento seguro
        platforms = []
        for platform_obj in game.get("platforms", [])[:3]:
            platform_data = platform_obj.get("platform", {})
            platform_name = platform_data.get("name")
            if platform_name:
                platforms.append(platform_name)
        
        # Calcular battle power de forma mais inteligente
        metacritic = game.get("metacritic")
        rating = game.get("rating")
        ratings_count = game.get("ratings_count", 0)
        
        if metacritic:
            bp = metacritic
        elif rating:
            bp = int(rating * 20)
            # Bônus baseado na popularidade
            if ratings_count > 1000:
                bp += 5
            if ratings_count > 10000:
                bp += 5
        else:
            bp = random.randint(50, 85)
        
        # Bônus específico por categoria
        category_bonus = {
            "latest": 5,    # Jogos novos são mais relevantes
            "top-rated": 10, # Jogos bem avaliados são mais fortes
            "retro": -5     # Jogos retro podem ser menos "poderosos"
        }
        
        bp += category_bonus.get(category, 0)
        
        # Garantir que BP está dentro dos limites
        bp = max(10, min(100, bp))
        
        result_data = {
            "name": name,
            "description": f"{config['description_prefix']} | Lançamento: {released} | Gêneros: {', '.join(genres) if genres else 'N/A'}",
            "image_url": background_image,
            "genres": genres,
            "platforms": platforms,
            "metacritic": metacritic,
            "rating": rating,
            "ratings_count": ratings_count,
            "released": released,
            "battle_power": bp,
            "category": category,
            "raw": game
        }
        
        logging.info(f"Sucesso ao obter jogo RAWG: {name} (Categoria: {category}, BP: {bp})")
        return result_data
        
    except Exception as e:
        logging.error(f"Erro crítico ao obter dados da RAWG: {str(e)}")
        return get_rawg_fallback_game(category, f"Erro interno: {str(e)}")

def get_rawg_fallback_game(category, reason=""):
    """Fallback para quando a API RAWG falha."""
    fallback_games = {
        "default": {
            "name": "The Witcher 3: Wild Hunt",
            "description": "RPG de mundo aberto aclamado pela crítica",
            "image_url": "https://media.rawg.io/media/games/618/618c2031a07bbff6b4f611f10b6bcdbc.jpg",
            "battle_power": 92
        },
        "latest": {
            "name": "Cyberpunk 2077",
            "description": "RPG futurista em mundo aberto",
            "image_url": "https://media.rawg.io/media/games/26d/26d4437715bee60138dab4a7c8c59c92.jpg",
            "battle_power": 78
        },
        "top-rated": {
            "name": "The Legend of Zelda: Breath of the Wild",
            "description": "Aventura épica da Nintendo",
            "image_url": "https://media.rawg.io/media/games/cc1/cc196a5ad763955d6532cdba236f730c.jpg",
            "battle_power": 97
        },
        "retro": {
            "name": "Super Mario World",
            "description": "Clássico da era SNES",
            "image_url": "https://media.rawg.io/media/screenshots/02c/02c8dc6b3d8d34cb8151646d27cbf2f5.jpg",
            "battle_power": 85
        }
    }
    
    fallback = fallback_games.get(category, fallback_games["default"])
    fallback["isFallback"] = True
    fallback["fallbackReason"] = reason
    fallback["category"] = category
    
    return fallback

def get_random_marvel_character():
    """
    Busca um personagem aleatório da API da Marvel - CORRIGIDA
    """
    if not MARVEL_PUBLIC_KEY or not MARVEL_PRIVATE_KEY:
        return {"error": "Chaves da API da Marvel não configuradas."}
    
    try:
        ts = str(int(time.time()))
        hash_string = hashlib.md5((ts + MARVEL_PRIVATE_KEY + MARVEL_PUBLIC_KEY).encode("utf-8")).hexdigest()
        
        # Parâmetros para a requisição
        params = {
            "ts": ts,
            "apikey": MARVEL_PUBLIC_KEY,
            "hash": hash_string,
            "limit": 100,  # Buscar mais resultados para ter variedade
            "offset": random.randint(0, 1500)  # Offset aleatório dentro do limite
        }
        
        resp = safe_get("https://gateway.marvel.com:443/v1/public/characters", params=params)
        
        if not resp:
            return {"error": "Não foi possível conectar à API da Marvel"}
            
        data = resp.get("data", {})
        characters = data.get("results", [])
        
        if not characters:
            return {"error": "Nenhum personagem encontrado"}
            
        # Escolher um personagem aleatório da lista
        char = random.choice(characters)
        description = char.get("description") or "Herói do universo Marvel"
        
        # Construir URL da imagem
        thumbnail = char.get("thumbnail", {})
        image_url = None
        if thumbnail:
            path = thumbnail.get("path")
            ext = thumbnail.get("extension")
            if path and ext:
                image_url = f"{path}/portrait_uncanny.{ext}"  # Imagem maior e de melhor qualidade
        
        # Calcular battle power
        comics_count = char.get("comics", {}).get("available", 0)
        stories_count = char.get("stories", {}).get("available", 0)
        bp = min(100, (comics_count * 2 + stories_count) / 10)  # Normalizar para máximo 100
        
        return {
            "name": char.get("name", "Personagem Marvel"),
            "description": description,
            "image_url": image_url,
            "comics_available": comics_count,
            "stories_available": stories_count,
            "battle_power": bp if bp > 0 else random.randint(40, 90),
            "raw": char
        }
        
    except Exception as e:
        logging.error(f"Erro ao obter dados da Marvel: {e}")
        return {"error": f"Erro na API Marvel: {str(e)}"}

def get_random_superhero():
    """
    Busca um super-herói aleatório da Superhero API - NOVA FUNÇÃO
    """
    if not SUPERHERO_API_KEY:
        return {"error": "SUPERHERO_API_KEY não configurada."}
    
    try:
        # A API tem cerca de 700 personagens, vamos gerar um ID aleatório
        random_id = random.randint(1, 700)
        
        response = safe_get(f"https://superheroapi.com/api/{SUPERHERO_API_KEY}/{random_id}")
        
        if not response:
            return {"error": "Não foi possível conectar à Superhero API"}
            
        if response.get("response") == "error":
            return {"error": f"Erro na Superhero API: {response.get('error')}"}
        
        # Extrair informações do herói
        hero = response
        name = hero.get("name", "Super-herói desconhecido")
        biography = hero.get("biography", {})
        powerstats = hero.get("powerstats", {})
        image = hero.get("image", {}).get("url")
        
        # Calcular battle power baseado nas estatísticas
        intelligence = int(powerstats.get("intelligence", 0))
        strength = int(powerstats.get("strength", 0))
        speed = int(powerstats.get("speed", 0))
        durability = int(powerstats.get("durability", 0))
        power = int(powerstats.get("power", 0))
        combat = int(powerstats.get("combat", 0))
        
        # Battle power é a média das estatísticas
        bp = (intelligence + strength + speed + durability + power + combat) // 6
        
        # Descrição baseada na biografia
        full_name = biography.get("full-name", "Nome desconhecido")
        publisher = biography.get("publisher", "Editora desconhecida")
        alignment = biography.get("alignment", "Alinhamento desconhecido")
        
        description = f"{full_name} | {publisher} | {alignment}"
        
        return {
            "name": name,
            "description": description,
            "image_url": image,
            "powerstats": powerstats,
            "biography": biography,
            "publisher": publisher,
            "alignment": alignment,
            "battle_power": bp if bp > 0 else random.randint(40, 90),
            "raw": hero
        }
        
    except Exception as e:
        logging.error(f"Erro ao obter dados da Superhero API: {e}")
        return {"error": f"Erro na Superhero API: {str(e)}"}

def get_random_digimon_real():
    """
    Busca um Digimon aleatório real da Digi-API.
    """
    try:
        response = safe_get("https://digi-api.com/api/v1/digimon")
        if not response:
            return {"error": "Não foi possível conectar à API de Digimon"}
        digimon_list = response.get("content", []) or []
        if not digimon_list:
            return {"error": "Nenhum Digimon encontrado"}
        random_digimon_data = pick_random_from_list(digimon_list)
        digimon_id = random_digimon_data.get("id")
        digimon_details = safe_get(f"https://digi-api.com/api/v1/digimon/{digimon_id}") or {}
        name = digimon_details.get("name", "Digimon Desconhecido")
        levels = [lvl.get("level", "") for lvl in digimon_details.get("levels", [])] if digimon_details.get("levels") else []
        level = ", ".join(levels) or "N/A"
        type_info = digimon_details.get("types", [{}])[0].get("type", "N/A") if digimon_details.get("types") else "N/A"
        attribute = ", ".join([attr.get("attribute", "") for attr in digimon_details.get("attributes", [])]) or "N/A"
        images = digimon_details.get("images", []) or []
        image_url = images[0].get("href") if images and isinstance(images[0], dict) else None
        
        # Calcular battle power baseado no nível
        level_power = {
            "Fresh": 10, "In-Training": 20, "Rookie": 40, 
            "Champion": 60, "Ultimate": 80, "Mega": 100
        }
        bp = max([level_power.get(lvl, 0) for lvl in levels]) if levels else 30
        
        return {
            "name": name,
            "description": f"Nível: {level}, Tipo: {type_info}, Atributo: {attribute}",
            "image_url": image_url,
            "levels": levels,
            "type": type_info,
            "attribute": attribute,
            "battle_power": bp,
            "raw": digimon_details
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados do Digimon: {e}")
        return {"error": f"Erro na API Digimon: {str(e)}"}

def get_digimon_by_level(level):
    try:
        response = safe_get(f"https://digi-api.com/api/v1/digimon?level={level}")
        if not response:
            return None
        digimon_list = response.get("content", []) or []
        if not digimon_list:
            return None
        random_digimon = pick_random_from_list(digimon_list)
        return get_digimon_details(random_digimon.get("id"))
    except Exception as e:
        logging.error(f"Erro ao buscar Digimon por nível {level}: {e}")
        return None

def get_digimon_details(digimon_id):
    try:
        response = safe_get(f"https://digi-api.com/api/v1/digimon/{digimon_id}")
        return response
    except Exception as e:
        logging.error(f"Erro ao obter detalhes do Digimon {digimon_id}: {e}")
        return None

# --- NOVAS FUNÇÕES DE API ---

def get_random_one_piece_character():
    """
    Busca um personagem aleatório da API de One Piece.
    """
    try:
        # API de One Piece - busca todos os personagens
        response = safe_get("https://api.api-onepiece.com/v2/characters/en")
        if not response:
            return {"error": "Não foi possível conectar à API de One Piece"}
        
        characters = response if isinstance(response, list) else []
        if not characters:
            return {"error": "Nenhum personagem de One Piece encontrado"}
        
        character = pick_random_from_list(characters)
        
        # Calcular battle power baseado na recompensa
        bounty = character.get("bounty", 0)
        if bounty and isinstance(bounty, str):
            # Converter recompensa para número (ex: "1,500,000,000" -> 1500000000)
            try:
                bounty_value = int(bounty.replace(",", "").replace("฿", "").strip())
                bp = min(100, bounty_value // 100000000)  # Normalizar para escala 0-100
            except:
                bp = random.randint(30, 90)
        else:
            bp = random.randint(30, 90)
        
        return {
            "name": character.get("name", "Personagem de One Piece"),
            "description": f"Recompensa: {character.get('bounty', 'N/A')} | Ocupação: {character.get('occupation', 'N/A')}",
            "image_url": character.get("image"),
            "bounty": character.get("bounty"),
            "occupation": character.get("occupation"),
            "devil_fruit": character.get("devil_fruit"),
            "battle_power": bp,
            "raw": character
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de One Piece: {e}")
        return {"error": f"Erro na API One Piece: {str(e)}"}

def get_random_greek_mythology_character():
    """
    Busca um personagem aleatório da mitologia grega.
    """
    try:
        # API de mitologia grega
        response = safe_get("https://greek-mythology-api.herokuapp.com/gods")
        if not response:
            return {"error": "Não foi possível conectar à API de Mitologia Grega"}
        
        characters = response if isinstance(response, list) else []
        if not characters:
            return {"error": "Nenhum personagem da mitologia grega encontrado"}
        
        character = pick_random_from_list(characters)
        
        # Calcular battle power baseado no domínio/poder
        domains = character.get("domains", [])
        power_level = len(domains) * 15 + random.randint(10, 30)
        bp = min(100, power_level)
        
        # Adicionar placeholder para imagem
        greek_god_images = {
            "Zeus": "https://placehold.co/128x128/FFD700/000000?text=Zeus",
            "Poseidon": "https://placehold.co/128x128/0000FF/FFFFFF?text=Poseidon",
            "Hades": "https://placehold.co/128x128/000000/FFFFFF?text=Hades",
            "Athena": "https://placehold.co/128x128/808080/FFFFFF?text=Athena",
            "Apollo": "https://placehold.co/128x128/FFA500/000000?text=Apollo",
            "Ares": "https://placehold.co/128x128/FF0000/FFFFFF?text=Ares",
            "Aphrodite": "https://placehold.co/128x128/FF69B4/000000?text=Aphrodite"
        }
        
        image_url = greek_god_images.get(character.get("name"))
        
        return {
            "name": character.get("name", "Deus Grego"),
            "description": f"Domínios: {', '.join(domains) if domains else 'N/A'} | {character.get('description', '')}",
            "image_url": image_url,
            "domains": domains,
            "symbols": character.get("symbols", []),
            "parents": character.get("parents", []),
            "battle_power": bp,
            "raw": character
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Mitologia Grega: {e}")
        return {"error": f"Erro na API Mitologia Grega: {str(e)}"}

def get_random_street_fighter_character():
    """
    Busca um personagem aleatório de Street Fighter.
    """
    try:
        # API de Street Fighter - fallback para dados estáticos devido a limitações de API
        street_fighter_characters = [
            {
                "name": "Ryu",
                "fighting_style": "Ansatsuken",
                "origin": "Japan",
                "special_moves": ["Hadouken", "Shoryuken", "Tatsumaki Senpukyaku"],
                "description": "O lutador eterno em busca de força verdadeira"
            },
            {
                "name": "Chun-Li",
                "fighting_style": "Chinese Kempo",
                "origin": "China",
                "special_moves": ["Hyakuretsukyaku", "Kikoken", "Spinning Bird Kick"],
                "description": "A mulher mais forte do mundo"
            },
            {
                "name": "Guile",
                "fighting_style": "Military Martial Arts",
                "origin": "USA",
                "special_moves": ["Sonic Boom", "Flash Kick", "Solid Puncher"],
                "description": "Soldado americano em missão de vingança"
            },
            {
                "name": "Dhalsim",
                "fighting_style": "Yoga",
                "origin": "India",
                "special_moves": ["Yoga Fire", "Yoga Flame", "Yoga Teleport"],
                "description": "Mestre de yoga que estica seus membros"
            },
            {
                "name": "Zangief",
                "fighting_style": "Wrestling",
                "origin": "Russia",
                "special_moves": ["Double Lariat", "Screw Piledriver", "Flying Power Bomb"],
                "description": "O Cossaco Vermelho da Rússia"
            }
        ]
        
        character = pick_random_from_list(street_fighter_characters)
        
        # Adicionar imagens para Street Fighter
        street_fighter_images = {
            "Ryu": "https://placehold.co/128x128/FF0000/FFFFFF?text=Ryu",
            "Chun-Li": "https://placehold.co/128x128/0000FF/FFFFFF?text=Chun-Li", 
            "Guile": "https://placehold.co/128x128/000080/FFFFFF?text=Guile",
            "Dhalsim": "https://placehold.co/128x128/FFA500/FFFFFF?text=Dhalsim",
            "Zangief": "https://placehold.co/128x128/FF0000/FFFFFF?text=Zangief"
        }
        
        image_url = street_fighter_images.get(character["name"])
        
        # Calcular battle power baseado nas habilidades
        special_moves = character.get("special_moves", [])
        bp = min(100, len(special_moves) * 8 + random.randint(20, 40))
        
        return {
            "name": character.get("name", "Lutador"),
            "description": f"Estilo de luta: {character.get('fighting_style', 'N/A')} | Origem: {character.get('origin', 'N/A')}",
            "image_url": image_url,
            "fighting_style": character.get("fighting_style"),
            "origin": character.get("origin"),
            "special_moves": special_moves,
            "battle_power": bp,
            "raw": character
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Street Fighter: {e}")
        return {"error": f"Erro na API Street Fighter: {str(e)}"}

def get_random_magic_the_gathering_card():
    """
    Busca uma carta aleatória de Magic: The Gathering.
    """
    try:
        # API do Scryfall para Magic: The Gathering
        response = safe_get("https://api.scryfall.com/cards/random")
        if not response:
            return {"error": "Não foi possível conectar à API do Magic: The Gathering"}
        
        # Calcular battle power baseado no custo de mana e tipo
        mana_cost = response.get("mana_cost", "")
        cmc = response.get("cmc", 0)  # Converted Mana Cost
        power = response.get("power")
        toughness = response.get("toughness")
        
        # Calcular poder de batalha
        if power and toughness:
            try:
                bp = (int(power) + int(toughness)) * 5
            except:
                bp = cmc * 10 + random.randint(10, 30)
        else:
            bp = cmc * 10 + random.randint(10, 30)
        
        bp = min(100, bp)
        
        return {
            "name": response.get("name", "Carta de MTG"),
            "description": f"{response.get('type_line', 'Carta')} | Custo: {mana_cost}",
            "image_url": response.get("image_uris", {}).get("normal") if response.get("image_uris") else None,
            "mana_cost": mana_cost,
            "type_line": response.get("type_line"),
            "oracle_text": response.get("oracle_text"),
            "power": power,
            "toughness": toughness,
            "battle_power": bp,
            "raw": response
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados do Magic: The Gathering: {e}")
        return {"error": f"Erro na API MTG: {str(e)}"}

def get_random_astronaut():
    """
    Busca informações sobre um astronauta aleatório.
    """
    try:
        # API de astronautas
        response = safe_get("http://api.open-notify.org/astros.json")
        if not response:
            return {"error": "Não foi possível conectar à API de Astronautas"}
        
        astronauts = response.get("people", [])
        if not astronauts:
            return {"error": "Nenhum astronauta encontrado"}
        
        astronaut = pick_random_from_list(astronauts)
        
        # Calcular battle power baseado em experiência (craft)
        craft = astronaut.get("craft", "")
        bp = 40 + len(craft) * 5 + random.randint(10, 30)
        bp = min(100, bp)
        
        return {
            "name": astronaut.get("name", "Astronauta"),
            "description": f"Está a bordo da: {craft}",
            "image_url": "https://placehold.co/128x128/000080/FFFFFF?text=Astronaut",
            "craft": craft,
            "battle_power": bp,
            "raw": astronaut
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Astronautas: {e}")
        return {"error": f"Erro na API Astronautas: {str(e)}"}

def get_random_historical_figure():
    """
    Busca uma figura histórica aleatória.
    """
    try:
        # API de figuras históricas (usando Wikipedia API como fallback)
        # Lista de figuras históricas conhecidas
        historical_figures = [
            {"name": "Leonardo da Vinci", "occupation": "Artista, Inventor", "era": "Renascimento"},
            {"name": "Cleópatra", "occupation": "Rainha", "era": "Antiguidade"},
            {"name": "Julius Caesar", "occupation": "Imperador", "era": "Roma Antiga"},
            {"name": "Napoleão Bonaparte", "occupation": "Imperador", "era": "Século XIX"},
            {"name": "Albert Einstein", "occupation": "Cientista", "era": "Século XX"},
            {"name": "William Shakespeare", "occupation": "Escritor", "era": "Renascimento"},
            {"name": "Abraham Lincoln", "occupation": "Presidente", "era": "Século XIX"},
            {"name": "Marie Curie", "occupation": "Cientista", "era": "Século XX"},
        ]
        
        figure = pick_random_from_list(historical_figures)
        
        # Calcular battle power baseado na influência histórica
        era_power = {
            "Antiguidade": 80, "Roma Antiga": 85, "Renascimento": 75,
            "Século XIX": 70, "Século XX": 65
        }
        
        bp = era_power.get(figure["era"], 60) + random.randint(-10, 10)
        bp = max(30, min(100, bp))
        
        return {
            "name": figure["name"],
            "description": f"{figure['occupation']} | {figure['era']}",
            "image_url": "https://placehold.co/128x128/8B4513/FFFFFF?text=History",
            "occupation": figure["occupation"],
            "era": figure["era"],
            "battle_power": bp,
            "raw": figure
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Figuras Históricas: {e}")
        return {"error": f"Erro na API Figuras Históricas: {str(e)}"}

def get_random_roblox_character():
    """
    Busca um personagem/avatar aleatório do Roblox.
    """
    try:
        # Lista de usuários populares do Roblox para exemplos
        roblox_popular_users = [
            {"id": 1, "username": "Roblox", "description": "Conta oficial do Roblox"},
            {"id": 156, "username": "Builderman", "description": "Primeiro usuário do Roblox"},
            {"id": 261, "username": "John Doe", "description": "Usuário lendário do Roblox"},
            {"id": 123901, "username": "Gamer", "description": "Jogador experiente"},
            {"id": 456789, "username": "Adventurer", "description": "Explorador de mundos"},
            {"id": 789012, "username": "Builder", "description": "Construtor criativo"},
            {"id": 345678, "username": "ProPlayer", "description": "Competidor profissional"}
        ]
        
        user = pick_random_from_list(roblox_popular_users)
        
        # Gerar imagem do avatar usando a API de thumbnails do Roblox
        avatar_url = f"https://www.roblox.com/headshot-thumbnail/image?userId={user['id']}&width=150&height=150&format=png"
        
        # Calcular battle power baseado na "experiência" (ID mais baixo = mais antigo = mais poder)
        bp = max(30, 100 - (user['id'] // 10000))
        
        return {
            "name": user["username"],
            "description": user["description"],
            "image_url": avatar_url,
            "user_id": user["id"],
            "battle_power": bp,
            "raw": user
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados do Roblox: {e}")
        return {"error": f"Erro na API Roblox: {str(e)}"}

def get_random_minecraft_mob():
    """
    Busca um mob/animal aleatório do Minecraft.
    """
    try:
        # API do Minecraft Wiki para mobs
        minecraft_mobs = [
            {
                "name": "Creeper",
                "description": "Criatura explosiva que sibila e explode quando perto do jogador",
                "health": 20,
                "attack_damage": 3,
                "behavior": "Hostile",
                "category": "Overworld"
            },
            {
                "name": "Enderman",
                "description": "Criatura alta e negra que teletransporta e fica hostil se você olhar para ela",
                "health": 40,
                "attack_damage": 7,
                "behavior": "Neutral",
                "category": "The End"
            },
            {
                "name": "Ender Dragon",
                "description": "Chefe do Minecraft que habita no End",
                "health": 200,
                "attack_damage": 10,
                "behavior": "Boss",
                "category": "The End"
            },
            {
                "name": "Wither",
                "description": "Chefe criado pelo jogador que voa e dispara crânios explosivos",
                "health": 300,
                "attack_damage": 8,
                "behavior": "Boss",
                "category": "Nether"
            },
            {
                "name": "Steve",
                "description": "Personagem padrão do jogador no Minecraft",
                "health": 20,
                "attack_damage": 1,
                "behavior": "Player",
                "category": "Player"
            },
            {
                "name": "Alex",
                "description": "Personagem feminina jogável do Minecraft",
                "health": 20,
                "attack_damage": 1,
                "behavior": "Player",
                "category": "Player"
            },
            {
                "name": "Zombie",
                "description": "Undead que ataca jogadores e aldeões",
                "health": 20,
                "attack_damage": 2,
                "behavior": "Hostile",
                "category": "Overworld"
            },
            {
                "name": "Skeleton",
                "description": "Esqueleto que atira flechas de longe",
                "health": 20,
                "attack_damage": 2,
                "behavior": "Hostile",
                "category": "Overworld"
            },
            {
                "name": "Blaze",
                "description": "Criatura do Nether que dispara bolas de fogo",
                "health": 20,
                "attack_damage": 6,
                "behavior": "Hostile",
                "category": "Nether"
            },
            {
                "name": "Ghast",
                "description": "Criatura fantasmagórica do Nether que dispara bolas de fogo",
                "health": 10,
                "attack_damage": 6,
                "behavior": "Hostile",
                "category": "Nether"
            }
        ]
        
        mob = pick_random_from_list(minecraft_mobs)
        
        # Calcular battle power baseado na saúde e dano de ataque
        bp = min(100, (mob["health"] + mob["attack_damage"] * 5) // 3)
        
        # Gerar URL da imagem (usando placeholders temáticos)
        mob_images = {
            "Creeper": "https://placehold.co/128x128/00FF00/000000?text=Creeper",
            "Enderman": "https://placehold.co/128x128/000000/FFFFFF?text=Enderman",
            "Ender Dragon": "https://placehold.co/128x128/800080/FFFFFF?text=Dragon",
            "Wither": "https://placehold.co/128x128/2F4F4F/FFFFFF?text=Wither",
            "Steve": "https://placehold.co/128x128/0000FF/FFFFFF?text=Steve",
            "Alex": "https://placehold.co/128x128/FF69B4/000000?text=Alex",
            "Zombie": "https://placehold.co/128x128/008000/FFFFFF?text=Zombie",
            "Skeleton": "https://placehold.co/128x128/FFFFFF/000000?text=Skeleton",
            "Blaze": "https://placehold.co/128x128/FFA500/000000?text=Blaze",
            "Ghast": "https://placehold.co/128x128/FFFFFF/000000?text=Ghast"
        }
        
        image_url = mob_images.get(mob["name"], "https://placehold.co/128x128/00FF00/000000?text=Minecraft")
        
        return {
            "name": mob["name"],
            "description": f"{mob['description']} | Comportamento: {mob['behavior']}",
            "image_url": image_url,
            "health": mob["health"],
            "attack_damage": mob["attack_damage"],
            "behavior": mob["behavior"],
            "category": mob["category"],
            "battle_power": bp,
            "raw": mob
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados do Minecraft: {e}")
        return {"error": f"Erro na API Minecraft: {str(e)}"}

def get_nasa_neo_feed():
    """
    Busca Near Earth Objects (NEOs) da NASA SSD API.
    """
    try:
        # Buscar dados de Near Earth Objects
        today = datetime.now().strftime("%Y-%m-%d")
        response = safe_get(f"https://ssd-api.jpl.nasa.gov/neo.api?date={today}")
        
        if not response:
            return {"error": "Não foi possível conectar à NASA SSD API"}
        
        neos = response.get("data", [])
        if not neos:
            return {"error": "Nenhum NEO encontrado para hoje"}
        
        neo = pick_random_from_list(neos)
        
        # Calcular battle power baseado no tamanho e velocidade
        diameter_min = float(neo[10]) if neo[10] else 0.1  # km
        velocity = float(neo[7]) if neo[7] else 10  # km/s
        
        bp = min(100, int((diameter_min * 10) + (velocity / 10)))
        
        return {
            "name": neo[0],  # Nome do NEO
            "description": f"Asteroide próximo à Terra | Diâmetro: {diameter_min}km | Velocidade: {velocity}km/s",
            "image_url": "https://placehold.co/128x128/8B4513/FFFFFF?text=NEO",
            "diameter_km": diameter_min,
            "velocity_km_s": velocity,
            "hazardous": neo[13] == "Y",
            "close_approach_date": neo[3],
            "battle_power": bp,
            "raw": neo
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de NEOs: {e}")
        return {"error": f"Erro na NASA SSD API: {str(e)}"}

def get_nasa_sbdb_object():
    """
    Busca um objeto aleatório do Small-Body Database da NASA.
    """
    try:
        # Lista de objetos interessantes do sistema solar
        solar_system_objects = [
            {"id": "1", "name": "Ceres", "type": "Dwarf Planet", "diameter": 939},
            {"id": "4", "name": "Vesta", "type": "Asteroid", "diameter": 525},
            {"id": "2", "name": "Pallas", "type": "Asteroid", "diameter": 512},
            {"id": "10", "name": "Hygiea", "type": "Asteroid", "diameter": 434},
            {"id": "433", "name": "Eros", "type": "Near-Earth Asteroid", "diameter": 16.8},
            {"id": "25143", "name": "Itokawa", "type": "Near-Earth Asteroid", "diameter": 0.33},
            {"id": "2060", "name": "Chiron", "type": "Centaur", "diameter": 166},
            {"id": "10199", "name": "Chariklo", "type": "Centaur", "diameter": 248},
            {"id": "134340", "name": "Pluto", "type": "Dwarf Planet", "diameter": 2376},
            {"id": "136199", "name": "Eris", "type": "Dwarf Planet", "diameter": 2326},
            {"id": "136472", "name": "Makemake", "type": "Dwarf Planet", "diameter": 1430},
            {"id": "136108", "name": "Haumea", "type": "Dwarf Planet", "diameter": 1560}
        ]
        
        obj = pick_random_from_list(solar_system_objects)
        
        # Buscar dados detalhados do SBDB
        sbdb_response = safe_get(f"https://ssd-api.jpl.nasa.gov/sbdb.api?des={obj['id']}")
        
        # Calcular battle power baseado no diâmetro
        bp = min(100, int(obj["diameter"] / 25))
        
        # Imagem baseada no tipo de objeto
        object_images = {
            "Dwarf Planet": "https://placehold.co/128x128/800080/FFFFFF?text=Dwarf+Planet",
            "Asteroid": "https://placehold.co/128x128/8B4513/FFFFFF?text=Asteroid",
            "Near-Earth Asteroid": "https://placehold.co/128x128/FF4500/FFFFFF?text=NEA",
            "Centaur": "https://placehold.co/128x128/4B0082/FFFFFF?text=Centaur"
        }
        
        image_url = object_images.get(obj["type"], "https://placehold.co/128x128/000080/FFFFFF?text=Space")
        
        return {
            "name": obj["name"],
            "description": f"{obj['type']} | Diâmetro: {obj['diameter']}km",
            "image_url": image_url,
            "object_type": obj["type"],
            "diameter_km": obj["diameter"],
            "object_id": obj["id"],
            "battle_power": bp,
            "raw": sbdb_response if sbdb_response else obj
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados do SBDB: {e}")
        return {"error": f"Erro na NASA SBDB API: {str(e)}"}

def get_nasa_fireball_data():
    """
    Busca dados de fireballs (bolas de fogo) da NASA.
    """
    try:
        # Buscar dados recentes de fireballs
        response = safe_get("https://ssd-api.jpl.nasa.gov/fireball.api")
        
        if not response:
            return {"error": "Não foi possível conectar à NASA Fireball API"}
        
        fireballs = response.get("data", [])
        if not fireballs:
            return {"error": "Nenhum dado de fireball disponível"}
        
        fireball = pick_random_from_list(fireballs)
        
        # Calcular battle power baseado na energia
        energy = float(fireball[3]) if fireball[3] and fireball[3] != "" else 0.1
        bp = min(100, int(energy * 100))
        
        return {
            "name": f"Fireball {fireball[0]}",
            "description": f"Bola de fogo | Energia: {energy} kT | Data: {fireball[1]}",
            "image_url": "https://placehold.co/128x128/FF4500/000000?text=Fireball",
            "date": fireball[1],
            "energy_kt": energy,
            "lat": fireball[4],
            "lon": fireball[5],
            "altitude_km": fireball[6],
            "velocity_km_s": fireball[7],
            "battle_power": bp,
            "raw": fireball
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de fireballs: {e}")
        return {"error": f"Erro na NASA Fireball API: {str(e)}"}

def get_nasa_scout_data():
    """
    Busca dados do Scout System da NASA para objetos próximos à Terra.
    """
    try:
        response = safe_get("https://ssd-api.jpl.nasa.gov/scout.api")
        
        if not response:
            return {"error": "Não foi possível conectar à NASA Scout API"}
        
        scouts = response.get("data", [])
        if not scouts:
            return {"error": "Nenhum dado do Scout System disponível"}
        
        scout = pick_random_from_list(scouts)
        
        # Calcular battle power baseado no H (magnitude absoluta)
        h_mag = float(scout[1]) if scout[1] else 20
        bp = min(100, int((30 - h_mag) * 5))
        
        return {
            "name": scout[0],
            "description": f"Objeto monitorado pelo Scout | Magnitude: {h_mag}",
            "image_url": "https://placehold.co/128x128/FF0000/FFFFFF?text=Scout",
            "absolute_magnitude": h_mag,
            "object_type": scout[2],
            "risk_level": scout[6],
            "battle_power": bp,
            "raw": scout
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados do Scout: {e}")
        return {"error": f"Erro na NASA Scout API: {str(e)}"}

def get_random_got_character_real():
    """
    Busca um personagem aleatório real da API de Gelo e Fogo COM IMAGENS.
    """
    try:
        random_id = random.randint(1, 2138)
        character = safe_get(f"https://anapioficeandfire.com/api/characters/{random_id}")
        if not character:
            return {"error": "Nenhum personagem de Game of Thrones encontrado"}
        books = character.get("books", []) or []
        bp = len(books) * 10 + (0 if character.get("died") else 20)
        name = character.get("name") or (character.get("aliases") and character.get("aliases")[0]) or "Desconhecido"
        
        # Mapeamento de personagens para imagens
        got_images = {
            # Personagens principais
            "Jon Snow": "https://placehold.co/128x128/000000/FFFFFF?text=Jon+Snow",
            "Daenerys Targaryen": "https://placehold.co/128x128/FFD700/000000?text=Daenerys",
            "Tyrion Lannister": "https://placehold.co/128x128/800000/FFFFFF?text=Tyrion",
            "Cersei Lannister": "https://placehold.co/128x128/FF0000/FFFFFF?text=Cersei",
            "Arya Stark": "https://placehold.co/128x128/2F4F4F/FFFFFF?text=Arya",
            "Sansa Stark": "https://placehold.co/128x128/FF69B4/000000?text=Sansa",
            "Bran Stark": "https://placehold.co/128x128/008000/FFFFFF?text=Bran",
            "Jaime Lannister": "https://placehold.co/128x128/FFA500/000000?text=Jaime",
            "Joffrey Baratheon": "https://placehold.co/128x128/FFFF00/000000?text=Joffrey",
            "Theon Greyjoy": "https://placehold.co/128x128/808080/FFFFFF?text=Theon",
            "Samwell Tarly": "https://placehold.co/128x128/4B0082/FFFFFF?text=Samwell",
            "Brienne of Tarth": "https://placehold.co/128x128/0000FF/FFFFFF?text=Brienne",
            "Sandor Clegane": "https://placehold.co/128x128/8B0000/FFFFFF?text=The+Hound",
            "Petyr Baelish": "https://placehold.co/128x128/483D8B/FFFFFF?text=Littlefinger",
            "Varys": "https://placehold.co/128x128/FFFFFF/000000?text=Varys",
            
            # Casas Nobres
            "Stark": "https://placehold.co/128x128/2F4F4F/FFFFFF?text=Stark",
            "Lannister": "https://placehold.co/128x128/FF0000/FFFFFF?text=Lannister", 
            "Targaryen": "https://placehold.co/128x128/FF0000/000000?text=Targaryen",
            "Baratheon": "https://placehold.co/128x128/FFD700/000000?text=Baratheon",
            "Greyjoy": "https://placehold.co/128x128/000000/FFFFFF?text=Greyjoy",
            "Martell": "https://placehold.co/128x128/FFA500/000000?text=Martell",
            "Tyrell": "https://placehold.co/128x128/008000/FFFFFF?text=Tyrell",
            "Arryn": "https://placehold.co/128x128/0000FF/FFFFFF?text=Arryn",
            "Tully": "https://placehold.co/128x128/000080/FFFFFF?text=Tully",
            "Frey": "https://placehold.co/128x128/800080/FFFFFF?text=Frey",
            "Bolton": "https://placehold.co/128x128/8B0000/FFFFFF?text=Bolton"
        }
        
        # Tentar encontrar imagem pelo nome
        image_url = None
        for key in got_images:
            if key.lower() in name.lower():
                image_url = got_images[key]
                break
        
        # Se não encontrou, usar imagem baseada na casa (se identificável)
        if not image_url:
            house_keywords = {
                "Stark": ["stark", "winterfell", "north"],
                "Lannister": ["lannister", "cersei", "tyrion", "jaime", "casterly rock"],
                "Targaryen": ["targaryen", "daenerys", "dragonstone"],
                "Baratheon": ["baratheon", "robert", "joffrey", "stannis", "renly"],
                "Greyjoy": ["greyjoy", "theon", "yara", "iron islands"],
                "Martell": ["martell", "dorne", "oberyn"],
                "Tyrell": ["tyrell", "margaery", "highgarden"]
            }
            
            character_text = (name + " " + " ".join(character.get("aliases", []))).lower()
            for house, keywords in house_keywords.items():
                if any(keyword in character_text for keyword in keywords):
                    image_url = got_images.get(house)
                    break
        
        # Fallback genérico
        if not image_url:
            image_url = "https://placehold.co/128x128/800000/FFFFFF?text=GoT"
        
        return {
            "name": name,
            "description": f"Gênero: {character.get('gender') or 'N/A'} | Causa da morte: {character.get('died') or 'Vivo'}",
            "image_url": image_url,
            "aliases": character.get("aliases"),
            "books": books,
            "battle_power": bp,
            "raw": character
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Game of Thrones: {e}")
        return {"error": f"Erro na API Game of Thrones: {str(e)}"}

# --- SISTEMA D&D COMBINADO ---

def get_dnd_combined_character():
    """
    Gera um personagem D&D completo combinando raça, classe e magia.
    Usa o sistema de arquétipos temáticos para garantir combinações coerentes.
    """
    try:
        # Sistema de arquétipos temáticos
        DND_ARCHETYPES = {
            "Guerreiro Tribal": {
                "races": ["Dragonborn", "Half-Orc", "Orc", "Goliath", "Human"],
                "classes": ["Barbarian", "Fighter", "Ranger"],
                "spell_types": ["buff", "combat", "utility"],
                "description": "Guerreiro feroz das terras selvagens",
                "power_range": [65, 85]
            },
            "Mago Erudito": {
                "races": ["Human", "Elf", "Gnome", "Tiefling"],
                "classes": ["Wizard", "Sorcerer", "Warlock"],
                "spell_types": ["evocation", "abjuration", "divination"],
                "description": "Estudioso das artes arcanas", 
                "power_range": [60, 80]
            },
            "Ladino Astuto": {
                "races": ["Halfling", "Human", "Elf", "Half-Elf"],
                "classes": ["Rogue", "Bard", "Ranger"],
                "spell_types": ["illusion", "enchantment", "stealth"],
                "description": "Especialista em furtividade e enganação",
                "power_range": [55, 75]
            },
            "Clérigo Devoto": {
                "races": ["Human", "Dwarf", "Aasimar", "Half-Elf"],
                "classes": ["Cleric", "Paladin"],
                "spell_types": ["healing", "protection", "divine"],
                "description": "Servo fiel de uma divindade",
                "power_range": [70, 90]
            },
            "Druida da Natureza": {
                "races": ["Elf", "Human", "Firbolg"],
                "classes": ["Druid", "Ranger"],
                "spell_types": ["nature", "transmutation", "conjuration"],
                "description": "Protetor dos reinos naturais",
                "power_range": [60, 80]
            }
        }
        
        # Selecionar arquétipo aleatório
        archetype_names = list(DND_ARCHETYPES.keys())
        chosen_archetype_name = random.choice(archetype_names)
        archetype = DND_ARCHETYPES[chosen_archetype_name]
        
        # Buscar componentes compatíveis com o arquétipo
        race_data = get_dnd_race_by_preference(archetype["races"])
        class_data = get_dnd_class_by_preference(archetype["classes"])
        
        # Para classes não-mágicas, não buscar feitiço
        non_spellcasting_classes = ["Barbarian", "Fighter", "Monk", "Rogue"]
        if class_data and class_data.get("name") in non_spellcasting_classes:
            spell_data = {
                "name": "Habilidade Especial",
                "description": f"Habilidade única da classe {class_data.get('name', '')}",
                "level": 0,
                "school": "Habilidade de Classe"
            }
        else:
            spell_data = get_dnd_spells_real()  # Usar a função existente
        
        # Gerar nome temático
        character_name = generate_dnd_character_name(race_data, class_data, chosen_archetype_name)
        
        # Calcular battle power temático
        bp = calculate_dnd_character_power(race_data, class_data, spell_data, archetype["power_range"])
        
        # Adicionar placeholder para imagem
        archetype_images = {
            "Guerreiro Tribal": "https://placehold.co/128x128/8B4513/FFFFFF?text=Guerreiro",
            "Mago Erudito": "https://placehold.co/128x128/4B0082/FFFFFF?text=Mago",
            "Ladino Astuto": "https://placehold.co/128x128/2F4F4F/FFFFFF?text=Ladino", 
            "Clérigo Devoto": "https://placehold.co/128x128/FFD700/000000?text=Clérigo",
            "Druida da Natureza": "https://placehold.co/128x128/008000/FFFFFF?text=Druida"
        }
        
        image_url = archetype_images.get(chosen_archetype_name)
        
        return {
            "name": character_name,
            "description": archetype["description"],
            "image_url": image_url,
            "race": race_data,
            "class": class_data,
            "spell": spell_data,
            "archetype": chosen_archetype_name,
            "universe": "D&D Character",
            "battle_power": bp,
            "is_combined": True,
            "raw": {
                "race": race_data.get("raw") if race_data else None,
                "class": class_data.get("raw") if class_data else None,
                "spell": spell_data.get("raw") if isinstance(spell_data, dict) and "raw" in spell_data else spell_data
            }
        }
        
    except Exception as e:
        logging.error(f"Erro ao criar personagem D&D combinado: {e}")
        # Fallback: retornar componentes separados
        return get_dnd_character_fallback()

def get_dnd_race_by_preference(preferred_races):
    """
    Tenta buscar uma raça preferida, com fallback para qualquer raça.
    """
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            race_data = get_dnd_races_real()
            if race_data and not race_data.get("error"):
                race_name = race_data.get("name", "")
                if race_name in preferred_races:
                    return race_data
                elif attempt == max_attempts - 1:  # Última tentativa
                    return race_data
        except Exception as e:
            logging.warning(f"Tentativa {attempt + 1} falhou para raça: {e}")
    
    # Fallback
    return {"name": "Human", "description": "Raça humana versátil", "traits": ["Versatile"]}

def get_dnd_class_by_preference(preferred_classes):
    """
    Tenta buscar uma classe preferida, com fallback para qualquer classe.
    """
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            class_data = get_dnd_classes_real()
            if class_data and not class_data.get("error"):
                class_name = class_data.get("name", "")
                if class_name in preferred_classes:
                    return class_data
                elif attempt == max_attempts - 1:  # Última tentativa
                    return class_data
        except Exception as e:
            logging.warning(f"Tentativa {attempt + 1} falhou para classe: {e}")
    
    # Fallback
    return {"name": "Fighter", "description": "Especialista em combate", "hit_die": 10}

def generate_dnd_character_name(race_data, class_data, archetype):
    """
    Gera um nome temático para o personagem D&D.
    """
    race_name = race_data.get("name", "Aventureiro") if race_data else "Aventureiro"
    class_name = class_data.get("name", "") if class_data else ""
    
    name_templates = {
        "Guerreiro Tribal": ["Grommash", "Thrall", "Korgath", "Durotan", "Hakar", "Zuljin"],
        "Mago Erudito": ["Eldrin", "Alistair", "Merlin", "Gandalf", "Raistlin", "Elminster"],
        "Ladino Astuto": ["Garrett", "Locke", "Sly", "Raven", "Whisper", "Shadow"],
        "Clérigo Devoto": ["Tyrion", "Anduin", "Uther", "Alonsus", "Faol", "Benedictus"],
        "Druida da Natureza": ["Malfurion", "Cenarius", "Hamuul", "Naralex", "Broll", "Fandral"]
    }
    
    names = name_templates.get(archetype, ["Aelwyn", "Baelin", "Corwin", "Darian"])
    random_name = random.choice(names)
    
    return f"{random_name}, o {race_name} {class_name}"

def calculate_dnd_character_power(race_data, class_data, spell_data, power_range):
    """
    Calcula o poder de batalha balanceado para o personagem D&D.
    """
    min_power, max_power = power_range
    base_power = (min_power + max_power) // 2
    
    # Bônus de raça
    race_bonus = {
        "Human": 5, "Elf": 3, "Dwarf": 4, "Halfling": 2,
        "Half-Orc": 6, "Gnome": 1, "Tiefling": 4, "Dragonborn": 5,
        "Half-Elf": 3, "Orc": 6, "Goliath": 5, "Aasimar": 4, "Firbolg": 3
    }
    
    race_name = race_data.get("name", "") if race_data else ""
    base_power += race_bonus.get(race_name, 0)
    
    # Bônus de classe
    class_bonus = {
        "Barbarian": 8, "Fighter": 7, "Paladin": 9, "Ranger": 6,
        "Rogue": 5, "Wizard": 4, "Sorcerer": 5, "Warlock": 5,
        "Cleric": 7, "Druid": 6, "Monk": 6, "Bard": 4
    }
    
    class_name = class_data.get("name", "") if class_data else ""
    base_power += class_bonus.get(class_name, 0)
    
    # Bônus de magia
    if spell_data and isinstance(spell_data, dict):
        spell_level = spell_data.get("level", 0)
        if isinstance(spell_level, str):
            try:
                spell_level = int(spell_level)
            except:
                spell_level = 0
        base_power += spell_level * 3
    
    # Variação controlada
    variation = random.randint(-5, 5)
    final_power = base_power + variation
    
    return max(30, min(100, final_power))

def get_dnd_character_fallback():
    """
    Fallback para quando o sistema combinado falha.
    """
    return {
        "name": "Eldrin, o Elfo Mago",
        "description": "Um estudioso das artes arcanas em busca de conhecimento",
        "race": {"name": "Elf", "description": "Raça élfica graciosa e longeva", "traits": ["Darkvision", "Keen Senses"]},
        "class": {"name": "Wizard", "description": "Mestre das artes arcanas", "hit_die": 6},
        "spell": {"name": "Fireball", "description": "Uma bola de fogo que explode com força devastadora", "level": 3},
        "archetype": "Mago Erudito",
        "universe": "D&D Character", 
        "battle_power": 75,
        "is_combined": True,
        "is_fallback": True
    }

# --- ORGANIZAÇÃO DAS APIS POR FAIXA ETÁRIA (ATUALIZADA) ---
APIS_LIVRE = {
    "Pokemon": get_random_pokemon_details,
    "Rick and Morty": get_random_rick_and_morty_character_real,
    "Star Wars Character": get_random_star_wars_people_real,
    "D&D Race": get_dnd_races_real,
    "D&D Class": get_dnd_classes_real,
    "D&D Spell": get_dnd_spells_real,
    "D&D Character": get_dnd_combined_character,
    "Dragon Ball": get_random_dragonball_character_real,
    "Studio Ghibli": get_random_ghibli_film_real,
    "Amiibo": get_random_amiibo_real,
    "NASA APOD": lambda: get_nasa_apod(NASA_API_KEY),
    "RAWG Games": lambda: get_random_rawg_game("default"),
    "Digimon": get_random_digimon_real,
    "Superhero": get_random_superhero,
    "One Piece": get_random_one_piece_character,
    "Greek Gods": get_random_greek_mythology_character,
    "Magic The Gathering": get_random_magic_the_gathering_card,
    "Astronauts": get_random_astronaut,
    "Historical Figures": get_random_historical_figure,
    "Roblox": get_random_roblox_character,
    "Minecraft": get_random_minecraft_mob,
    "NASA NEO": get_nasa_neo_feed,
    "NASA Small Bodies": get_nasa_sbdb_object,
    "NASA Fireballs": get_nasa_fireball_data,
    "NASA Scout": get_nasa_scout_data,
}

APIS_13_ANOS = {
    **APIS_LIVRE,
    "Game of Thrones": get_random_got_character_real,
    "Valorant Agent": get_random_valorant_agent,
    "Naruto Character": get_random_naruto_character_real,
    "Street Fighter": get_random_street_fighter_character,
}

APIS_18_ANOS = {
    **APIS_13_ANOS,
    "Marvel Character": get_random_marvel_character,
}

# Dicionário de rotas dinâmicas
DYNAMIC_API_MAP = {
    "pokemon": get_random_pokemon_details,
    "rickandmorty": get_random_rick_and_morty_character_real,
    "starwars-character": get_random_star_wars_people_real,
    "dnd-race": get_dnd_races_real,
    "dnd-class": get_dnd_classes_real,
    "dnd-spell": get_dnd_spells_real,
    "dnd-character": get_dnd_combined_character,
    "dragonball": get_random_dragonball_character_real,
    "valorant": get_random_valorant_agent,
    "naruto": get_random_naruto_character_real,
    "ghibli": get_random_ghibli_film_real,
    "amiibo": get_random_amiibo_real,
    "nasa-apod": lambda: get_nasa_apod(NASA_API_KEY),
    "got": get_random_got_character_real,
    "rawg": lambda: get_random_rawg_game("default"),
    "rawg-latest": lambda: get_random_rawg_game("latest"),
    "rawg-top-rated": lambda: get_random_rawg_game("top-rated"),
    "rawg-retro": lambda: get_random_rawg_game("retro"),
    "marvel": get_random_marvel_character,
    "digimon": get_random_digimon_real,
    "superhero": get_random_superhero,
    "onepiece": get_random_one_piece_character,
    "greekgods": get_random_greek_mythology_character,
    "streetfighter": get_random_street_fighter_character,
    "mtg": get_random_magic_the_gathering_card,
    "astronauts": get_random_astronaut,
    "history": get_random_historical_figure,
    "roblox": get_random_roblox_character,
    "minecraft": get_random_minecraft_mob,
    "nasa-neo": get_nasa_neo_feed,
    "nasa-sbdb": get_nasa_sbdb_object,
    "nasa-fireball": get_nasa_fireball_data,
    "nasa-scout": get_nasa_scout_data,
}

# --- ROTAS DA APLICAÇÃO ---
@app.route('/')
def home():
    """Renderiza a página inicial do gerador de crossover."""
    return render_template('index.html')

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de health check para verificar se a API está rodando."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "apis_available": len(DYNAMIC_API_MAP),
        "flask_version": "3.1.2",
        "cors_enabled": True
    }), 200

@app.route('/api/vision', methods=['POST'])
def handle_vision_request():
    """Processa imagens usando a API do Gemini Vision."""
    logging.info("Received a POST request at /api/vision")
    
    # Verificar se a chave da API está configurada
    if not API_KEY:
        return jsonify({"error": "GEMINI_API_KEY não configurada"}), 500
        
    try:
        data = request.get_json()
        if not data:
            logging.error("Request body is empty or not a valid JSON.")
            return jsonify({"error": "Request body cannot be empty"}), 400
    except Exception as e:
        logging.error(f"Failed to parse JSON: {e}")
        return jsonify({"error": "Invalid JSON format"}), 400

    base64_image_data = data.get('base64ImageData')
    prompt_text = data.get('prompt')

    if not base64_image_data:
        logging.error("Missing 'base64ImageData' field.")
        return jsonify({"error": "Missing 'base64ImageData' in the request body"}), 400
    if not prompt_text:
        logging.error("Missing 'prompt' field.")
        return jsonify({"error": "Missing 'prompt' in the request body"}), 400

    try:
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": prompt_text},
                        {
                            "inlineData": {
                                "mimeType": "image/png",
                                "data": base64_image_data
                            }
                        }
                    ]
                }
            ],
            "systemInstruction": {
                "parts": [{"text": "You are a helpful assistant that describes images."}]
            }
        }

        headers = {'Content-Type': 'application/json'}
        response = requests.post(f"{GEMINI_API_URL}?key={API_KEY}", json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        result = response.json()
        text = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', 'Não foi possível gerar uma descrição.')
        return jsonify({"description": text}), 200

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao chamar a API do Gemini: {e}")
        return jsonify({"error": "Erro ao processar a imagem. Verifique a chave da API e a conexão."}), 500
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
        return jsonify({"error": "An internal server error occurred"}), 500

@app.route("/api/<api_name>/random", methods=["GET"])
def get_random_item_from_api(api_name):
    """
    Endpoint dinâmico para buscar um item aleatório de qualquer API.
    """
    api_func = DYNAMIC_API_MAP.get(api_name)
    if not api_func:
        return jsonify({"error": f"API '{api_name}' não encontrada."}), 404

    try:
        item = api_func()
        if item is None:
            return jsonify({"error": f"Não foi possível obter um item da API {api_name}."}), 500
        
        # Adicionar metadados à resposta
        if isinstance(item, dict):
            item["_metadata"] = {
                "api_name": api_name,
                "timestamp": datetime.now().isoformat(),
                "universe": api_name.replace('-', ' ').title()
            }
            
        return jsonify(item), 200
    except Exception as e:
        logging.error(f"Erro ao chamar a API '{api_name}': {e}")
        return jsonify({"error": f"Ocorreu um erro ao obter o item da API {api_name}. Por favor, tente novamente."}), 500

@app.route("/api/available-apis", methods=["GET"])
def get_available_apis():
    """Retorna a lista de APIs disponíveis."""
    return jsonify({
        "apis": list(DYNAMIC_API_MAP.keys()),
        "total": len(DYNAMIC_API_MAP),
        "age_categories": {
            "livre": len(APIS_LIVRE),
            "13_anos": len(APIS_13_ANOS),
            "18_anos": len(APIS_18_ANOS)
        }
    }), 200

# --- Rotas Digimon específicas ---
@app.route("/api/digimon/by-level/<level>", methods=["GET"])
def get_digimon_by_level_endpoint(level):
    valid_levels = ["Fresh", "In-Training", "Rookie", "Champion", "Ultimate", "Mega"]
    if level not in valid_levels:
        return jsonify({"error": f"Nível '{level}' inválido. Níveis válidos: {', '.join(valid_levels)}"}), 400
    try:
        digimon = get_digimon_by_level(level)
        if digimon:
            return jsonify(digimon), 200
        else:
            return jsonify({"error": f"Nenhum Digimon encontrado para o nível {level}"}), 404
    except Exception as e:
        logging.error(f"Erro ao buscar Digimon por nível {level}: {e}")
        return jsonify({"error": "Erro interno do servidor"}), 500

@app.route("/api/digimon/battle-stats/<int:digimon_id>", methods=["GET"])
def get_digimon_battle_stats(digimon_id):
    try:
        digimon = get_digimon_details(digimon_id)
        if not digimon:
            return jsonify({"error": "Digimon não encontrado"}), 404

        level_power = {
            "Fresh": 10,
            "In-Training": 20,
            "Rookie": 40,
            "Champion": 60,
            "Ultimate": 80,
            "Mega": 100
        }

        levels = [lvl.get("level", "") for lvl in digimon.get("levels", [])] if digimon.get("levels") else []
        base_power = max([level_power.get(level, 0) for level in levels], default=0)
        type_bonus = len(digimon.get("types", [])) * 5
        attribute_bonus = len(digimon.get("attributes", [])) * 3
        total_power = base_power + type_bonus + attribute_bonus

        battle_stats = {
            "name": digimon.get("name"),
            "battle_power": total_power,
            "levels": levels,
            "primary_type": digimon.get("types", [{}])[0].get("type", "Unknown") if digimon.get("types") else "Unknown",
            "primary_attribute": digimon.get("attributes", [{}])[0].get("attribute", "Unknown") if digimon.get("attributes") else "Unknown",
            "image_url": digimon.get("images", [{}])[0].get("href") if digimon.get("images") else None
        }
        return jsonify(battle_stats), 200
    except Exception as e:
        logging.error(f"Erro ao calcular stats de batalha do Digimon {digimon_id}: {e}")
        return jsonify({"error": "Erro ao calcular stats"}), 500

# --- Rotas de Crossover ---
@app.route("/api/crossover/by-universe/<universe_name>", methods=["GET"])
def get_crossover_by_universe(universe_name):
    apis_map = {**APIS_LIVRE, **APIS_13_ANOS, **APIS_18_ANOS}
    universe_name = requests.utils.unquote(universe_name)
    if universe_name not in apis_map:
        return jsonify({"error": f"Universo '{universe_name}' não encontrado."}), 404

    api1_func = apis_map[universe_name]
    api_list = list(apis_map.keys())

    api2_name = random.choice(api_list)
    while api2_name == universe_name:
        api2_name = random.choice(api_list)
    api2_func = apis_map[api2_name]

    try:
        item1 = api1_func()
        item2 = api2_func()
        if item1 and item2:
            return jsonify({
                "crossover_data": {
                    "universe1": universe_name, 
                    "universe2": api2_name, 
                    "item1": item1, 
                    "item2": item2
                }
            }), 200
    except Exception as e:
        logging.error(f"Erro ao gerar crossover entre '{universe_name}' e '{api2_name}': {e}")
        return jsonify({"error": "Não foi possível gerar um crossover. Algumas APIs podem estar offline."}), 500

    return jsonify({"error": "Não foi possível gerar um crossover. Os itens não foram encontrados."}), 500

@app.route("/api/crossover/random", methods=["GET"])
def get_random_crossover_default():
    return get_random_crossover_by_age(18)

@app.route("/api/crossover/random/<int:age>", methods=["GET"])
def get_random_crossover_by_age(age):
    if age < 13:
        api_list = APIS_LIVRE
    elif 13 <= age < 18:
        api_list = APIS_13_ANOS
    else:
        api_list = APIS_18_ANOS

    if not api_list:
        return jsonify({"error": "Nenhuma API disponível para esta faixa etária."}), 404

    api_names = list(api_list.keys())
    if len(api_names) < 2:
        return jsonify({"error": "Não há APIs suficientes para um crossover nesta faixa etária."}), 500

    MAX_ATTEMPTS = 5
    for attempt in range(MAX_ATTEMPTS):
        try:
            api1_name = random.choice(api_names)
            api2_name = random.choice(api_names)
            while api1_name == api2_name:
                api2_name = random.choice(api_names)

            api1_func = api_list[api1_name]
            api2_func = api_list[api2_name]

            item1 = api1_func()
            item2 = api2_func()

            if item1 and item2:
                return jsonify({
                    "crossover_data": {
                        "universe1": api1_name, 
                        "universe2": api2_name, 
                        "item1": item1, 
                        "item2": item2
                    }
                }), 200
        except Exception as e:
            logging.error(f"Tentativa {attempt + 1}/{MAX_ATTEMPTS} falhou: {e}")
            continue

    return jsonify({"error": "Não foi possível obter um crossover após várias tentativas. Algumas APIs podem estar offline."}), 500

# --- Error Handlers ---
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint não encontrado"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Erro interno do servidor"}), 500

@app.route('/favicon.ico')
def favicon():
    return '', 204

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug_mode = os.environ.get("FLASK_DEBUG", "False").lower() == "true"
    
    logging.info(f"Iniciando servidor na porta {port} (debug: {debug_mode})")
    logging.info(f"Total de APIs disponíveis: {len(DYNAMIC_API_MAP)}")
    logging.info(f"Flask version: 3.1.2, Flask-CORS: 6.0.1")
    
    app.run(host="0.0.0.0", port=port, debug=debug_mode)