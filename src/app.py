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
API_KEY = os.environ.get("GEMINI_API_KEY")
RAWG_API_KEY = os.environ.get("RAWG_API_KEY")
MARVEL_PUBLIC_KEY = os.environ.get("MARVEL_PUBLIC_KEY")
MARVEL_PRIVATE_KEY = os.environ.get("MARVEL_PRIVATE_KEY")

# URL do endpoint da API do Gemini para texto e visão
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"

# --- Funções de API integradas ---
def get_random_valorant_agent():
    """
    Busca um agente aleatório do Valorant com todos os detalhes.
    """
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
        return {
            "name": agent_details.get("displayName"),
            "description": description,
            "image_url": agent_details.get("fullPortrait"),
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados do Valorant: {e}")
        return None

def get_random_rick_and_morty_character_real():
    """
    Busca um personagem aleatório real da API de Rick and Morty.
    """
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
            "image_url": character.get("image")
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Rick and Morty: {e}")
        return None

def get_random_naruto_character_real():
    """
    Busca um personagem aleatório real da API de Naruto.
    """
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
            "image_url": image_url
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Naruto: {e}")
        return None

def get_random_dragonball_character_real():
    """
    Busca um personagem aleatório real da API de Dragon Ball.
    """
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
            "image_url": random_character.get("image")
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Dragon Ball: {e}")
        return None

def get_random_star_wars_people_real():
    """
    Busca uma pessoa aleatória da API de Star Wars.
    """
    try:
        response = requests.get("https://swapi.dev/api/people/")
        response.raise_for_status()
        count = response.json().get('count', 0)
        random_id = random.randint(1, count)

        person_response = requests.get(f"https://swapi.dev/api/people/{random_id}/")
        person_response.raise_for_status()
        random_person = person_response.json()

        return {
            "name": random_person.get("name"),
            "description": f"Gênero: {random_person.get('gender')}, Planeta Natal: {random_person.get('homeworld')}",
            "image_url": None
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Star Wars People: {e}")
        return None

def get_random_got_character_real():
    """
    Busca um personagem aleatório real da API de Gelo e Fogo.
    """
    try:
        random_id = random.randint(1, 2138)

        character_response = requests.get(f"https://anapioficeandfire.com/api/characters/{random_id}")
        character_response.raise_for_status()
        character = character_response.json()

        return {
            "name": character.get("name") or "Desconhecido",
            "description": f"Gênero: {character.get('gender') or 'N/A'}, Causa da Morte: {character.get('died') or 'Vivo'}",
            "image_url": None
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Game of Thrones: {e}")
        return None

def get_nasa_apod(key):
    """
    Busca a Imagem Astronômica do Dia da NASA.
    """
    try:
        response = requests.get(f"https://api.nasa.gov/planetary/apod?api_key={key}")
        response.raise_for_status()
        apod_data = response.json()
        return {
            "name": apod_data.get("title"),
            "description": apod_data.get("explanation"),
            "image_url": apod_data.get("url")
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados do NASA APOD: {e}")
        return None

def get_random_pokemon_details():
    """
    Busca um Pokémon aleatório real da PokeAPI.
    """
    try:
        response = requests.get("https://pokeapi.co/api/v2/pokemon-species/?limit=0")
        response.raise_for_status()
        total_count = response.json()['count']
        random_id = random.randint(1, total_count)

        pokemon_response = requests.get(f"https://pokeapi.co/api/v2/pokemon/{random_id}")
        pokemon_response.raise_for_status()
        pokemon_data = pokemon_response.json()

        return {
            "name": pokemon_data.get("name").capitalize(),
            "description": f"Peso: {pokemon_data.get('weight')}hg, Altura: {pokemon_data.get('height')}dm",
            "image_url": pokemon_data.get("sprites", {}).get("other", {}).get("official-artwork", {}).get("front_default")
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados do Pokémon: {e}")
        return None

def get_dnd_races_real():
    try:
        response = requests.get("https://www.dnd5eapi.co/api/races")
        response.raise_for_status()
        races = response.json().get("results", [])
        if not races:
            return None
        random_race = random.choice(races)
        return {"name": random_race['name'], "description": "Uma raça do universo de D&D.", "image_url": None}
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de D&D Races: {e}")
        return None

def get_dnd_classes_real():
    try:
        response = requests.get("https://www.dnd5eapi.co/api/classes")
        response.raise_for_status()
        classes = response.json().get("results", [])
        if not classes:
            return None
        random_class = random.choice(classes)
        return {"name": random_class['name'], "description": "Uma classe do universo de D&D.", "image_url": None}
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de D&D Classes: {e}")
        return None

def get_dnd_spells_real():
    try:
        response = requests.get("https://www.dnd5eapi.co/api/spells")
        response.raise_for_status()
        spells = response.json().get("results", [])
        if not spells:
            return None
        random_spell = random.choice(spells)
        return {"name": random_spell['name'], "description": "Um feitiço do universo de D&D.", "image_url": None}
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de D&D Spells: {e}")
        return None

def get_random_ghibli_film_real():
    try:
        response = requests.get("https://ghibliapi.vercel.app/films")
        response.raise_for_status()
        films = response.json()
        if not films:
            return None
        random_film = random.choice(films)
        return {"name": random_film.get('title'), "description": random_film.get('description'), "image_url": random_film.get("image")}
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Ghibli Films: {e}")
        return None

def get_random_amiibo_real():
    try:
        response = requests.get("https://www.amiiboapi.com/api/amiibo/")
        response.raise_for_status()
        amiibos = response.json().get("amiibo", [])
        if not amiibos:
            return None
        random_amiibo = random.choice(amiibos)
        return {"name": random_amiibo.get('name'), "description": f"Série de Jogo: {random_amiibo.get('gameSeries')}", "image_url": random_amiibo.get("image")}
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados de Amiibo: {e}")
        return None

def get_random_rawg_game():
    """
    Busca um jogo aleatório da API RAWG.
    """
    if not RAWG_API_KEY:
        return {"error": "RAWG_API_KEY não está configurada."}
    try:
        response_count = requests.get(f"https://api.rawg.io/api/games?key={RAWG_API_KEY}&page_size=1")
        response_count.raise_for_status()
        total_games = response_count.json().get('count', 0)
        if total_games == 0:
            return None
        random_offset = random.randint(0, total_games - 1)
        response_game = requests.get(f"https://api.rawg.io/api/games?key={RAWG_API_KEY}&page_size=1&page={random_offset // 20 + 1}")
        response_game.raise_for_status()

        games = response_game.json().get('results', [])

        if not games:
            return None

        random_game = games[0]
        return {
            "name": random_game.get("name"),
            "description": f"Lançamento: {random_game.get('released')}",
            "image_url": random_game.get("background_image")
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da RAWG: {e}")
        return None

def get_random_marvel_character():
    """
    Busca um personagem aleatório da API da Marvel.
    """
    if not MARVEL_PUBLIC_KEY or not MARVEL_PRIVATE_KEY:
        return {"error": "Chaves da API da Marvel não configuradas."}

    try:
        ts = str(time.time())
        combined_string = ts + MARVEL_PRIVATE_KEY + MARVEL_PUBLIC_KEY
        hash_string = hashlib.md5(combined_string.encode('utf-8')).hexdigest()

        total_characters_response = requests.get(
            f"https://gateway.marvel.com:443/v1/public/characters?ts={ts}&apikey={MARVEL_PUBLIC_KEY}&hash={hash_string}&limit=1"
        )
        total_characters_response.raise_for_status()
        total_characters = total_characters_response.json().get("data", {}).get("total", 0)

        if total_characters == 0:
            return None

        offset = random.randint(0, total_characters - 1)

        response = requests.get(
            f"https://gateway.marvel.com:443/v1/public/characters?ts={ts}&apikey={MARVEL_PUBLIC_KEY}&hash={hash_string}&offset={offset}&limit=1"
        )
        response.raise_for_status()
        character = response.json().get("data", {}).get("results", [None])[0]

        if not character:
            return None
        description = character.get("description") or "Sem descrição disponível."
        image_url = f"{character.get('thumbnail', {}).get('path')}/standard_fantastic.{character.get('thumbnail', {}).get('extension')}"
        return {
            "name": character.get("name"),
            "description": description,
            "image_url": image_url
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da Marvel: {e}")
        return None

# --- NOVA FUNÇÃO: Digimon API ---
def get_random_digimon_real():
    """
    Busca um Digimon aleatório real da Digi-API.
    """
    try:
        # Primeiro, vamos obter a lista de todos os Digimon
        response = requests.get("https://digi-api.com/api/v1/digimon")
        response.raise_for_status()
        digimon_list = response.json().get("content", [])

        if not digimon_list:
            return None

        # Escolhe um Digimon aleatório da lista
        random_digimon_data = random.choice(digimon_list)
        digimon_id = random_digimon_data.get("id")

        # Busca detalhes completos do Digimon escolhido
        detail_response = requests.get(f"https://digi-api.com/api/v1/digimon/{digimon_id}")
        detail_response.raise_for_status()
        digimon_details = detail_response.json()

        # Extrai informações relevantes
        name = digimon_details.get("name", "Digimon Desconhecido")

        # Monta a descrição com informações do Digimon
        level = ", ".join([lvl.get("level", "") for lvl in digimon_details.get("levels", [])]) or "N/A"
        type_info = digimon_details.get("types", [{}])[0].get("type", "N/A") if digimon_details.get("types") else "N/A"
        attribute = ", ".join([attr.get("attribute", "") for attr in digimon_details.get("attributes", [])]) or "N/A"

        description = f"Nível: {level}, Tipo: {type_info}, Atributo: {attribute}"

        # Pega a primeira imagem disponível
        images = digimon_details.get("images", [])
        image_url = images[0].get("href") if images else None

        return {
            "name": name,
            "description": description,
            "image_url": image_url,
            "level": level,
            "type": type_info,
            "attribute": attribute,
            "rawData": digimon_details
        }

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados do Digimon: {e}")
        return None

def get_digimon_by_level(level):
    """
    Busca Digimons por nível específico.
    """
    try:
        response = requests.get(f"https://digi-api.com/api/v1/digimon?level={level}")
        response.raise_for_status()
        digimon_list = response.json().get("content", [])

        if not digimon_list:
            return None

        random_digimon = random.choice(digimon_list)
        return get_digimon_details(random_digimon.get("id"))

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao buscar Digimon por nível {level}: {e}")
        return None

def get_digimon_details(digimon_id):
    """
    Busca detalhes específicos de um Digimon pelo ID
    """
    try:
        response = requests.get(f"https://digi-api.com/api/v1/digimon/{digimon_id}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter detalhes do Digimon {digimon_id}: {e}")
        return None

app = Flask(__name__)
CORS(app)

# Dicionários de API para cada faixa etária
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
    "Digimon": get_random_digimon_real,  # NOVA ADIÇÃO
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

# Dicionário de rotas dinâmicas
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
    "digimon": get_random_digimon_real,  # NOVA ADIÇÃO
}

# --- Rotas da aplicação ---
@app.route('/')
def home():
    """Renderiza a página inicial do gerador de crossover."""
    return render_template('index.html')

# --- Rota da API de Visão ---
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
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        response = requests.post(f"{GEMINI_API_URL}?key={API_KEY}", json=payload, headers=headers)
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
        if item:
            return jsonify(item)
        else:
            return jsonify({"error": f"Não foi possível obter um item da API {api_name}."}), 500
    except Exception as e:
        logging.error(f"Erro ao chamar a API '{api_name}': {e}")
        return jsonify({"error": f"Ocorreu um erro ao obter o item da API {api_name}. Por favor, tente novamente."}), 500

# --- NOVAS ROTAS ESPECÍFICAS PARA DIGIMON ---
@app.route("/api/digimon/by-level/<level>", methods=["GET"])
def get_digimon_by_level_endpoint(level):
    """
    Endpoint para buscar Digimons por nível específico
    """
    valid_levels = ["Fresh", "In-Training", "Rookie", "Champion", "Ultimate", "Mega"]
    
    if level not in valid_levels:
        return jsonify({
            "error": f"Nível '{level}' inválido. Níveis válidos: {', '.join(valid_levels)}"
        }), 400
    
    try:
        digimon = get_digimon_by_level(level)
        if digimon:
            return jsonify(digimon)
        else:
            return jsonify({"error": f"Nenhum Digimon encontrado para o nível {level}"}), 404
    except Exception as e:
        logging.error(f"Erro ao buscar Digimon por nível {level}: {e}")
        return jsonify({"error": "Erro interno do servidor"}), 500

@app.route("/api/digimon/battle-stats/<int:digimon_id>", methods=["GET"])
def get_digimon_battle_stats(digimon_id):
    """
    Endpoint que retorna stats de batalha para um Digimon específico
    """
    try:
        digimon = get_digimon_details(digimon_id)
        if not digimon:
            return jsonify({"error": "Digimon não encontrado"}), 404

        # Calcula power level baseado no nível e atributos
        level_power = {
            "Fresh": 10,
            "In-Training": 20,
            "Rookie": 40,
            "Champion": 60,
            "Ultimate": 80,
            "Mega": 100
        }

        levels = [lvl.get("level", "") for lvl in digimon.get("levels", [])]
        base_power = max([level_power.get(level, 0) for level in levels], default=0)

        # Adiciona bonus baseado em tipo e atributo
        type_bonus = len(digimon.get("types", [])) * 5
        attribute_bonus = len(digimon.get("attributes", [])) * 3

        total_power = base_power + type_bonus + attribute_bonus

        battle_stats = {
            "name": digimon.get("name"),
            "battle_power": total_power,
            "level": levels[0] if levels else "Unknown",
            "primary_type": digimon.get("types", [{}])[0].get("type", "Unknown"),
            "primary_attribute": digimon.get("attributes", [{}])[0].get("attribute", "Unknown"),
            "image_url": digimon.get("images", [{}])[0].get("href") if digimon.get("images") else None
        }

        return jsonify(battle_stats)

    except Exception as e:
        logging.error(f"Erro ao calcular stats de batalha do Digimon {digimon_id}: {e}")
        return jsonify({"error": "Erro ao calcular stats"}), 500

# --- Rotas de Crossover (mantidas) ---
@app.route("/api/crossover/by-universe/<universe_name>", methods=["GET"])
def get_crossover_by_universe(universe_name):
    """
    Endpoint para buscar um crossover entre um universo fixo e um universo aleatório.
    """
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
            })
    except Exception as e:
        logging.error(f"Erro ao gerar crossover entre '{universe_name}' e '{api2_name}': {e}")
        return jsonify({"error": "Não foi possível gerar um crossover. Algumas APIs podem estar offline."}), 500
    
    return jsonify({"error": "Não foi possível gerar um crossover. Os itens não foram encontrados."}), 500

@app.route("/api/crossover/random", methods=["GET"])
def get_random_crossover_default():
    return get_random_crossover_by_age(18)

@app.route("/api/crossover/random/<int:age>", methods=["GET"])
def get_random_crossover_by_age(age):
    api_list = {}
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
                })
        except Exception as e:
            logging.error(f"Tentativa {attempt + 1}/{MAX_ATTEMPTS} falhou para o crossover entre {api1_name} e {api2_name}. Erro: {e}")
            continue

    return jsonify({"error": "Não foi possível obter um crossover após várias tentativas. Algumas APIs podem estar offline."}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)