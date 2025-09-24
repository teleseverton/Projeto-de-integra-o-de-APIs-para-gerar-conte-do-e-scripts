import os
import requests
import random
import base64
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
        'Amiibo': lambda d: len(str(d.get('detailed_info', {}).get('game_series', ''))) * 2,
        'Game of Thrones': lambda d: 1000 if d.get('detailed_info', {}).get('died') else 500,
        'D&D Race': lambda d: len(d.get('detailed_info', {}).get('traits', [])) * 30,
        'D&D Class': lambda d: len(d.get('detailed_info', {}).get('proficiencies', [])) * 25,
        'D&D Spell': lambda d: int(d.get('detailed_info', {}).get('level', 0)) * 100,
    }
    
    calculator = power_rules.get(universe, lambda d: random.randint(50, 1000))
    return min(calculator(data), 10000)  # Cap at 10000

# --- TODAS AS 16 APIS IMPLEMENTADAS ---

# 1. POKÉMON API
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
            },
            "source": "PokeAPI",
            "universe": "Pokemon"
        }
    except Exception as e:
        logger.error(f"Erro PokeAPI: {e}")
        return None

# 2. RICK AND MORTY API
def get_random_rick_and_morty_enhanced():
    """Rick and Morty com localização, episódios, etc."""
    try:
        # Busca o total de personagens
        response = requests.get("https://rickandmortyapi.com/api/character", timeout=10)
        response.raise_for_status()
        total_characters = response.json()['info']['count']
        
        # Busca personagem aleatório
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
            },
            "source": "Rick and Morty API",
            "universe": "Rick and Morty"
        }
    except Exception as e:
        logger.error(f"Erro Rick and Morty API: {e}")
        return None

# 3. DRAGON BALL API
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
        
        return {
            "name": character.get('name', 'Unknown'),
            "description": f"Raça: {character.get('race', 'N/A')} | Ki: {character.get('ki', 'N/A')}",
            "image_url": character.get('image'),
            "detailed_info": {
                "id": character.get('id'),
                "race": character.get('race'),
                "gender": character.get('gender'),
                "ki": character.get('ki'),
                "max_ki": character.get('maxKi'),
                "affiliation": character.get('affiliation'),
            },
            "source": "Dragon Ball API",
            "universe": "Dragon Ball"
        }
    except Exception as e:
        logger.error(f"Erro Dragon Ball API: {e}")
        return None

# 4. VALORANT API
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
                "ability_count": len(abilities)
            },
            "source": "Valorant API",
            "universe": "Valorant Agent"
        }
    except Exception as e:
        logger.error(f"Erro Valorant API: {e}")
        return None

# 5. NARUTO API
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
                "sex": character.get("sex", "N/A"),
                "jutsu": jutsus,
            },
            "source": "Dattebayo API",
            "universe": "Naruto Character"
        }
    except Exception as e:
        logger.error(f"Erro Naruto API: {e}")
        return None

# 6. MARVEL API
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
            },
            "source": "Marvel API",
            "universe": "Marvel Character"
        }
    except Exception as e:
        logger.error(f"Erro Marvel API: {e}")
        return None

# 7. NASA APOD API
def get_nasa_apod_enhanced():
    """NASA APOD com dados astronômicos detalhados."""
    if not NASA_API_KEY:
        return {"error": "NASA_API_KEY não configurada."}
    
    try:
        # Tenta buscar APOD de data aleatória (últimos 5 anos)
        days_back = random.randint(0, 1825)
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
                "copyright": apod_data.get('copyright', 'NASA'),
                "keywords": extract_keywords(apod_data['explanation']),
            },
            "source": "NASA API",
            "universe": "NASA APOD"
        }
    except Exception as e:
        logger.error(f"Erro NASA APOD: {e}")
        return None

# 8. RAWG GAMES API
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
                'ordering': '-added'
            },
            timeout=10
        )
        response.raise_for_status()
        games = response.json()['results']
        
        if not games:
            return None
            
        game = random.choice(games)
        
        return {
            "name": game['name'],
            "description": game.get('description_raw', 'Jogo de vídeo game')[:200] + "...",
            "image_url": game['background_image'],
            "detailed_info": {
                "id": game['id'],
                "released": game.get('released'),
                "rating": game.get('rating'),
                "metacritic": game.get('metacritic'),
                "genres": [genre['name'] for genre in game.get('genres', [])],
                "platforms": [platform['platform']['name'] for platform in game.get('platforms', [])],
            },
            "source": "RAWG API",
            "universe": "RAWG Game"
        }
    except Exception as e:
        logger.error(f"Erro RAWG API: {e}")
        return None

# 9. STUDIO GHIBLI API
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
                "director": film.get('director'),
                "producer": film.get('producer'),
                "release_date": film.get('release_date'),
                "rt_score": film.get('rt_score'),
            },
            "source": "Studio Ghibli API",
            "universe": "Studio Ghibli"
        }
    except Exception as e:
        logger.error(f"Erro Studio Ghibli API: {e}")
        return None

# 10. AMIIBO API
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
            },
            "source": "Amiibo API",
            "universe": "Amiibo"
        }
    except Exception as e:
        logger.error(f"Erro Amiibo API: {e}")
        return None

# 11. STAR WARS API (SWAPI)
def get_random_star_wars_character_enhanced():
    """Star Wars com informações detalhadas de personagens."""
    try:
        # Primeiro busca o total de personagens
        response = requests.get("https://swapi.dev/api/people/", timeout=10)
        response.raise_for_status()
        total_people = response.json()['count']
        
        # Busca personagem aleatório
        random_id = random.randint(1, total_people)
        person_response = requests.get(f"https://swapi.dev/api/people/{random_id}/", timeout=10)
        
        if person_response.status_code == 404:
            # Tenta outro ID se não encontrado
            random_id = random.randint(1, min(total_people, 83))  # Limita a IDs conhecidos
            person_response = requests.get(f"https://swapi.dev/api/people/{random_id}/", timeout=10)
        
        person_response.raise_for_status()
        person = person_response.json()
        
        # Busca nome do planeta natal
        homeworld_name = "Unknown"
        if person.get('homeworld'):
            try:
                homeworld_response = requests.get(person['homeworld'], timeout=5)
                if homeworld_response.ok:
                    homeworld_name = homeworld_response.json().get('name', 'Unknown')
            except:
                pass
        
        return {
            "name": person.get('name', 'Unknown'),
            "description": f"Espécie: {person.get('species', ['Human'])[0] if isinstance(person.get('species'), list) else 'Human'} | Planeta: {homeworld_name}",
            "image_url": None,  # SWAPI não tem imagens
            "detailed_info": {
                "height": person.get('height'),
                "mass": person.get('mass'),
                "hair_color": person.get('hair_color'),
                "skin_color": person.get('skin_color'),
                "eye_color": person.get('eye_color'),
                "birth_year": person.get('birth_year'),
                "gender": person.get('gender'),
                "homeworld": homeworld_name,
            },
            "source": "SWAPI",
            "universe": "Star Wars Character"
        }
    except Exception as e:
        logger.error(f"Erro Star Wars API: {e}")
        return None

# 12. GAME OF THRONES API
def get_random_got_character_enhanced():
    """Game of Thrones com informações detalhadas."""
    try:
        # A API de GOT não tem endpoint de contagem, usamos range fixo
        random_id = random.randint(1, 2000)
        
        response = requests.get(f"https://anapioficeandfire.com/api/characters/{random_id}", timeout=10)
        if response.status_code == 404:
            # Tenta outro ID
            random_id = random.randint(1, 500)
            response = requests.get(f"https://anapioficeandfire.com/api/characters/{random_id}", timeout=10)
        
        response.raise_for_status()
        character = response.json()
        
        # Extrai sobrenome da URL se disponível
        allegiances = []
        if character.get('allegiances'):
            for allegiance in character['allegiances']:
                allegiances.append(allegiance.split('/')[-1])
        
        return {
            "name": character.get('name') or character.get('aliases', ['Unknown'])[0] if character.get('aliases') else 'Unknown',
            "description": f"Gênero: {character.get('gender', 'N/A')} | Cultura: {character.get('culture', 'N/A')}",
            "image_url": None,
            "detailed_info": {
                "gender": character.get('gender'),
                "culture": character.get('culture'),
                "born": character.get('born', 'N/A'),
                "died": character.get('died', 'N/A'),
                "titles": character.get('titles', []),
                "aliases": character.get('aliases', []),
                "allegiances": allegiances,
            },
            "source": "An API of Ice and Fire",
            "universe": "Game of Thrones"
        }
    except Exception as e:
        logger.error(f"Erro Game of Thrones API: {e}")
        return None

# 13. D&D RACES API
def get_dnd_races_enhanced():
    """D&D Raças com informações completas."""
    try:
        response = requests.get("https://www.dnd5eapi.co/api/races", timeout=10)
        response.raise_for_status()
        races = response.json().get("results", [])
        
        if not races:
            return None
            
        random_race = random.choice(races)
        
        # Busca detalhes da raça
        race_detail_response = requests.get(f"https://www.dnd5eapi.co/api/races/{random_race['index']}", timeout=10)
        if race_detail_response.ok:
            race_details = race_detail_response.json()
            traits = [trait['name'] for trait in race_details.get('traits', [])]
            ability_bonuses = [f"{bonus['ability_score']['name']} +{bonus['bonus']}" 
                             for bonus in race_details.get('ability_bonuses', [])]
        else:
            traits = []
            ability_bonuses = []
        
        return {
            "name": random_race['name'],
            "description": f"Raça do universo de Dungeons & Dragons",
            "image_url": None,
            "detailed_info": {
                "index": random_race['index'],
                "speed": race_details.get('speed', 'N/A') if 'race_details' in locals() else 'N/A',
                "age": race_details.get('age', 'N/A') if 'race_details' in locals() else 'N/A',
                "alignment": race_details.get('alignment', 'N/A') if 'race_details' in locals() else 'N/A',
                "size": race_details.get('size', 'N/A') if 'race_details' in locals() else 'N/A',
                "traits": traits,
                "ability_bonuses": ability_bonuses,
            },
            "source": "D&D 5e API",
            "universe": "D&D Race"
        }
    except Exception as e:
        logger.error(f"Erro D&D Races API: {e}")
        return None

# 14. D&D CLASSES API
def get_dnd_classes_enhanced():
    """D&D Classes com informações completas."""
    try:
        response = requests.get("https://www.dnd5eapi.co/api/classes", timeout=10)
        response.raise_for_status()
        classes = response.json().get("results", [])
        
        if not classes:
            return None
            
        random_class = random.choice(classes)
        
        # Busca detalhes da classe
        class_detail_response = requests.get(f"https://www.dnd5eapi.co/api/classes/{random_class['index']}", timeout=10)
        if class_detail_response.ok:
            class_details = class_detail_response.json()
            proficiencies = [prof['name'] for prof in class_details.get('proficiencies', [])]
            saving_throws = [throw['name'] for throw in class_details.get('saving_throws', [])]
        else:
            proficiencies = []
            saving_throws = []
        
        return {
            "name": random_class['name'],
            "description": f"Classe do universo de Dungeons & Dragons",
            "image_url": None,
            "detailed_info": {
                "index": random_class['index'],
                "hit_die": class_details.get('hit_die', 'N/A') if 'class_details' in locals() else 'N/A',
                "proficiencies": proficiencies,
                "saving_throws": saving_throws,
            },
            "source": "D&D 5e API",
            "universe": "D&D Class"
        }
    except Exception as e:
        logger.error(f"Erro D&D Classes API: {e}")
        return None

# 15. D&D SPELLS API
def get_dnd_spells_enhanced():
    """D&D Spells com informações completas."""
    try:
        response = requests.get("https://www.dnd5eapi.co/api/spells", timeout=10)
        response.raise_for_status()
        spells = response.json().get("results", [])
        
        if not spells:
            return None
            
        random_spell = random.choice(spells)
        
        # Busca detalhes do spell
        spell_detail_response = requests.get(f"https://www.dnd5eapi.co/api/spells/{random_spell['index']}", timeout=10)
        if spell_detail_response.ok:
            spell_details = spell_detail_response.json()
            components = spell_details.get('components', [])
            school = spell_details.get('school', {}).get('name', 'N/A')
        else:
            components = []
            school = 'N/A'
        
        return {
            "name": random_spell['name'],
            "description": spell_details.get('desc', ['Feitiço de D&D'])[0] if spell_detail_response.ok else 'Feitiço de D&D',
            "image_url": None,
            "detailed_info": {
                "index": random_spell['index'],
                "level": spell_details.get('level', 'N/A') if spell_detail_response.ok else 'N/A',
                "school": school,
                "components": components,
                "material": spell_details.get('material', 'N/A') if spell_detail_response.ok else 'N/A',
                "duration": spell_details.get('duration', 'N/A') if spell_detail_response.ok else 'N/A',
            },
            "source": "D&D 5e API",
            "universe": "D&D Spell"
        }
    except Exception as e:
        logger.error(f"Erro D&D Spells API: {e}")
        return None

# 16. AMIIBO (segunda entrada - manter para compatibilidade)
def get_random_amiibo_enhanced_2():
    """Segunda função Amiibo para compatibilidade."""
    return get_random_amiibo_enhanced()

# DICIONÁRIO COMPLETO DE APIS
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
    "starwars-character": get_random_star_wars_character_enhanced,
    "got": get_random_got_character_enhanced,
    "dnd-race": get_dnd_races_enhanced,
    "dnd-class": get_dnd_classes_enhanced,
    "dnd-spell": get_dnd_spells_enhanced,
}

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    """Página inicial"""
    return """
    <html>
        <head>
            <title>Nexus Battle Arena API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .endpoint { background: #f0f0f0; padding: 10px; margin: 10px 0; border-radius: 5px; }
            </style>
        </head>
        <body>
            <h1>🚀 Nexus Battle Arena API</h1>
            <p>API completa com 16 universos diferentes!</p>
            
            <h2>📡 Endpoints Disponíveis:</h2>
            <div class="endpoint">
                <strong>GET /api/&lt;universo&gt;/random</strong><br>
                Exemplo: <a href="/api/pokemon/random">/api/pokemon/random</a>
            </div>
            
            <h3>🎮 Universos Disponíveis:</h3>
            <ul>
                <li>pokemon - Pokémon com stats completos</li>
                <li>rickandmorty - Personagens de Rick and Morty</li>
                <li>dragonball - Guerreiros de Dragon Ball</li>
                <li>valorant - Agentes do Valorant</li>
                <li>naruto - Personagens de Naruto</li>
                <li>marvel - Heróis da Marvel</li>
                <li>nasa-apod - Imagem astronômica da NASA</li>
                <li>rawg - Jogos da RAWG</li>
                <li>ghibli - Filmes do Studio Ghibli</li>
                <li>amiibo - Figuras Amiibo</li>
                <li>starwars-character - Personagens de Star Wars</li>
                <li>got - Personagens de Game of Thrones</li>
                <li>dnd-race - Raças de D&D</li>
                <li>dnd-class - Classes de D&D</li>
                <li>dnd-spell - Feitiços de D&D</li>
            </ul>
        </body>
    </html>
    """

@app.route("/api/<api_name>/random", methods=["GET"])
def get_random_item_from_api(api_name):
    """Endpoint dinâmico para todas as APIs"""
    api_func = DYNAMIC_API_MAP.get(api_name)

    if not api_func:
        return jsonify({"error": f"API '{api_name}' não encontrada."}), 404

    try:
        item = api_func()
        if item and 'error' not in item:
            # Calcula poder de batalha
            universe_name = item.get('universe', api_name)
            item['battle_power'] = calculate_comprehensive_power(item, universe_name)
            item['timestamp'] = datetime.now().isoformat()
            item['api_version'] = 'enhanced'
            
            return jsonify(item)
        else:
            return jsonify({"error": f"Não foi possível obter um item da API {api_name}."}), 500
    except Exception as e:
        logger.error(f"Erro ao chamar a API '{api_name}': {e}")
        return jsonify({"error": f"Ocorreu um erro ao obter o item da API {api_name}."}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)