import os
import requests
import random
import base64
import logging
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

# Importa os serviços de API
# A suposição aqui é que esses arquivos estão no diretório "services"
from services.dnd_api import get_dnd_races, get_dnd_classes, get_dnd_spells
from services.dragonball_api import get_dragonball_characters
from services.pokeapi import get_pokemon_list, get_random_pokemon_details
from services.rick_and_morty_api import get_random_rick_and_morty_character
from services.robloxapi import get_random_roblox_character
from services.swapi import get_random_star_wars_people, get_random_star_wars_planets, get_random_star_wars_starships
from services.thronesapi import get_random_got_character
from services.kitsu_api import get_random_kitsu_anime
from services.deckofcards_api import get_random_card
from services.magicthegathering_api import get_random_mtg_card
from services.valorant_api import get_random_valorant_agent
from services.ghibli_api import get_random_ghibli_film
from services.amiibo_api import get_random_amiibo
from services.minecraft_api import get_random_minecraft_item, get_random_minecraft_block, get_random_minecraft_mob
from services.marvel_api import get_random_marvel_character
from services.naruto_api import get_random_naruto_character
from services.nasa_api import get_nasa_sentry_data, get_nasa_neows_data, get_nasa_apod, get_nasa_earth_imagery, NASA_API_KEY

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Carrega as variáveis do arquivo .env
load_dotenv()

app = Flask(__name__)
CORS(app) # Habilita CORS para permitir requisições do frontend

# Dicionário de exemplo para a nova rota de itens.
DADOS_ITENS = {
    "1": {"id": 1, "nome": "Espada de Fogo", "descricao": "Uma espada imbuída com chamas.", "ataque": 50},
    "2": {"id": 2, "nome": "Escudo do Gelo", "descricao": "Um escudo que congela os inimigos.", "defesa": 40},
    "3": {"id": 3, "nome": "Elixir da Vida", "descricao": "Recupera completamente a saúde.", "efeito": "cura total"},
    "4": {"id": 4, "nome": "Anel da Invisibilidade", "descricao": "Torna o usuário invisível.", "efeito": "invisibilidade"},
    "5": {"id": 5, "nome": "Cajado do Trovão", "descricao": "Cria tempestades e raios.", "ataque": 60},
    "6": {"id": 6, "nome": "Bota da Velocidade", "descricao": "Aumenta a velocidade de movimento.", "efeito": "velocidade"},
    "7": {"id": 7, "nome": "Arco de Madeira", "descricao": "Um arco simples, mas confiável.", "ataque": 25}
}

# CORREÇÃO: Padronizando as chamadas de API usando lambdas para consistência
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
    "Roblox": get_random_roblox_character, # ADIÇÃO: Incluindo Roblox nas listas
}

# APIs para 13+ ANOS
APIS_13_ANOS = {
    "Rick and Morty": get_random_rick_and_morty_character,
    "Game of Thrones": get_random_got_character,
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
    "Valorant Agent": get_random_valorant_agent,
    "Naruto Character": get_random_naruto_character,
    "Studio Ghibli": get_random_ghibli_film,
    "Amiibo": get_random_amiibo,
    "Minecraft Item": get_random_minecraft_item,
    "Minecraft Block": get_random_minecraft_block,
    "Minecraft Mob": get_random_minecraft_mob,
    "NASA APOD": lambda: get_nasa_apod(NASA_API_KEY),
    "Roblox": get_random_roblox_character, # ADIÇÃO
    "Marvel": get_random_marvel_character, # ADIÇÃO
}

# APIs para 18+ ANOS
APIS_18_ANOS = {
    "Game of Thrones": get_random_got_character,
    "Star Wars Character": get_random_star_wars_people,
    "Star Wars Planet": get_random_star_wars_planets,
    "Star Wars Starship": get_random_star_wars_starships,
    "Dragon Ball": get_dragonball_characters,
    "Kitsu Anime": get_random_kitsu_anime,
    "Deck of Cards": get_random_card,
    "Magic: The Gathering": get_random_mtg_card,
    "Valorant Agent": get_random_valorant_agent,
    "Naruto Character": get_random_naruto_character,
    "Studio Ghibli": get_random_ghibli_film,
    "Amiibo": get_random_amiibo,
    "Minecraft Item": get_random_minecraft_item,
    "Minecraft Block": get_random_minecraft_block,
    "Minecraft Mob": get_random_minecraft_mob,
    "NASA APOD": lambda: get_nasa_apod(NASA_API_KEY),
    "Marvel": get_random_marvel_character, # ADIÇÃO
}

# --- ENDPOINTS DO SERVIDOR ---

@app.route('/')
def home():
    """
    Renderiza a página inicial do gerador de crossover.
    """
    return render_template('index.html')

# Nova rota dinâmica para buscar por universo
@app.route("/api/crossover/by-universe/<universe_name>", methods=["GET"])
def get_crossover_by_universe(universe_name):
    """
    Endpoint para buscar um crossover entre um universo fixo e um universo aleatório.
    O nome do universo fixo é passado na URL.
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
        logging.error(f"❌ Erro ao gerar crossover: {e}")
        return jsonify({"error": "Não foi possível gerar um crossover. Algumas APIs podem estar offline."}), 500

    return jsonify({"error": "Não foi possível gerar um crossover. Os itens não foram encontrados."}), 500

# --- Rotas Individuais (ADICIONADAS E PADRONIZADAS) ---

@app.route("/api/pokemon/random", methods=["GET"])
def get_random_pokemon():
    """Retorna um Pokémon aleatório."""
    pokemon_details = get_random_pokemon_details() # CORREÇÃO: Simplificando a chamada da função
    if pokemon_details:
        return jsonify(pokemon_details)
    else:
        return jsonify({"error": "Não foi possível obter um Pokémon aleatório."}), 500

@app.route("/api/rickandmorty/random", methods=["GET"])
def get_random_rick_and_morty():
    """Retorna um personagem de Rick and Morty aleatório."""
    character = get_random_rick_and_morty_character()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Rick and Morty."}), 500

@app.route("/api/got/random", methods=["GET"])
def get_random_got():
    """Retorna um personagem de Game of Thrones aleatório."""
    character = get_random_got_character()
    if character and character.get("name"):
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Game of Thrones."}), 500

@app.route("/api/starwars/character", methods=["GET"])
def get_random_star_wars_character_route():
    """Retorna um personagem de Star Wars aleatório."""
    character = get_random_star_wars_people()
    if character and character.get("name"):
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Star Wars."}), 500

@app.route("/api/starwars/planet", methods=["GET"])
def get_random_star_wars_planet_route():
    """Retorna um planeta de Star Wars aleatório."""
    planet = get_random_star_wars_planets()
    if planet and planet.get("name"):
        return jsonify(planet)
    else:
        return jsonify({"error": "Não foi possível obter um planeta de Star Wars."}), 500

@app.route("/api/starwars/starship", methods=["GET"])
def get_random_star_wars_starship_route():
    """Retorna uma nave de Star Wars aleatória."""
    starship = get_random_star_wars_starships()
    if starship and starship.get("name"):
        return jsonify(starship)
    else:
        return jsonify({"error": "Não foi possível obter uma nave de Star Wars."}), 500

@app.route("/api/dragonball/random", methods=["GET"])
def get_random_dragonball():
    """Retorna um personagem de Dragon Ball aleatório."""
    character = get_dragonball_characters()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Dragon Ball."}), 500

@app.route("/api/dnd/random/race", methods=["GET"])
def get_random_dnd_race_route():
    """Retorna uma raça de D&D aleatória."""
    race = get_dnd_races()
    if race and race.get("name"):
        return jsonify(race)
    else:
        return jsonify({"error": "Não foi possível obter uma raça de D&D."}), 500

@app.route("/api/dnd/random/class", methods=["GET"])
def get_random_dnd_class_route():
    """Retorna uma classe de D&D aleatória."""
    dnd_class = get_dnd_classes()
    if dnd_class and dnd_class.get("name"):
        return jsonify(dnd_class)
    else:
        return jsonify({"error": "Não foi possível obter uma classe de D&D."}), 500

@app.route("/api/dnd/random/spell", methods=["GET"])
def get_random_dnd_spell_route():
    """Retorna um feitiço de D&D aleatório."""
    spell = get_dnd_spells()
    if spell and spell.get("name"):
        return jsonify(spell)
    else:
        return jsonify({"error": "Não foi possível obter um feitiço de D&D."}), 500

@app.route("/api/roblox/random", methods=["GET"])
def get_random_roblox():
    """Retorna um personagem de Roblox aleatório."""
    character = get_random_roblox_character()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Roblox."}), 500

@app.route("/api/marvel/random", methods=["GET"])
def get_random_marvel():
    """Retorna um personagem da Marvel aleatório."""
    character = get_random_marvel_character()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem da Marvel."}), 500
    
@app.route("/api/kitsu/random", methods=["GET"])
def get_random_kitsu():
    """Retorna um anime de Kitsu aleatório."""
    anime = get_random_kitsu_anime()
    if anime:
        return jsonify(anime)
    else:
        return jsonify({"error": "Não foi possível obter um anime de Kitsu."}), 500

@app.route("/api/deckofcards/random", methods=["GET"])
def get_random_deckofcards():
    """Retorna uma carta de baralho aleatória."""
    card = get_random_card()
    if card:
        return jsonify(card)
    else:
        return jsonify({"error": "Não foi possível obter uma carta do baralho."}), 500

@app.route("/api/magicthegathering/random", methods=["GET"])
def get_random_magicthegathering():
    """Retorna uma carta de Magic aleatória."""
    card = get_random_mtg_card()
    if card:
        return jsonify(card)
    else:
        return jsonify({"error": "Não foi possível obter uma carta de Magic."}), 500

@app.route("/api/valorant/random", methods=["GET"])
def get_random_valorant():
    """Retorna um agente de Valorant aleatório."""
    agent = get_random_valorant_agent()
    if agent:
        return jsonify(agent)
    else:
        return jsonify({"error": "Não foi possível obter um agente de Valorant."}), 500

@app.route("/api/naruto/random", methods=["GET"])
def get_random_naruto():
    """Retorna um personagem de Naruto aleatório."""
    character = get_random_naruto_character()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Naruto."}), 500

@app.route("/api/ghibli/random", methods=["GET"])
def get_random_ghibli():
    """Retorna um filme do Studio Ghibli aleatório."""
    film = get_random_ghibli_film()
    if film:
        return jsonify(film)
    else:
        return jsonify({"error": "Não foi possível obter um filme do Studio Ghibli."}), 500

@app.route("/api/amiibo/random", methods=["GET"])
def get_random_amiibo_route():
    """Retorna um Amiibo aleatório."""
    amiibo = get_random_amiibo()
    if amiibo:
        return jsonify(amiibo)
    else:
        return jsonify({"error": "Não foi possível obter um Amiibo."}), 500
        
@app.route("/api/minecraft/item", methods=["GET"])
def get_random_minecraft_item_route():
    """Retorna um item de Minecraft aleatório."""
    item = get_random_minecraft_item()
    if item:
        return jsonify(item)
    else:
        return jsonify({"error": "Não foi possível obter um item de Minecraft."}), 500
        
@app.route("/api/minecraft/block", methods=["GET"])
def get_random_minecraft_block_route():
    """Retorna um bloco de Minecraft aleatório."""
    block = get_random_minecraft_block()
    if block:
        return jsonify(block)
    else:
        return jsonify({"error": "Não foi possível obter um bloco de Minecraft."}), 500
        
@app.route("/api/minecraft/mob", methods=["GET"])
def get_random_minecraft_mob_route():
    """Retorna um mob de Minecraft aleatório."""
    mob = get_random_minecraft_mob()
    if mob:
        return jsonify(mob)
    else:
        return jsonify({"error": "Não foi possível obter um mob de Minecraft."}), 500

# --- NOVAS ROTAS PARA AS APIS DA NASA ---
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
        
# Rota /api/crossover/random que faltava. Ela é um alias para a versão de 18 anos.
@app.route("/api/crossover/random", methods=["GET"])
def get_random_crossover_default():
    return get_random_crossover_by_age(18)

# Rota antiga, mantida para compatibilidade, também é um alias.
@app.route("/api/crossover", methods=["GET"])
def get_random_crossover_route():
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
            logging.error(f"❌ Tentativa {attempt + 1}/{MAX_ATTEMPTS} falhou para o crossover entre {api1_name} e {api2_name}. Erro: {e}")
            continue

    return jsonify({"error": "Não foi possível obter um crossover após várias tentativas. Algumas APIs podem estar offline."}), 500

@app.route("/dados/item/<item_id>")
def get_item(item_id):
    """
    Endpoint para buscar dados de um item específico por ID.
    """
    item = DADOS_ITENS.get(item_id)
    if item:
        return jsonify(item), 200
    else:
        return jsonify({"erro": "Item não encontrado"}), 404

# --- NOVA ROTA PARA A API DE VISÃO ---
@app.route('/api/vision', methods=['POST'])
def handle_vision_request():
    """
    Handles a POST request expecting a JSON body with image data and a text prompt.
    """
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

        # ADIÇÃO: COMENTÁRIO IMPORTANTE - Aqui é onde você faria a chamada real para a API de visão
        # Por exemplo:
        # response_from_vision_api = call_vision_api(image_bytes, prompt_text)
        # return jsonify(response_from_vision_api), 200

        # Exemplo de resposta de sucesso
        response_data = {
            "status": "success",
            "message": "Dados recebidos e processados com sucesso. A chamada para a API de visão seria feita aqui.",
            "prompt_received": prompt_text,
            "image_size_bytes": len(image_bytes)
        }
        return jsonify(response_data), 200

    except base64.binascii.Error:
        logging.error("Invalid Base64 string for image data.")
        return jsonify({"error": "Invalid Base64 string for image data"}), 400
    except Exception as e:
        logging.error(f"An unexpected error occurred during processing: {e}")
        return jsonify({"error": "Ocorreu um erro interno do servidor."}), 500


if __name__ == "__main__":
    # Esta parte é para testar localmente, no Heroku o Gunicorn vai executar
    app.run(host="0.0.0.0", port=5000, debug=True)
