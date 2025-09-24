import os
import requests
import random
import base64
import logging
import hashlib
import time
import re
from datetime import datetime, timedelta # Adicionado 'timedelta'
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

# Configure advanced logging
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api_debug.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Carrega as variáveis do arquivo .env
load_dotenv()

# --- Variáveis de Ambiente ---
NASA_API_KEY = os.environ.get("NASA_API_KEY")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
RAWG_API_KEY = os.environ.get("RAWG_API_KEY")
MARVEL_PUBLIC_KEY = os.environ.get("MARVEL_PUBLIC_KEY")
MARVEL_PRIVATE_KEY = os.environ.get("MARVEL_PRIVATE_KEY")

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"

# --- FUNÇÕES UTILITÁRIAS ---
def extract_keywords(text, max_words=5):
    """Extrai palavras-chave de um texto"""
    if not text:
        return []
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    return sorted(word_freq, key=word_freq.get, reverse=True)[:max_words]

def calculate_comprehensive_power(data, universe):
    """Calcula poder de batalha baseado no universo e dados"""
    power_rules = {
        'Pokemon': lambda d: sum(d.get('detailed_info', {}).get('stats', {}).values()) if d.get('detailed_info', {}).get('stats') else 500,
        'Rick and Morty': lambda d: d.get('detailed_info', {}).get('episode_count', 0) * 15 + (150 if 'Alive' in str(d.get('detailed_info', {}).get('status')) else 75),
        'Dragon Ball': lambda d: d.get('detailed_info', {}).get('max_ki', 0) or d.get('detailed_info', {}).get('ki', 0) or 8000,
        'Valorant Agent': lambda d: len(d.get('detailed_info', {}).get('abilities', [])) * 30 + 200,
        'Naruto Character': lambda d: len(d.get('detailed_info', {}).get('jutsu', [])) * 25 + len(d.get('detailed_info', {}).get('affiliations', [])) * 20,
        'Marvel Character': lambda d: d.get('detailed_info', {}).get('comics_available', 0) * 3 + d.get('detailed_info', {}).get('series_available', 0) * 4,
        'Star Wars Character': lambda d: (int(d.get('detailed_info', {}).get('mass', 0)) if str(d.get('detailed_info', {}).get('mass', '0')).isdigit() else 70) * 10,
        'NASA APOD': lambda d: len(d.get('description', '').split()) * 2,
        'RAWG Game': lambda d: (d.get('detailed_info', {}).get('rating', 0) * 25) + (d.get('detailed_info', {}).get('metacritic', 0) or 0),
        'Studio Ghibli': lambda d: int(d.get('detailed_info', {}).get('rt_score', 0)) * 2,
    }
    
    calculator = power_rules.get(universe, lambda d: random.randint(50, 1000))
    return min(calculator(data), 10000)  # Cap at 10000

# --- FUNÇÕES DE API MELHORADAS ---

def get_random_pokemon_enhanced():
    """Pokémon com stats completos, tipos, habilidades, etc."""
    try:
        total_pokemon = 1025
        random_id = random.randint(1, total_pokemon)
        
        response = requests.get(f"https://pokeapi.co/api/v2/pokemon/{random_id}", timeout=10)
        response.raise_for_status()
        pokemon_data = response.json()
        
        # Busca espécie para descrição
        species_response = requests.get(f"https://pokeapi.co/api/v2/pokemon-species/{random_id}", timeout=10)
        species_data = species_response.json() if species_response.ok else {}
        
        # Descrição em português
        description_pt = next((flavor['flavor_text'].replace('\n', ' ') 
                               for flavor in species_data.get('flavor_text_entries', []) 
                               if flavor['language']['name'] == 'pt'), None)
        
        # Processa stats
        stats = {stat['stat']['name']: stat['base_stat'] for stat in pokemon_data['stats']}
        types = [t['type']['name'] for t in pokemon_data['types']]
        abilities = [a['ability']['name'] for a in pokemon_data['abilities']]
        
        return {
            "name": pokemon_data['name'].capitalize(),
            "description": description_pt or f"Pokémon {', '.join(types)} tipo. #{random_id}",
            "image_url": pokemon_data['sprites']['other']['official-artwork']['front_default'],
            "detailed_info": {
                "id": random_id,
                "types": types,
                "abilities": abilities,
                "stats": stats,
                "height": f"{pokemon_data['height'] / 10}m",
                "weight": f"{pokemon_data['weight'] / 10}kg",
                "base_experience": pokemon_data.get('base_experience', 'N/A'),
                "moves_available": len(pokemon_data.get('moves', [])),
                "official_artwork": pokemon_data['sprites']['other']['official-artwork']['front_default']
            },
            "source": "PokeAPI",
            "universe": "Pokemon"
        }
    except Exception as e:
        logger.error(f"Erro PokeAPI: {e}")
        return None

def get_random_rick_and_morty_enhanced():
    """Rick and Morty com localização, episódios, etc."""
    try:
        # Primeiro busca o total de personagens
        response = requests.get("https://rickandmortyapi.com/api/character", timeout=10)
        response.raise_for_status()
        total_characters = response.json()['info']['count']
        
        # Busca personagem aleatório diretamente por ID
        random_id = random.randint(1, total_characters)
        char_response = requests.get(f"https://rickandmortyapi.com/api/character/{random_id}", timeout=10)
        char_response.raise_for_status()
        character = char_response.json()
        
        return {
            "name": character['name'],
            "description": f"{character['species']} - {character['status']} | Origem: {character['origin']['name']}",
            "image_url": character['image'],
            "detailed_info": {
                "id": character['id'],
                "species": character['species'],
                "status": character['status'],
                "gender": character['gender'],
                "origin": character['origin']['name'],
                "location": character['location']['name'],
                "episode_count": len(character['episode']),
                "first_seen": f"Episódio {character['episode'][0].split('/')[-1]}" if character['episode'] else 'N/A',
                "dimension": "Desconhecida"  # API não fornece diretamente
            },
            "source": "Rick and Morty API",
            "universe": "Rick and Morty"
        }
    except Exception as e:
        logger.error(f"Erro Rick and Morty API: {e}")
        return None

def get_random_dragonball_enhanced():
    """Dragon Ball com transformações, técnicas, etc."""
    try:
        response = requests.get("https://dragonball-api.com/api/characters?limit=100", timeout=10)
        response.raise_for_status()
        data = response.json()
        characters = data.get('items', []) if 'items' in data else data
        
        if not characters:
            return None
            
        character = random.choice(characters)
        char_id = character.get('id')
        
        # Busca detalhes específicos se possível
        details = {}
        if char_id:
            try:
                details_response = requests.get(f"https://dragonball-api.com/api/characters/{char_id}", timeout=10)
                if details_response.ok:
                    details = details_response.json()
            except:
                pass  # Ignora erro nos detalhes
        
        return {
            "name": character.get('name', 'Unknown'),
            "description": f"Raça: {character.get('race', 'N/A')} | Ki: {character.get('ki', 'N/A')}",
            "image_url": character.get('image'),
            "detailed_info": {
                "id": char_id,
                "race": character.get('race'),
                "gender": character.get('gender'),
                "ki": character.get('ki'),
                "max_ki": character.get('maxKi'),
                "affiliation": character.get('affiliation'),
                "description": character.get('description'),
                "transformations": details.get('transformations', []),
                "techniques": details.get('techniques', [])
            },
            "source": "Dragon Ball API",
            "universe": "Dragon Ball"
        }
    except Exception as e:
        logger.error(f"Erro Dragon Ball API: {e}")
        return None

def get_random_valorant_agent_enhanced():
    """Valorant com habilidades detalhadas, role, etc."""
    try:
        response = requests.get("https://valorant-api.com/v1/agents?isPlayableCharacter=true", timeout=10)
        response.raise_for_status()
        agents = response.json().get('data', [])
        
        if not agents:
            return None

        agent = random.choice(agents)
        
        # Processa habilidades
        abilities = []
        for ability in agent.get('abilities', []):
            if ability.get('displayIcon'):
                abilities.append({
                    'name': ability['displayName'],
                    'description': ability.get('description', ''),
                    'icon': ability['displayIcon']
                })
        
        return {
            "name": agent['displayName'],
            "description": agent.get('description', 'Agente tático de Valorant'),
            "image_url": agent.get('fullPortrait'),
            "detailed_info": {
                "id": agent.get('uuid'),
                "role": agent.get('role', {}).get('displayName', 'N/A'),
                "abilities": abilities,
                "role_icon": agent.get('role', {}).get('displayIcon'),
                "background": agent.get('background'),
                "is_playable": agent.get('isPlayableCharacter', True),
                "ability_count": len(abilities)
            },
            "source": "Valorant API",
            "universe": "Valorant Agent"
        }
    except Exception as e:
        logger.error(f"Erro Valorant API: {e}")
        return None

def get_random_naruto_character_enhanced():
    """Naruto com jutsus, afiliações, etc."""
    try:
        response = requests.get("https://dattebayo-api.onrender.com/characters", timeout=10)
        response.raise_for_status()
        data = response.json()
        characters = data.get("characters", [])
        
        if not characters:
            return None
            
        character = random.choice(characters)
        
        # Processa dados do personagem
        clan = ", ".join(character.get("clan", [])) if isinstance(character.get("clan"), list) else character.get("clan", "N/A")
        affiliation = ", ".join(character.get("affiliation", [])) if isinstance(character.get("affiliation"), list) else character.get("affiliation", "N/A")
        jutsus = character.get("jutsu", [])[:5] if character.get("jutsu") else []
        
        return {
            "name": character.get("name", "Unknown"),
            "description": f"Clã: {clan} | Afiliação: {affiliation}",
            "image_url": character.get("images", [None])[0] if character.get("images") else None,
            "detailed_info": {
                "id": character.get("id"),
                "clan": clan,
                "affiliations": character.get("affiliation", []),
                "classification": character.get("classification", "N/A"),
                "team": character.get("team", "N/A"),
                "birthdate": character.get("birthdate", "N/A"),
                "sex": character.get("sex", "N/A"),
                "jutsu": jutsus,
                "nature_types": character.get("natureType", [])
            },
            "source": "Dattebayo API",
            "universe": "Naruto Character"
        }
    except Exception as e:
        logger.error(f"Erro Naruto API: {e}")
        return None

def get_random_marvel_character_enhanced():
    """Marvel com comics, séries, histórias completas."""
    if not MARVEL_PUBLIC_KEY or not MARVEL_PRIVATE_KEY:
        return {"error": "Chaves da API da Marvel não configuradas."}
    
    try:
        ts = str(time.time())
        hash_string = hashlib.md5((ts + MARVEL_PRIVATE_KEY + MARVEL_PUBLIC_KEY).encode()).hexdigest()
        
        # Busca personagem aleatório
        offset = random.randint(0, 1500)
        response = requests.get(
            "https://gateway.marvel.com:443/v1/public/characters",
            params={
                'ts': ts,
                'apikey': MARVEL_PUBLIC_KEY,
                'hash': hash_string,
                'limit': 1,
                'offset': offset
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        character = data['data']['results'][0]
        
        return {
            "name": character['name'],
            "description": character.get('description', 'Personagem do Universo Marvel'),
            "image_url": f"{character['thumbnail']['path']}/portrait_uncanny.{character['thumbnail']['extension']}",
            "detailed_info": {
                "id": character['id'],
                "comics_available": character['comics']['available'],
                "series_available": character['series']['available'],
                "stories_available": character['stories']['available'],
                "events_available": character['events']['available'],
                "modified": character['modified'],
                "resource_uri": character['resourceURI'],
                "urls": character.get('urls', [])
            },
            "source": "Marvel API",
            "universe": "Marvel Character"
        }
    except Exception as e:
        logger.error(f"Erro Marvel API: {e}")
        return None

def get_nasa_apod_enhanced():
    """NASA APOD com dados astronômicos detalhados."""
    if not NASA_API_KEY:
        return {"error": "NASA_API_KEY não configurada."}
    
    try:
        # Tenta buscar APOD de data aleatória (últimos 5 anos)
        days_back = random.randint(0, 1825)  # 5 anos
        random_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        response = requests.get(
            f"https://api.nasa.gov/planetary/apod",
            params={'api_key': NASA_API_KEY, 'date': random_date, 'thumbs': True},
            timeout=10
        )
        
        if response.status_code == 400:
            # Se data inválida, usa APOD atual
            response = requests.get(
                f"https://api.nasa.gov/planetary/apod",
                params={'api_key': NASA_API_KEY, 'thumbs': True},
                timeout=10
            )
        
        response.raise_for_status()
        apod_data = response.json()
        
        # Processa URL da mídia
        image_url = apod_data.get('url')
        if apod_data.get('media_type') == 'video':
            image_url = apod_data.get('thumbnail_url', image_url)
        
        return {
            "name": apod_data['title'],
            "description": apod_data['explanation'][:250] + "..." if len(apod_data['explanation']) > 250 else apod_data['explanation'],
            "image_url": image_url,
            "detailed_info": {
                "date": apod_data['date'],
                "media_type": apod_data.get('media_type', 'image'),
                "hd_url": apod_data.get('hdurl'),
                "copyright": apod_data.get('copyright', 'NASA'),
                "keywords": extract_keywords(apod_data['explanation']),
                "concepts": extract_keywords(apod_data['explanation'], 8)
            },
            "source": "NASA API",
            "universe": "NASA APOD"
        }
    except Exception as e:
        logger.error(f"Erro NASA APOD: {e}")
        return None

def get_random_rawg_game_enhanced():
    """RAWG Game com informações completas do jogo."""
    if not RAWG_API_KEY:
        return {"error": "RAWG_API_KEY não configurada."}
    
    try:
        # Busca jogos populares
        response = requests.get(
            "https://api.rawg.io/api/games",
            params={
                'key': RAWG_API_KEY,
                'page_size': 40,
                'ordering': '-added',
                'metacritic': '50,100'
            },
            timeout=10
        )
        response.raise_for_status()
        games = response.json()['results']
        
        if not games:
            return None
            
        game = random.choice(games)
        
        # Busca detalhes adicionais
        details_response = requests.get(
            f"https://api.rawg.io/api/games/{game['id']}",
            params={'key': RAWG_API_KEY},
            timeout=10
        )
        details = details_response.json() if details_response.ok else {}
        
        return {
            "name": game['name'],
            "description": game.get('description_raw', 'Jogo de vídeo game')[:200] + "...",
            "image_url": game['background_image'],
            "detailed_info": {
                "id": game['id'],
                "released": game.get('released'),
                "rating": game.get('rating'),
                "metacritic": game.get('metacritic'),
                "playtime": game.get('playtime'),
                "genres": [genre['name'] for genre in game.get('genres', [])],
                "platforms": [platform['platform']['name'] for platform in game.get('platforms', [])],
                "developers": [dev['name'] for dev in details.get('developers', [])],
                "publishers": [pub['name'] for pub in details.get('publishers', [])],
                "website": details.get('website')
            },
            "source": "RAWG API",
            "universe": "RAWG Game"
        }
    except Exception as e:
        logger.error(f"Erro RAWG API: {e}")
        return None

def get_random_ghibli_film_enhanced():
    """Studio Ghibli com informações completas do filme."""
    try:
        response = requests.get("https://ghibliapi.vercel.app/films", timeout=10)
        response.raise_for_status()
        films = response.json()
        
        if not films:
            return None
            
        film = random.choice(films)
        
        return {
            "name": film.get('title', 'Unknown'),
            "description": film.get('description', 'Filme do Studio Ghibli')[:200] + "...",
            "image_url": film.get('image'),
            "detailed_info": {
                "id": film.get('id'),
                "original_title": film.get('original_title'),
                "original_title_romanised": film.get('original_title_romanised'),
                "director": film.get('director'),
                "producer": film.get('producer'),
                "release_date": film.get('release_date'),
                "running_time": film.get('running_time'),
                "rt_score": film.get('rt_score'),
                "locations": film.get('locations', []),
                "vehicles": film.get('vehicles', [])
            },
            "source": "Studio Ghibli API",
            "universe": "Studio Ghibli"
        }
    except Exception as e:
        logger.error(f"Erro Studio Ghibli API: {e}")
        return None

def get_random_amiibo_enhanced():
    """Amiibo com informações completas."""
    try:
        response = requests.get("https://www.amiiboapi.com/api/amiibo/", timeout=10)
        response.raise_for_status()
        amiibos = response.json().get("amiibo", [])
        
        if not amiibos:
            return None
            
        amiibo = random.choice(amiibos)
        
        return {
            "name": amiibo.get('name', 'Unknown'),
            "description": f"Série: {amiibo.get('gameSeries', 'N/A')} | Personagem: {amiibo.get('character', 'N/A')}",
            "image_url": amiibo.get('image'),
            "detailed_info": {
                "head": amiibo.get('head'),
                "tail": amiibo.get('tail'),
                "type": amiibo.get('type'),
                "game_series": amiibo.get('gameSeries'),
                "amiibo_series": amiibo.get('amiiboSeries'),
                "character": amiibo.get('character'),
                "release_na": amiibo.get('release', {}).get('na'),
                "release_jp": amiibo.get('release', {}).get('jp'),
                "release_eu": amiibo.get('release', {}).get('eu')
            },
            "source": "Amiibo API",
            "universe": "Amiibo"
        }
    except Exception as e:
        logger.error(f"Erro Amiibo API: {e}")
        return None

# ... (continuam as outras APIs: Star Wars, Game of Thrones, D&D, etc.)

# DICIONÁRIO ATUALIZADO DE APIS
DYNAMIC_API_MAP = {
    "pokemon": get_random_pokemon_enhanced,
    "rickandmorty": get_random_rick_and_morty_enhanced,
    "dragonball": get_random_dragonball_enhanced,
    "valorant": get_random_valorant_agent_enhanced,
    "naruto": get_random_naruto_character_enhanced,
    "marvel": get_random_marvel_character_enhanced,
    "nasa-apod": get_nasa_apod_enhanced,
    "rawg": get_random_rawg_game_enhanced,
    "ghibli": get_random_ghibli_film_enhanced,
    "amiibo": get_random_amiibo_enhanced,
    # ... (outras APIs)
}

app = Flask(__name__)
CORS(app)

@app.route("/api/<api_name>/random", methods=["GET"])
def get_random_item_from_api(api_name):
    """Endpoint dinâmico melhorado"""
    api_func = DYNAMIC_API_MAP.get(api_name)

    if not api_func:
        return jsonify({"error": f"API '{api_name}' não encontrada."}), 404

    try:
        item = api_func()
        if item:
            # Calcula poder de batalha
            universe_name = item.get('universe', api_name)
            item['battle_power'] = calculate_comprehensive_power(item, universe_name)
            item['timestamp'] = datetime.now().isoformat()
            
            return jsonify(item)
        else:
            return jsonify({"error": f"Não foi possível obter um item da API {api_name}."}), 500
    except Exception as e:
        logger.error(f"Erro ao chamar a API '{api_name}': {e}")
        return jsonify({"error": f"Ocorreu um erro ao obter o item da API {api_name}."}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
