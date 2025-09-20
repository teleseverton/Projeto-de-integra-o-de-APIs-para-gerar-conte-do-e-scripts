import os
import requests
import random
import base64
import logging
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

# Importa os serviços de API
from .services.dnd_api import get_dnd_races, get_dnd_classes, get_dnd_spells
from .services.dragonball_api import get_dragonball_characters
from .services.pokeapi import get_pokemon_list, get_random_pokemon_details
from .services.rick_and_morty_api import get_random_rick_and_morty_character
from .services.robloxapi import get_random_roblox_character
from .services.swapi import get_random_star_wars_people, get_random_star_wars_planets, get_random_star_wars_starships
from .services.thronesapi import get_random_got_character
from .services.kitsu_api import get_random_kitsu_anime
from .services.deckofcards_api import get_random_card
from .services.magicthegathering_api import get_random_mtg_card
from .services.valorant_api import get_random_valorant_agent
from .services.ghibli_api import get_random_ghibli_film
from .services.amiibo_api import get_random_amiibo
from .services.minecraft_api import get_random_minecraft_item, get_random_minecraft_block, get_random_minecraft_mob
from .services.marvel_api import get_random_marvel_character
from .services.naruto_api import get_random_naruto_character
from .services.nasa_api import get_nasa_sentry_data, get_nasa_neows_data, get_nasa_apod, get_nasa_earth_imagery, NASA_API_KEY

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Carrega as variáveis do arquivo .env
load_dotenv()

app = Flask(__name__)
CORS(app) # Habilita CORS para permitir requisições do frontend

# Dicionários de API para cada faixa etária
APIS_LIVRE = {
    "Pokemon": get_random_pokemon_details,
    "Rick and Morty": get_random_rick_and_morty_character,
    "Star Wars Character": get_random_star_wars_people,
    "Star Wars Planet": get_random_star_wars_planets,
    "Star Wars Starship": get_random_star_wars_starships,
    "D&D Race": get_dnd_races,
    "D&D Class": get_dnd_classes,
    "D&D Spell": get_dnd_spells,
    "Dragon Ball": get_dragonball_characters,
    "Kitsu Anime": get_random_kitsu_anime,
    "Deck of Cards": get_random_card,
    "Magic: The Gathering": get_random_mtg_card,
    "Studio Ghibli": get_random_ghibli_film,
    "Amiibo": get_random_amiibo,
    "Minecraft Item": get_random_minecraft_item,
    "Minecraft Block": get_random_minecraft_block,
    "Minecraft Mob": get_random_minecraft_mob,
    "NASA APOD": lambda: get_nasa_apod(NASA_API_KEY),
}

APIS_13_ANOS = {
    **APIS_LIVRE, # Herda todas as APIs da faixa livre
    "Game of Thrones": get_random_got_character,
    "Valorant Agent": get_random_valorant_agent,
    "Naruto Character": get_random_naruto_character,
}

APIS_18_ANOS = {
    **APIS_13_ANOS, # Herda todas as APIs da faixa 13+
    "Marvel Character": get_random_marvel_character, # Exemplo de uma API mais "madura"
}

# Dicionário de rotas dinâmicas
# A rota /api/<api_name>/random agora é genérica e pode chamar qualquer API.
DYNAMIC_API_MAP = {
    "pokemon": get_random_pokemon_details,
    "rickandmorty": get_random_rick_and_morty_character,
    "starwars-character": get_random_star_wars_people,
    "starwars-planet": get_random_star_wars_planets,
    "starwars-starship": get_random_star_wars_starships,
    "dnd-race": get_dnd_races,
    "dnd-class": get_dnd_classes,
    "dnd-spell": get_dnd_spells,
    "dragonball": get_dragonball_characters,
    "valorant": get_random_valorant_agent,
    "naruto": get_random_naruto_character,
    "ghibli": get_random_ghibli_film,
    "amiibo": get_random_amiibo,
    "minecraft-item": get_random_minecraft_item,
    "minecraft-block": get_random_minecraft_block,
    "minecraft-mob": get_random_minecraft_mob,
    "nasa-apod": lambda: get_nasa_apod(NASA_API_KEY),
    "magicthegathering": get_random_mtg_card,
    "got": get_random_got_character,
    "kitsu": get_random_kitsu_anime,
    "deckofcards": get_random_card,
}

@app.route('/')
def home():
    """Renderiza a página inicial do gerador de crossover."""
    return render_template('index.html')

# --- Nova rota dinâmica para qualquer API individual ---
@app.route("/api/<api_name>/random", methods=["GET"])
def get_random_item_from_api(api_name):
    """
    Endpoint dinâmico para buscar um item aleatório de qualquer API.
    A API é determinada pelo parâmetro na URL.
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

# --- Rotas de Crossover (mantidas e aprimoradas) ---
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

# --- Rotas de Faixa Etária ---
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


# --- Rotas da NASA (exemplo de rota que aceita parâmetros) ---
@app.route("/api/nasa/sentry", methods=["GET"])
def get_nasa_sentry():
    data = get_nasa_sentry_data(NASA_API_KEY)
    if data:
        return jsonify(data)
    return jsonify({"error": "Não foi possível obter dados da API Sentry da NASA."}), 500

@app.route("/api/nasa/neows/<start_date>/<end_date>", methods=["GET"])
def get_nasa_neows(start_date, end_date):
    data = get_nasa_neows_data(NASA_API_KEY, start_date, end_date)
    if data:
        return jsonify(data)
    return jsonify({"error": "Não foi possível obter dados da API NeoWs da NASA."}), 500

@app.route("/api/nasa/apod", methods=["GET"]) 
def get_nasa_apod_route():
    apod_data = get_nasa_apod(NASA_API_KEY)
    if apod_data:
        return jsonify(apod_data)
    else:
        return jsonify({"error": "Não foi possível obter a Astronomy Picture of the Day."}), 500

@app.route("/api/nasa/earth-imagery", methods=["GET"])
def get_nasa_earth_imagery_route():
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    date = request.args.get('date')
    if not lat or not lon or not date:
        return jsonify({"error": "Parâmetros 'lat', 'lon' e 'date' são obrigatórios."}), 400
    
    image_content = get_nasa_earth_imagery(NASA_API_KEY, lat, lon, date)
    if image_content:
        return image_content, 200, {'Content-Type': 'image/jpeg'}
    return jsonify({"error": "Não foi possível obter a imagem da Terra."}), 500

# --- NOVA ROTA PARA A API DE VISÃO ---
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
        image_bytes = base64.b64decode(base64_image_data)
        logging.info(f"Successfully decoded image data. Size: {len(image_bytes)} bytes.")
        logging.info(f"Received prompt: '{prompt_text}'")

        response_data = {
            "status": "success",
            "message": "Data received and processed successfully.",
            "prompt_received": prompt_text,
            "image_size_bytes": len(image_bytes)
        }
        return jsonify(response_data), 200

    except base64.binascii.Error:
        logging.error("Invalid Base64 string for image data.")
        return jsonify({"error": "Invalid Base64 string for image data"}), 400
    except Exception as e:
        logging.error(f"An unexpected error occurred during processing: {e}")
        return jsonify({"error": "An internal server error occurred"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
