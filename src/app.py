import requests
import random
import os
from dotenv import load_dotenv
from flask import Flask, jsonify

# Carrega as variáveis do arquivo .env
load_dotenv()

# Importações relativas para que o Heroku encontre os módulos
from .services.dnd_api import get_dnd_races, get_dnd_classes, get_dnd_spells
from .services.dragonball_api import get_dragonball_characters
from .services.marvel_api import get_random_marvel_character
from .services.pokeapi import get_pokemon_list, get_random_pokemon_details
from .services.rick_and_morty_api import get_random_rick_and_morty_character
from .services.roblox_api import get_random_roblox_character
from .services.swapi import get_random_star_wars_people, get_random_star_wars_planets, get_random_star_wars_starships
from .services.thronesapi import get_random_got_character
from .crossover import get_random_crossover

app = Flask(__name__)

# --- ENDPOINTS DO SERVIDOR ---

@app.route("/")
def hello_world():
    return "Hello, World!"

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

@app.route("/api/crossover", methods=["GET"])
def get_random_crossover_route():
    crossover_data = get_random_crossover()
    if crossover_data:
        return jsonify(crossover_data)
    else:
        return jsonify({"error": "Não foi possível obter um crossover."}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
