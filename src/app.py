import os
import requests
import random
import base64
import logging
import hashlib
import time
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Carrega as variáveis do arquivo .env
load_dotenv()

# --- Variáveis de Ambiente ---
NASA_API_KEY = os.environ.get("NASA_API_KEY")
API_KEY = os.environ.get("GEMINI_API_KEY") # Chave do Gemini
RAWG_API_KEY = os.environ.get("RAWG_API_KEY")
MARVEL_PUBLIC_KEY = os.environ.get("MARVEL_PUBLIC_KEY")
MARVEL_PRIVATE_KEY = os.environ.get("MARVEL_PRIVATE_KEY")

# URL do endpoint da API do Gemini para texto e visão
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"

# Inicialização da Aplicação
app = Flask(__name__)
CORS(app) # Permite requisições de origens diferentes (CORS)

# --- Funções de API integradas (Lógica Real do Usuário + Complementos) ---

def get_random_valorant_agent():
    """ Busca um agente aleatório do Valorant com todos os detalhes (descrição, habilidades, etc). [cite: 271] """
    try:
        response = requests.get("https://valorant-api.com/v1/agents?isPlayableCharacter=true")
        response.raise_for_status()
        agents = response.json().get('data', [])
        if not agents:
            return None
        random_agent_data = random.choice(agents)
        agent_uuid = random_agent_data['uuid']
        agent_details_response = requests.get(f"https://valorant-api.com/v1/agents/{agent_uuid}?language=pt-BR")
        agent_details_response.raise_for_status()
        agent_details = agent_details_response.json().get('data', {})
        description = agent_details.get("description", "Sem descrição.")
        
        # PowerKey será 'abilities', que é uma lista. O length dela será o poder.
        return {
            "name": agent_details.get("displayName"),
            "description": description,
            "image_url": agent_details.get("fullPortrait"),
            "abilities": agent_details.get("abilities", [])
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados do Valorant: {e}")
        return None

def get_random_rick_and_morty_character_real():
    """ Busca um personagem aleatório real da API de Rick and Morty. [cite: 273] """
    try:
        response = requests.get("https://rickandmortyapi.com/api/character")
        response.raise_for_status()
        total_pages = response.json()['info']['pages']
        random_page = random.randint(1, total_pages)
        page_response = requests.get(f"https://rickandmortyapi.com/api/character/?page={random_page}")
        page_response.raise_for_status()
        characters = page_response.json()['results']
        character = random.choice(characters)
        return {
            "name": character.get("name"),
            "description": f"Espécie: {character.get('species')}, Status: {character.get('status')}",
            "image_url": character.get("image"),
            "id": character.get("id") # PowerKey
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Rick and Morty: {e}")
        return None

def get_random_naruto_character_real():
    """ Busca um personagem aleatório real da API de Naruto.  """
    try:
        response = requests.get("https://dattebayo-api.onrender.com/characters")
        response.raise_for_status()
        characters = response.json().get("characters", [])
        if not characters:
            return None
        random_character = random.choice(characters)
        clan = ", ".join(random_character.get("clan", [])) if isinstance(random_character.get("clan"), list) else random_character.get("clan", "N/A")
        affiliation = ", ".join(random_character.get("affiliation", [])) if isinstance(random_character.get("affiliation"), list) else random_character.get("affiliation", "N/A")
        image_url = random_character.get("images", [None])[0] if random_character.get("images") else None
        return {
            "name": random_character.get("name"),
            "description": f"Clã: {clan}, Afiliação: {affiliation}",
            "image_url": image_url,
            "affiliation": affiliation # PowerKey (o length da string ou N/A)
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Naruto: {e}")
        return None

def get_random_dragonball_character_real():
    """ Busca um personagem aleatório real da API de Dragon Ball.  """
    try:
        response = requests.get("https://dragonball-api.com/api/characters")
        response.raise_for_status()
        characters = response.json().get("items", [])
        if not characters:
            return None
        random_character = random.choice(characters)
        return {
            "name": random_character.get("name"),
            "description": f"Raça: {random_character.get('race')}, Ki: {random_character.get('ki')}",
            "image_url": random_character.get("image"),
            "ki": random_character.get("ki") # PowerKey
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Dragon Ball: {e}")
        return None

def get_random_star_wars_people_real():
    """ Busca uma pessoa aleatória da API de Star Wars, lidando com paginação.  """
    try:
        response = requests.get("https://swapi.dev/api/people/")
        response.raise_for_status()
        count = response.json().get('count', 0)
        random_id = random.randint(1, count)
        person_response = requests.get(f"https://swapi.dev/api/people/{random_id}/")
        person_response.raise_for_status()
        random_person = person_response.json()
        
        # SWAPI não retorna imagem, mas 'mass' é um bom PowerKey
        return {
            "name": random_person.get("name"),
            "description": f"Gênero: {random_person.get('gender')}, Peso: {random_person.get('mass') or 'N/A'}",
            "image_url": None,
            "mass": random_person.get("mass")
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Star Wars People: {e}")
        return None

def get_random_got_character_real():
    """ Busca um personagem aleatório real da API de Gelo e Fogo.  """
    try:
        # A API não tem um endpoint para contagem total. Usamos um ID aleatório.
        random_id = random.randint(1, 2138)
        character_response = requests.get(f"https://anapioficeandfire.com/api/characters/{random_id}")
        character_response.raise_for_status()
        character = character_response.json()
        
        # 'died' é uma string vazia se estiver vivo. Usamos o length da string.
        return {
            "name": character.get("name") or "Desconhecido",
            "description": f"Gênero: {character.get('gender') or 'N/A'}, Causa da Morte: {character.get('died') or 'Vivo'}",
            "image_url": None,
            "died": character.get("died") # PowerKey (o length da string)
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Game of Thrones: {e}")
        return None
    
def get_nasa_apod(key):
    """ Busca a Imagem Astronômica do Dia da NASA. [cite: 278] """
    try:
        response = requests.get(f"https://api.nasa.gov/planetary/apod?api_key={key}")
        response.raise_for_status()
        apod_data = response.json()
        return {
            "name": apod_data.get("title"),
            "description": apod_data.get("explanation"),
            "image_url": apod_data.get("url"),
            "hdurl": apod_data.get("hdurl") # PowerKey (o length da string)
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados do NASA APOD: {e}")
        return None

def get_random_pokemon_details():
    """ Busca um Pokémon aleatório real da PokeAPI. """
    try:
        # 1. Obter contagem total de Pokémon (ou um número alto suficiente)
        response = requests.get("https://pokeapi.co/api/v2/pokemon?limit=1")
        response.raise_for_status()
        count = response.json().get('count', 1302) 
        
        # 2. Escolher um ID aleatório
        pokemon_id = random.randint(1, count)
        
        # 3. Buscar detalhes do Pokémon
        details_response = requests.get(f"https://pokeapi.co/api/v2/pokemon/{pokemon_id}")
        details_response.raise_for_status()
        pokemon_data = details_response.json()

        # 4. Busca por estatísticas detalhadas (stats)
        stats = {s['stat']['name']: s['base_stat'] for s in pokemon_data['stats']}
        
        return {
            "name": pokemon_data.get("name", "Pokemon Desconhecido").capitalize(),
            "description": f"Tipo(s): {', '.join([t['type']['name'] for t in pokemon_data['types']])}. Altura: {pokemon_data['height'] / 10}m.",
            "image_url": pokemon_data.get("sprites", {}).get("other", {}).get("official-artwork", {}).get("front_default"),
            "stats": sum(stats.values()) # PowerKey
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Pokémon: {e}")
        return None

def get_random_digimon_details():
    """ Busca um Digimon aleatório da Digi-API. """
    try:
        response = requests.get("https://digi-api.com/api/v1/digimon")
        response.raise_for_status()
        digimons = response.json().get('content', [])
        if not digimons:
            return None
        random_digimon = random.choice(digimons)
        
        # Busca detalhes para obter o level
        details_response = requests.get(random_digimon['href'])
        details_response.raise_for_status()
        details = details_response.json()
        
        level = details.get('levels', [{}])[0].get('level', 'N/A')
        
        return {
            "name": details.get("name"),
            "description": f"Tipo: {details.get('types', [{}])[0].get('type', 'N/A')}. Atributo: {details.get('attributes', [{}])[0].get('attribute', 'N/A')}.",
            "image_url": details.get("images", [{}])[0].get("href"),
            "level": level # PowerKey (o length da string)
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Digimon: {e}")
        return None

def get_random_marvel_character():
    """ Busca um personagem aleatório da Marvel API (requer chaves de API). """
    if not MARVEL_PUBLIC_KEY or not MARVEL_PRIVATE_KEY:
        logging.error("Chaves da Marvel API não configuradas.")
        return None
    
    try:
        # Marvel API requer um hash: timestamp + private key + public key
        ts = str(time.time())
        hash_val = hashlib.md5(f"{ts}{MARVEL_PRIVATE_KEY}{MARVEL_PUBLIC_KEY}".encode('utf-8')).hexdigest()
        
        # 1. Obter contagem total de personagens
        url_count = f"https://gateway.marvel.com/v1/public/characters?apikey={MARVEL_PUBLIC_KEY}&ts={ts}&hash={hash_val}&limit=1"
        count_response = requests.get(url_count)
        count_response.raise_for_status()
        total_characters = count_response.json()['data']['total']
        
        # 2. Escolher um offset aleatório para buscar um único personagem
        random_offset = random.randint(0, total_characters - 1)
        
        url_character = f"https://gateway.marvel.com/v1/public/characters?apikey={MARVEL_PUBLIC_KEY}&ts={ts}&hash={hash_val}&limit=1&offset={random_offset}"
        char_response = requests.get(url_character)
        char_response.raise_for_status()
        
        character_data = char_response.json()['data']['results'][0]
        
        thumbnail = character_data.get('thumbnail')
        image_url = f"{thumbnail.get('path')}.{thumbnail.get('extension')}" if thumbnail else None

        return {
            "name": character_data.get("name"),
            "description": character_data.get("description") or "Sem descrição disponível.",
            "image_url": image_url,
            "id": character_data.get("id") # PowerKey (ID do personagem)
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da Marvel: {e}")
        return None

def get_random_rawg_game():
    """ Busca um jogo aleatório da RAWG API (requer chave de API). """
    if not RAWG_API_KEY:
        logging.error("Chave da RAWG API não configurada.")
        return None
    try:
        # 1. Obter lista de jogos mais populares para escolher um aleatoriamente
        url = f"https://api.rawg.io/api/games?key={RAWG_API_KEY}&page_size=40"
        response = requests.get(url)
        response.raise_for_status()
        
        games = response.json().get('results', [])
        if not games:
            return None
            
        random_game = random.choice(games)
        
        # RAWG retorna 'rating' que é um float
        return {
            "name": random_game.get("name"),
            "description": f"Lançamento: {random_game.get('released')}. Avaliação: {random_game.get('rating')}.",
            "image_url": random_game.get("background_image"),
            "rating": random_game.get("rating") # PowerKey
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da RAWG: {e}")
        return None

def get_random_ghibli_film():
    """ Busca um filme aleatório da Studio Ghibli API. """
    try:
        response = requests.get("https://ghibliapi.vercel.app/films")
        response.raise_for_status()
        films = response.json()
        
        if not films:
            return None
        
        random_film = random.choice(films)
        
        # 'rt_score' é a pontuação do Rotten Tomatoes
        return {
            "name": random_film.get("title"),
            "description": random_film.get("description"),
            "image_url": random_film.get("image"),
            "rt_score": random_film.get("rt_score") # PowerKey
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados do Studio Ghibli: {e}")
        return None

def get_random_dnd_item(endpoint_suffix, item_key):
    """ Busca um item aleatório da D&D 5e API. """
    base_url = "https://www.dnd5eapi.co"
    try:
        # 1. Obter o índice completo
        index_response = requests.get(f"{base_url}/api/{endpoint_suffix}")
        index_response.raise_for_status()
        index_data = index_response.json().get('results', [])
        
        if not index_data:
            return None
        
        # 2. Escolher um item aleatório e buscar seus detalhes
        random_item = random.choice(index_data)
        detail_response = requests.get(f"{base_url}{random_item['url']}")
        detail_response.raise_for_status()
        detail_data = detail_response.json()
        
        # D&D não tem imagem e o PowerKey é baseado no length da descrição
        description = ' '.join(detail_data.get('desc', ['Sem descrição.'])).replace('**', '')
        
        return {
            "name": detail_data.get("name"),
            "description": description,
            "image_url": None,
            item_key: len(description) # PowerKey (o length da descrição)
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de D&D ({endpoint_suffix}): {e}")
        return None

def get_random_amiibo():
    """ Busca um Amiibo aleatório. """
    try:
        response = requests.get("https://www.amiiboapi.com/api/amiibo/")
        response.raise_for_status()
        amiibos = response.json().get('amiibo', [])
        if not amiibos:
            return None
        
        random_amiibo = random.choice(amiibos)
        
        return {
            "name": random_amiibo.get("character"),
            "description": f"Série do Jogo: {random_amiibo.get('gameSeries')}. Tipo: {random_amiibo.get('type')}.",
            "image_url": random_amiibo.get("image"),
            "gameSeries": random_amiibo.get("gameSeries") # PowerKey (o length da string)
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Amiibo: {e}")
        return None


# --- Rotas (Endpoints) da API Flask ---

@app.route('/')
def index():
    """ Rota principal que serve o front-end. """
    return render_template('index.html')

@app.route('/api/pokemon/random')
def get_random_pokemon():
    data = get_random_pokemon_details()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Pokémon."}), 503

@app.route('/api/rickandmorty/random')
def get_random_rickandmorty():
    data = get_random_rick_and_morty_character_real()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Rick and Morty."}), 503

@app.route('/api/digimon/random')
def get_random_digimon():
    data = get_random_digimon_details()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Digimon."}), 503

@app.route('/api/dragonball/random')
def get_random_dragonball():
    data = get_random_dragonball_character_real()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Dragon Ball."}), 503

@app.route('/api/valorant/random')
def get_random_valorant():
    data = get_random_valorant_agent()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Valorant."}), 503

@app.route('/api/naruto/random')
def get_random_naruto():
    data = get_random_naruto_character_real()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Naruto."}), 503

@app.route('/api/ghibli/random')
def get_random_ghibli():
    data = get_random_ghibli_film()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Studio Ghibli."}), 503

@app.route('/api/nasa-apod/random')
def get_random_nasa_apod():
    data = get_nasa_apod(NASA_API_KEY)
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados da NASA. Verifique a chave."}), 503

@app.route('/api/rawg/random')
def get_random_rawg():
    data = get_random_rawg_game()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados da RAWG. Verifique a chave."}), 503

@app.route('/api/starwars-character/random')
def get_random_starwars():
    data = get_random_star_wars_people_real()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Star Wars."}), 503

@app.route('/api/got/random')
def get_random_got():
    data = get_random_got_character_real()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Game of Thrones."}), 503

@app.route('/api/dnd-race/random')
def get_random_dnd_race():
    data = get_random_dnd_item("races", "description_length")
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de D&D Race."}), 503

@app.route('/api/dnd-class/random')
def get_random_dnd_class():
    data = get_random_dnd_item("classes", "description_length")
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de D&D Class."}), 503

@app.route('/api/dnd-spell/random')
def get_random_dnd_spell():
    data = get_random_dnd_item("spells", "description_length")
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de D&D Spell."}), 503

@app.route('/api/amiibo/random')
def get_random_amiibo_route():
    data = get_random_amiibo()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados de Amiibo."}), 503

@app.route('/api/marvel/random')
def get_random_marvel():
    data = get_random_marvel_character()
    if data:
        return jsonify(data), 200
    return jsonify({"error": "Falha ao obter dados da Marvel. Verifique as chaves."}), 503

# --- Rota do Gemini Vision (Análise de Imagem) ---
@app.route('/api/gemini/describe', methods=['POST'])
def describe_image():
    """ Usa o Gemini 2.5 Flash para descrever uma imagem em base64. """
    if not API_KEY:
        return jsonify({"error": "Chave da API do Gemini (GEMINI_API_KEY) não configurada no servidor."}), 500

    try:
        # Pega os dados do JSON
        data = request.json
        base64_image_data = data.get('base64_image')
        mime_type = data.get('mime_type', 'image/jpeg')

        if not base64_image_data:
            return jsonify({"error": "Nenhuma imagem em base64 fornecida."}), 400

        # Monta o payload para a API do Gemini
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": "Descreva este personagem ou item em um parágrafo curto, focando em suas características e potencial de combate (poder, habilidades). Use o português do Brasil."},
                        {
                            "inlineData": {
                                "mimeType": mime_type,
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

        headers = {
            'Content-Type': 'application/json'
        }
        
        # Faz a chamada à API do Gemini
        response = requests.post(f"{GEMINI_API_URL}?key={API_KEY}", json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        # Extrai a resposta do modelo
        text = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', 'Não foi possível gerar uma descrição.')
        
        return jsonify({"description": text}), 200

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao chamar a API do Gemini: {e}")
        # Tenta extrair a mensagem de erro da resposta da API
        try:
            error_details = response.json()
            error_message = error_details.get('error', {}).get('message', 'Erro de conexão com a API.')
        except:
            error_message = "Erro ao processar a imagem. Verifique a chave da API e a conexão."

        return jsonify({"error": error_message}), 500
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
        return jsonify({"error": "An internal server error occurred"}), 500


if __name__ == "__main__":
    app.run(debug=True)