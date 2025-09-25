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
SUPERHERO_API_KEY = os.environ.get("SUPERHERO_API_KEY")

# URL do endpoint da API do Gemini para texto e visão
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"

# Timeout padrão para requests externas
DEFAULT_TIMEOUT = 10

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

# --- Funções de API integradas (corrigidas) ---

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
            "image_url": None,
            "homeworld": homeworld_name,
            "mass": mass,
            "battle_power": bp,
            "raw": person
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Star Wars People: {e}")
        return {"error": f"Erro na API Star Wars: {str(e)}"}

def get_random_got_character_real():
    """
    Busca um personagem aleatório real da API de Gelo e Fogo.
    """
    try:
        random_id = random.randint(1, 2138)
        character = safe_get(f"https://anapioficeandfire.com/api/characters/{random_id}")
        if not character:
            return {"error": "Nenhum personagem de Game of Thrones encontrado"}
        books = character.get("books", []) or []
        bp = len(books) * 10 + (0 if character.get("died") else 20)
        name = character.get("name") or (character.get("aliases") and character.get("aliases")[0]) or "Desconhecido"

        return {
            "name": name,
            "description": f"Gênero: {character.get('gender') or 'N/A'} | Causa da morte: {character.get('died') or 'Vivo'}",
            "image_url": None,
            "aliases": character.get("aliases"),
            "books": books,
            "battle_power": bp,
            "raw": character
        }
    except Exception as e:
        logging.error(f"Erro ao obter dados de Game of Thrones: {e}")
        return {"error": f"Erro na API Game of Thrones: {str(e)}"}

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
            return {"name": r.get("name"), "description": "Raça (detalhes indisponíveis).", "image_url": None}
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
            return {"name": c.get("name"), "description": "Classe (detalhes indisponíveis)."}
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
            return {"name": s.get("name"), "description": "Feitiço (detalhes indisponíveis)."}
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

def get_random_rawg_game():
    """
    Busca um jogo aleatório da API RAWG - CORRIGIDA
    """
    if not RAWG_API_KEY:
        return {"error": "RAWG_API_KEY não está configurada."}
    
    try:
        # Parâmetros para buscar jogos populares
        params = {
            "key": RAWG_API_KEY,
            "page_size": 40,
            "page": random.randint(1, 10),  # Primeiras páginas têm jogos mais populares
            "ordering": "-rating",  # Ordenar por avaliação
            "metacritic": "50,100"  # Jogos com avaliação decente
        }
        
        resp = safe_get("https://api.rawg.io/api/games", params=params)
        
        if not resp:
            return {"error": "Não foi possível conectar à API RAWG"}
            
        results = resp.get('results', [])
        if not results:
            return {"error": "Nenhum jogo encontrado"}
            
        # Escolher um jogo aleatório
        game = random.choice(results)
        
        # Extrair informações
        name = game.get("name", "Jogo desconhecido")
        released = game.get("released", "Data desconhecida")
        background_image = game.get("background_image")
        
        genres = [genre.get("name") for genre in game.get("genres", [])[:3]]
        platforms = [platform.get("platform", {}).get("name") 
                    for platform in game.get("platforms", [])[:3] 
                    if platform.get("platform")]
        
        metacritic = game.get("metacritic")
        rating = game.get("rating")
        
        # Calcular battle power
        bp = None
        if metacritic:
            bp = metacritic
        elif rating:
            bp = rating * 20
        else:
            bp = random.randint(60, 95)
        
        return {
            "name": name,
            "description": f"Lançamento: {released} | Gêneros: {', '.join(genres) if genres else 'N/A'}",
            "image_url": background_image,
            "genres": genres,
            "platforms": platforms,
            "metacritic": metacritic,
            "rating": rating,
            "released": released,
            "battle_power": bp,
            "raw": game
        }
        
    except Exception as e:
        logging.error(f"Erro ao obter dados da RAWG: {e}")
        return {"error": f"Erro na API RAWG: {str(e)}"}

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

# --- Organização das APIs por faixa etária (atualizado) ---
app = Flask(__name__)
CORS(app)

APIS_LIVRE = {
    "Pokemon": get_random_pokemon_details,
    "Rick and Morty": get_random_rick_and_morty_character_real,
    "Star Wars Character": get_random_star_wars_people_real,
    "D&D Race": get_dnd_races_real,
    "D&D Class": get_dnd_classes_real,
    "D&D Spell": get_dnd_spells_real,
    "Dragon Ball": get_random_dragonball_character_real,
    "Studio Ghibli": get_random_ghibli_film_real,
    "Amiibo": get_random_amiibo_real,
    "NASA APOD": lambda: get_nasa_apod(NASA_API_KEY),
    "RAWG Games": get_random_rawg_game,
    "Digimon": get_random_digimon_real,
    "Superhero": get_random_superhero,  # NOVA API
}

APIS_13_ANOS = {
    **APIS_LIVRE,
    "Game of Thrones": get_random_got_character_real,
    "Valorant Agent": get_random_valorant_agent,
    "Naruto Character": get_random_naruto_character_real,
}

APIS_18_ANOS = {
    **APIS_13_ANOS,
    "Marvel Character": get_random_marvel_character,
}

# Dicionário de rotas dinâmicas com chaves amigáveis para frontend
DYNAMIC_API_MAP = {
    "pokemon": get_random_pokemon_details,
    "rickandmorty": get_random_rick_and_morty_character_real,
    "starwars-character": get_random_star_wars_people_real,
    "dnd-race": get_dnd_races_real,
    "dnd-class": get_dnd_classes_real,
    "dnd-spell": get_dnd_spells_real,
    "dragonball": get_random_dragonball_character_real,
    "valorant": get_random_valorant_agent,
    "naruto": get_random_naruto_character_real,
    "ghibli": get_random_ghibli_film_real,
    "amiibo": get_random_amiibo_real,
    "nasa-apod": lambda: get_nasa_apod(NASA_API_KEY),
    "got": get_random_got_character_real,
    "rawg": get_random_rawg_game,
    "marvel": get_random_marvel_character,
    "digimon": get_random_digimon_real,
    "superhero": get_random_superhero,  # NOVA ROTA
}

# --- Rotas da aplicação ---
@app.route('/')
def home():
    """Renderiza a página inicial do gerador de crossover."""
    return render_template('index.html')

@app.route('/api/vision', methods=['POST'])
def handle_vision_request():
    logging.info("Received a POST request at /api/vision")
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
        response = requests.post(f"{GEMINI_API_URL}?key={API_KEY}", json=payload, headers=headers, timeout=10)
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
        return jsonify(item), 200
    except Exception as e:
        logging.error(f"Erro ao chamar a API '{api_name}': {e}")
        return jsonify({"error": f"Ocorreu um erro ao obter o item da API {api_name}. Por favor, tente novamente."}), 500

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

# --- Rotas de Crossover (mantidas) ---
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
            return jsonify({"crossover_data": {"universe1": universe_name, "universe2": api2_name, "item1": item1, "item2": item2}}), 200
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
                return jsonify({"crossover_data": {"universe1": api1_name, "universe2": api2_name, "item1": item1, "item2": item2}}), 200
        except Exception as e:
            logging.error(f"Tentativa {attempt + 1}/{MAX_ATTEMPTS} falhou: {e}")
            continue

    return jsonify({"error": "Não foi possível obter um crossover após várias tentativas. Algumas APIs podem estar offline."}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)