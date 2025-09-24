import os
import requests
import random
import logging
import hashlib
import time
import re
from datetime import datetime, timedelta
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
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY") # Chave não usada no código atual, mas mantida.
RAWG_API_KEY = os.environ.get("RAWG_API_KEY")
MARVEL_PUBLIC_KEY = os.environ.get("MARVEL_PUBLIC_KEY")
MARVEL_PRIVATE_KEY = os.environ.get("MARVEL_PRIVATE_KEY")
# Chave de API de Valorant não é necessária, mas mantida por consistência
VALORANT_API_KEY = os.environ.get("VALORANT_API_KEY")

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"
DEFAULT_TIMEOUT = 10  # Segundos para requests externas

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
        'Star Wars Character': lambda d: (int(d.get('detailed_info', {}).get('mass', '0')) if str(d.get('detailed_info', {}).get('mass', '0')).replace('.', '', 1).isdigit() else 70) * 10,
        'NASA APOD': lambda d: len(d.get('description', '').split()) * 2,
        'RAWG Game': lambda d: (d.get('detailed_info', {}).get('rating', 0) * 25) + (d.get('detailed_info', {}).get('metacritic', 0) or 0),
        'Studio Ghibli': lambda d: int(d.get('detailed_info', {}).get('rt_score', 0)) * 2,
        'DND Race': lambda d: d.get('detailed_info', {}).get('speed', 0) * 10,
        'DND Class': lambda d: d.get('detailed_info', {}).get('hit_die', 0) * 20,
        'DND Spell': lambda d: d.get('detailed_info', {}).get('level', 0) * 50,
        'Amiibo': lambda d: 50,
        'Game of Thrones': lambda d: 100
    }
    
    calculator = power_rules.get(universe, lambda d: random.randint(50, 1000))
    return min(calculator(data), 10000)

# --- FUNÇÕES DE API MELHORADAS ---

def get_random_pokemon_enhanced():
    """Pokémon com stats completos, tipos, habilidades, etc."""
    try:
        total_pokemon = 1025
        random_id = random.randint(1, total_pokemon)
        
        response = requests.get(f"https://pokeapi.co/api/v2/pokemon/{random_id}", timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        pokemon_data = response.json()
        
        species_response = requests.get(f"https://pokeapi.co/api/v2/pokemon-species/{random_id}", timeout=DEFAULT_TIMEOUT)
        species_data = species_response.json() if species_response.ok else {}
        
        description_pt = next((flavor['flavor_text'].replace('\n', ' ')
                               for flavor in species_data.get('flavor_text_entries', [])
                               if flavor['language']['name'] == 'pt'), None)
        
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
        response = requests.get("https://rickandmortyapi.com/api/character", timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        total_characters = response.json()['info']['count']
        
        random_id = random.randint(1, total_characters)
        char_response = requests.get(f"https://rickandmortyapi.com/api/character/{random_id}", timeout=DEFAULT_TIMEOUT)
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
                "dimension": "Desconhecida"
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
        response = requests.get("https://dragonball-api.com/api/characters?limit=100", timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        characters = data.get('items', []) if 'items' in data else data
        
        if not characters:
            return None
            
        character = random.choice(characters)
        char_id = character.get('id')
        
        details = {}
        if char_id:
            try:
                details_response = requests.get(f"https://dragonball-api.com/api/characters/{char_id}", timeout=DEFAULT_TIMEOUT)
                if details_response.ok:
                    details = details_response.json()
            except:
                pass
        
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
        response = requests.get("https://valorant-api.com/v1/agents?isPlayableCharacter=true", timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        agents = response.json().get('data', [])
        
        if not agents:
            return None

        agent = random.choice(agents)
        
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
        response = requests.get("https://dattebayo-api.onrender.com/characters", timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        characters = data.get("characters", [])
        
        if not characters:
            return None
            
        character = random.choice(characters)
        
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
        return None
    
    try:
        ts = str(int(time.time()))
        hash_string = hashlib.md5((ts + MARVEL_PRIVATE_KEY + MARVEL_PUBLIC_KEY).encode()).hexdigest()
        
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
            timeout=DEFAULT_TIMEOUT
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
        return None
    
    try:
        days_back = random.randint(0, 1825)
        random_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        response = requests.get(
            f"https://api.nasa.gov/planetary/apod",
            params={'api_key': NASA_API_KEY, 'date': random_date, 'thumbs': True},
            timeout=DEFAULT_TIMEOUT
        )
        
        if response.status_code == 400:
            response = requests.get(
                f"https://api.nasa.gov/planetary/apod",
                params={'api_key': NASA_API_KEY, 'thumbs': True},
                timeout=DEFAULT_TIMEOUT
            )
        
        response.raise_for_status()
        apod_data = response.json()
        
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
        return None
    
    try:
        response = requests.get(
            "https://api.rawg.io/api/games",
            params={
                'key': RAWG_API_KEY,
                'page_size': 40,
                'ordering': '-added',
                'metacritic': '50,100'
            },
            timeout=DEFAULT_TIMEOUT
        )
        response.raise_for_status()
        games = response.json()['results']
        
        if not games:
            return None
            
        game = random.choice(games)
        
        details_response = requests.get(
            f"https://api.rawg.io/api/games/{game['id']}",
            params={'key': RAWG_API_KEY},
            timeout=DEFAULT_TIMEOUT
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
        response = requests.get("https://ghibliapi.vercel.app/films", timeout=DEFAULT_TIMEOUT)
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
        response = requests.get("https://www.amiiboapi.com/api/amiibo/", timeout=DEFAULT_TIMEOUT)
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

def get_random_star_wars_character_enhanced():
    """Star Wars com altura, peso, cor do cabelo, etc."""
    try:
        total_characters = 82 # Total de personagens na SWAPI
        random_id = random.randint(1, total_characters)
        response = requests.get(f"https://swapi.dev/api/people/{random_id}", timeout=DEFAULT_TIMEOUT)
        
        # Ignora personagens que não existem (ex: ID 17, 28-31)
        if response.status_code == 404:
            return get_random_star_wars_character_enhanced()

        response.raise_for_status()
        character = response.json()

        return {
            "name": character.get('name', 'Unknown'),
            "description": f"Altura: {character.get('height')}cm | Peso: {character.get('mass')}kg",
            "image_url": "https://placehold.co/400x400/000000/FFFFFF?text=Star+Wars",
            "detailed_info": {
                "id": random_id,
                "height": character.get('height'),
                "mass": character.get('mass'),
                "hair_color": character.get('hair_color'),
                "skin_color": character.get('skin_color'),
                "eye_color": character.get('eye_color'),
                "birth_year": character.get('birth_year'),
                "gender": character.get('gender')
            },
            "source": "SWAPI",
            "universe": "Star Wars Character"
        }
    except Exception as e:
        logger.error(f"Erro SWAPI: {e}")
        return None

def get_random_got_character_enhanced():
    """Game of Thrones com casa, gênero, cultura, etc."""
    try:
        total_characters = 2138 # Total de personagens da API
        random_id = random.randint(1, total_characters)
        response = requests.get(f"https://anapioficeandfire.com/api/characters/{random_id}", timeout=DEFAULT_TIMEOUT)

        if response.status_code == 404 or not response.json().get('name'):
            return get_random_got_character_enhanced()

        response.raise_for_status()
        character = response.json()
        
        name = character.get('name') or character.get('aliases', ["Unknown"])[0]
        culture = character.get('culture', 'N/A')
        gender = character.get('gender', 'N/A')
        
        allegiances = character.get('allegiances', [])
        house_name = 'N/A'
        if allegiances:
            try:
                house_response = requests.get(allegiances[0], timeout=DEFAULT_TIMEOUT)
                if house_response.ok:
                    house_name = house_response.json().get('name', 'N/A')
            except:
                pass

        return {
            "name": name,
            "description": f"Gênero: {gender} | Cultura: {culture}",
            "image_url": "https://placehold.co/400x400/000000/FFFFFF?text=GoT",
            "detailed_info": {
                "house": house_name,
                "culture": culture,
                "gender": gender,
                "born": character.get('born', 'N/A'),
                "died": character.get('died', 'N/A'),
                "aliases": character.get('aliases', [])
            },
            "source": "An API of Ice and Fire",
            "universe": "Game of Thrones"
        }
    except Exception as e:
        logger.error(f"Erro Game of Thrones API: {e}")
        return None

def get_random_dnd_race_enhanced():
    """D&D Raça com proficiências, bônus de stats, etc."""
    try:
        response = requests.get("https://www.dnd5eapi.co/api/races", timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        races = response.json().get('results', [])
        
        if not races:
            return None
        
        race_url = random.choice(races).get('url')
        race_response = requests.get(f"https://www.dnd5eapi.co{race_url}", timeout=DEFAULT_TIMEOUT)
        race_response.raise_for_status()
        race_data = race_response.json()

        return {
            "name": race_data.get('name', 'Unknown'),
            "description": race_data.get('alignment', 'N/A'),
            "image_url": "https://placehold.co/400x400/000000/FFFFFF?text=D%26D+Race",
            "detailed_info": {
                "speed": race_data.get('speed'),
                "ability_bonuses": {ab['ability_score']['name']: ab['bonus'] for ab in race_data.get('ability_bonuses', [])},
                "age": race_data.get('age', 'N/A'),
                "size_description": race_data.get('size_description', 'N/A'),
                "language_desc": race_data.get('language_desc', 'N/A')
            },
            "source": "D&D 5e API",
            "universe": "DND Race"
        }
    except Exception as e:
        logger.error(f"Erro D&D Race API: {e}")
        return None

def get_random_dnd_class_enhanced():
    """D&D Classe com hit die, proficiências, etc."""
    try:
        response = requests.get("https://www.dnd5eapi.co/api/classes", timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        classes = response.json().get('results', [])
        
        if not classes:
            return None

        class_url = random.choice(classes).get('url')
        class_response = requests.get(f"https://www.dnd5eapi.co{class_url}", timeout=DEFAULT_TIMEOUT)
        class_response.raise_for_status()
        class_data = class_response.json()
        
        proficiencies = [p['name'] for p in class_data.get('proficiencies', [])]

        return {
            "name": class_data.get('name', 'Unknown'),
            "description": f"Hit die: d{class_data.get('hit_die', 'N/A')}",
            "image_url": "https://placehold.co/400x400/000000/FFFFFF?text=D%26D+Class",
            "detailed_info": {
                "hit_die": class_data.get('hit_die'),
                "proficiencies": proficiencies,
                "saving_throws": [st['name'] for st in class_data.get('saving_throws', [])],
                "starting_equipment": class_data.get('starting_equipment', {}).get('url')
            },
            "source": "D&D 5e API",
            "universe": "DND Class"
        }
    except Exception as e:
        logger.error(f"Erro D&D Class API: {e}")
        return None

def get_random_dnd_spell_enhanced():
    """D&D Feitiço com nível, descrição, etc."""
    try:
        response = requests.get("https://www.dnd5eapi.co/api/spells", timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        spells = response.json().get('results', [])

        if not spells:
            return None

        spell_url = random.choice(spells).get('url')
        spell_response = requests.get(f"https://www.dnd5eapi.co{spell_url}", timeout=DEFAULT_TIMEOUT)
        spell_response.raise_for_status()
        spell_data = spell_response.json()
        
        desc = " ".join(spell_data.get('desc', []))

        return {
            "name": spell_data.get('name', 'Unknown'),
            "description": desc,
            "image_url": "https://placehold.co/400x400/000000/FFFFFF?text=D%26D+Spell",
            "detailed_info": {
                "level": spell_data.get('level'),
                "casting_time": spell_data.get('casting_time'),
                "range": spell_data.get('range'),
                "components": ", ".join(spell_data.get('components', [])),
                "duration": spell_data.get('duration')
            },
            "source": "D&D 5e API",
            "universe": "DND Spell"
        }
    except Exception as e:
        logger.error(f"Erro D&D Spell API: {e}")
        return None

# DICIONÁRIO ATUALIZADO DE APIS
DYNAMIC_API_MAP = {
    "pokemon": get_random_pokemon_enhanced,
    "rickandmorty": get_random_rick_and_morty_enhanced,
    "dragonball": get_random_dragonball_enhanced,
    "valorant": get_random_valorant_agent_enhanced,
    "naruto": get_random_naruto_character_enhanced,
    "marvel": get_random_marvel_character_enhanced,
    "starwars": get_random_star_wars_character_enhanced,
    "got": get_random_got_character_enhanced,
    "dnd-race": get_random_dnd_race_enhanced,
    "dnd-class": get_random_dnd_class_enhanced,
    "dnd-spell": get_random_dnd_spell_enhanced,
    "nasa-apod": get_nasa_apod_enhanced,
    "rawg": get_random_rawg_game_enhanced,
    "ghibli": get_random_ghibli_film_enhanced,
    "amiibo": get_random_amiibo_enhanced,
}

app = Flask(__name__)
CORS(app)

@app.route("/api/<api_name>/random", methods=["GET"])
def get_random_item_from_api(api_name):
    """Endpoint dinâmico para buscar um item aleatório de uma API."""
    api_func = DYNAMIC_API_MAP.get(api_name)

    if not api_func:
        return jsonify({"error": f"API '{api_name}' não encontrada."}), 404

    try:
        item = api_func()
        if item:
            universe_name = item.get('universe', api_name)
            item['battle_power'] = calculate_comprehensive_power(item, universe_name)
            item['timestamp'] = datetime.now().isoformat()
            
            return jsonify(item)
        else:
            return jsonify({"error": f"Não foi possível obter um item da API {api_name}."}), 500
    except Exception as e:
        logger.error(f"Erro ao chamar a API '{api_name}': {e}")
        return jsonify({"error": f"Ocorreu um erro ao obter o item da API {api_name}."}), 500

@app.route("/api/crossover/random", methods=["GET"])
def get_random_crossover():
    """Endpoint para gerar um crossover aleatório entre dois universos."""
    try:
        available_apis = list(DYNAMIC_API_MAP.keys())
        
        if len(available_apis) < 2:
            return jsonify({"error": "Não há APIs suficientes para um crossover."}), 500
            
        universe1_name, universe2_name = random.sample(available_apis, 2)
        
        item1_data = DYNAMIC_API_MAP[universe1_name]()
        item2_data = DYNAMIC_API_MAP[universe2_name]()
        
        if not item1_data or not item2_data:
            return jsonify({"error": "Erro ao obter dados para o crossover. Tente novamente."}), 500

        item1_data['battle_power'] = calculate_comprehensive_power(item1_data, item1_data.get('universe'))
        item2_data['battle_power'] = calculate_comprehensive_power(item2_data, item2_data.get('universe'))

        return jsonify({
            "crossover_data": {
                "universe1": universe1_name,
                "universe2": universe2_name,
                "item1": item1_data,
                "item2": item2_data
            },
            "timestamp": datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Erro ao gerar crossover: {e}")
        return jsonify({"error": "Erro ao gerar crossover. Tente novamente."}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
