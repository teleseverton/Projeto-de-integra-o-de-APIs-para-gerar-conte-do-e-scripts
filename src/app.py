import os
import requests
import random
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
# A função get_random_crossover foi removida pois a lógica é agora tratada pela rota
# get_random_crossover_by_age.
# from .crossover import get_random_crossover
from .services.dnd_api import get_dnd_races, get_dnd_classes, get_dnd_spells
from .services.dragonball_api import get_dragonball_characters
from .services.marvel_api import get_random_marvel_character
from .services.pokeapi import get_pokemon_list, get_random_pokemon_details
from .services.rick_and_morty_api import get_random_rick_and_morty_character
from .services.robloxapi import get_random_roblox_character
from .services.swapi import get_random_star_wars_people, get_random_star_wars_planets, get_random_star_wars_starships
from .services.thronesapi import get_random_got_character
from .services.kitsu_api import get_random_kitsu_anime
from .services.deckofcards_api import get_random_card
from .services.magicthegathering_api import get_random_mtg_card
from .services.valorant_api import get_random_valorant_agent
from .services.naruto_api import get_random_naruto_character
from .services.ghibli_api import get_random_ghibli_film
from .services.amiibo_api import get_random_amiibo
from .services.minecraft_api import get_random_minecraft_item, get_random_minecraft_block, get_random_minecraft_mob

# Carrega as variáveis do arquivo .env
load_dotenv()

app = Flask(__name__)
CORS(app) # Habilita CORS para permitir requisições do frontend

# Dicionários de API para cada faixa etária
# APIs LIVRE: Não contêm conteúdo violento ou com temas maduros.
APIS_LIVRE = {
    "Pokemon": get_random_pokemon_details,
    "Rick and Morty": get_random_rick_and_morty_character,
    # "Star Wars Character": get_random_star_wars_people, # Temporariamente desabilitado
    # "Star Wars Planet": get_random_star_wars_planets, # Temporariamente desabilitado
    # "Star Wars Starship": get_random_star_wars_starships, # Temporariamente desabilitado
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
}

# APIs para 13+ ANOS: Podem conter conteúdo com cenas de luta ou temas de fantasia mais complexos.
APIS_13_ANOS = {
    "Rick and Morty": get_random_rick_and_morty_character,
    "Game of Thrones": get_random_got_character,
    # "Star Wars Character": get_random_star_wars_people, # Temporariamente desabilitado
    # "Star Wars Planet": get_random_star_wars_planets, # Temporariamente desabilitado
    # "Star Wars Starship": get_random_star_wars_starships, # Temporariamente desabilitado
    "D&D Race": get_dnd_races,
    "D&D Class": get_dnd_classes,
    "D&D Spell": get_dnd_spells,
    "Dragon Ball": get_dragonball_characters,
    "Kitsu Anime": get_random_kitsu_anime,
    "Deck of Cards": get_random_card,
    "Magic: The Gathering": get_random_mtg_card,
    "Valorant Agent": get_random_valorant_agent,
    # "Naruto Character": get_random_naruto_character, # Temporariamente desabilitado
    "Studio Ghibli": get_random_ghibli_film,
    "Amiibo": get_random_amiibo,
    "Minecraft Item": get_random_minecraft_item,
    "Minecraft Block": get_random_minecraft_block,
    "Minecraft Mob": get_random_minecraft_mob,
}

# APIs para 18+ ANOS: Podem conter conteúdo com violência, temas de guerra e/ou lutas complexas.
APIS_18_ANOS = {
    "Game of Thrones": get_random_got_character,
    # "Star Wars Character": get_random_star_wars_people, # Temporariamente desabilitado
    # "Star Wars Planet": get_random_star_wars_planets, # Temporariamente desabilitado
    # "Star Wars Starship": get_random_star_wars_starships, # Temporariamente desabilitado
    "Dragon Ball": get_dragonball_characters,
    "Kitsu Anime": get_random_kitsu_anime,
    "Deck of Cards": get_random_card,
    "Magic: The Gathering": get_random_mtg_card,
    "Valorant Agent": get_random_valorant_agent,
    # "Naruto Character": get_random_naruto_character, # Temporariamente desabilitado
    "Studio Ghibli": get_random_ghibli_film,
    "Amiibo": get_random_amiibo,
    "Minecraft Item": get_random_minecraft_item,
    "Minecraft Block": get_random_minecraft_block,
    "Minecraft Mob": get_random_minecraft_mob,
}

# --- ENDPOINTS DO SERVIDOR ---

# Rota principal que agora renderiza a página HTML
@app.route('/')
def home():
    """
    Renderiza a página inicial do gerador de crossover.
    """
    return render_template('index.html')

@app.route("/api/pokemon/random", methods=["GET"])
def get_random_pokemon():
    pokemon_list = get_pokemon_list()
    if not pokemon_list:
        return jsonify({"error": "Não foi possível obter a lista de Pokémon."}), 500
    
    pokemon_details = get_random_pokemon_details(pokemon_list)
    
    if pokemon_details:
        return jsonify(pokemon_details)
    else:
        return jsonify({"error": "Não foi possível obter um Pokémon aleatório."}), 500

@app.route("/api/rickandmorty/random", methods=["GET"])
def get_random_rick_and_morty():
    character = get_random_rick_and_morty_character()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Rick and Morty."}), 500

@app.route("/api/got/random", methods=["GET"])
def get_random_got():
    character = get_random_got_character()
    if character and character["name"]:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Game of Thrones."}), 500

@app.route("/api/starwars/character", methods=["GET"])
def get_random_star_wars_character_route():
    character = get_random_star_wars_people()
    if character and character["name"]:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Star Wars."}), 500

@app.route("/api/starwars/planet", methods=["GET"])
def get_random_star_wars_planet_route():
    planet = get_random_star_wars_planets()
    if planet and planet["name"]:
        return jsonify(planet)
    else:
        return jsonify({"error": "Não foi possível obter um planeta de Star Wars."}), 500

@app.route("/api/starwars/starship", methods=["GET"])
def get_random_star_wars_starship_route():
    starship = get_random_star_wars_starships()
    if starship and starship["name"]:
        return jsonify(starship)
    else:
        return jsonify({"error": "Não foi possível obter uma nave de Star Wars."}), 500

@app.route("/api/dragonball/random", methods=["GET"])
def get_random_dragonball():
    character = get_dragonball_characters()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Dragon Ball."}), 500

@app.route("/api/dnd/random/race", methods=["GET"])
def get_random_dnd_race_route():
    race = get_dnd_races()
    if race and race["name"]:
        return jsonify(race)
    else:
        return jsonify({"error": "Não foi possível obter uma raça de D&D."}), 500

@app.route("/api/dnd/random/class", methods=["GET"])
def get_random_dnd_class_route():
    dnd_class = get_dnd_classes()
    if dnd_class and dnd_class["name"]:
        return jsonify(dnd_class)
    else:
        return jsonify({"error": "Não foi possível obter uma classe de D&D."}), 500

@app.route("/api/dnd/random/spell", methods=["GET"])
def get_random_dnd_spell_route():
    spell = get_dnd_spells()
    if spell and spell["name"]:
        return jsonify(spell)
    else:
        return jsonify({"error": "Não foi possível obter um feitiço de D&D."}), 500

@app.route("/api/roblox/random", methods=["GET"])
def get_random_roblox():
    character = get_random_roblox_character()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Roblox."}), 500

@app.route("/api/marvel/random", methods=["GET"])
def get_random_marvel():
    character = get_random_marvel_character()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem da Marvel."}), 500
    
@app.route("/api/kitsu/random", methods=["GET"])
def get_random_kitsu():
    anime = get_random_kitsu_anime()
    if anime:
        return jsonify(anime)
    else:
        return jsonify({"error": "Não foi possível obter um anime de Kitsu."}), 500

@app.route("/api/deckofcards/random", methods=["GET"])
def get_random_deckofcards():
    card = get_random_card()
    if card:
        return jsonify(card)
    else:
        return jsonify({"error": "Não foi possível obter uma carta do baralho."}), 500

@app.route("/api/magicthegathering/random", methods=["GET"])
def get_random_magicthegathering():
    card = get_random_mtg_card()
    if card:
        return jsonify(card)
    else:
        return jsonify({"error": "Não foi possível obter uma carta de Magic."}), 500

@app.route("/api/valorant/random", methods=["GET"])
def get_random_valorant():
    agent = get_random_valorant_agent()
    if agent:
        return jsonify(agent)
    else:
        return jsonify({"error": "Não foi possível obter um agente de Valorant."}), 500

@app.route("/api/naruto/random", methods=["GET"])
def get_random_naruto():
    character = get_random_naruto_character()
    if character:
        return jsonify(character)
    else:
        return jsonify({"error": "Não foi possível obter um personagem de Naruto."}), 500

@app.route("/api/ghibli/random", methods=["GET"])
def get_random_ghibli():
    film = get_random_ghibli_film()
    if film:
        return jsonify(film)
    else:
        return jsonify({"error": "Não foi possível obter um filme do Studio Ghibli."}), 500

@app.route("/api/amiibo/random", methods=["GET"])
def get_random_amiibo_route():
    amiibo = get_random_amiibo()
    if amiibo:
        return jsonify(amiibo)
    else:
        return jsonify({"error": "Não foi possível obter um Amiibo."}), 500

@app.route("/api/minecraft/random", methods=["GET"])
def get_random_minecraft_route():
    api_list = {
        "Minecraft Item": get_random_minecraft_item,
        "Minecraft Block": get_random_minecraft_block,
        "Minecraft Mob": get_random_minecraft_mob
    }
    api_name = random.choice(list(api_list.keys()))
    item = api_list[api_name]()
    if item:
        return jsonify(item)
    else:
        return jsonify({"error": f"Não foi possível obter um item de {api_name}."}), 500

@app.route("/api/crossover", methods=["GET"])
def get_random_crossover_route():
    """
    Esta rota agora é um alias para a rota /api/crossover/random/18.
    Isso corrige o erro interno de 500 e garante que a aplicação
    retorne um resultado válido.
    """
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
        
    # Nova lógica para tentar combinações diferentes em caso de falha
    MAX_ATTEMPTS = 5
    for attempt in range(MAX_ATTEMPTS):
        try:
            api1_name = random.choice(api_names)
            api2_name = random.choice(api_names)
            # Garante que as duas APIs sejam diferentes
            while api1_name == api2_name:
                api2_name = random.choice(api_names)

            api1_func = api_list[api1_name]
            api2_func = api_list[api2_name]

            item1 = api1_func()
            item2 = api2_func()

            # Se ambos os itens forem obtidos com sucesso, retorna o resultado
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
            # Em caso de erro, apenas registra e tenta a próxima combinação
            print(f"❌ Tentativa {attempt + 1}/{MAX_ATTEMPTS} falhou. Erro: {e}")
            continue

    # Se todas as tentativas falharem, retorna um erro
    return jsonify({"error": "Não foi possível obter um crossover após várias tentativas. Algumas APIs podem estar offline."}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

