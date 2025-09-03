import requests
import random
import os
from dotenv import load_dotenv
from flask import Flask, jsonify
from .crossover.combinações import get_random_crossover

# Carrega as variáveis do arquivo .env
load_dotenv()

app = Flask(__name__)

# --- FUNÇÕES DE API ---

def get_pokemon_list():
    try:
        response = requests.get("https://pokeapi.co/api/v2/pokemon/?limit=150")
        response.raise_for_status()
        return response.json()["results"]
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter lista de Pokémon: {e}")
        return None

def get_random_pokemon_details(pokemon_list):
    if not pokemon_list:
        return None
    
    random_pokemon_entry = random.choice(pokemon_list)
    pokemon_details = requests.get(random_pokemon_entry["url"]).json()
    
    name = pokemon_details["name"].capitalize()
    image_url = pokemon_details["sprites"]["front_default"]
    
    return {
        "name": name,
        "image": image_url
    }

def get_random_rick_and_morty_character():
    try:
        response = requests.get("https://rickandmortyapi.com/api/character")
        response.raise_for_status()
        characters = response.json()["results"]
        random_character = random.choice(characters)
        return {
            "name": random_character["name"],
            "image": random_character["image"]
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter personagem de Rick and Morty: {e}")
        return None

# Todas as APIs abaixo serão ativadas, pois o Heroku não tem restrições de firewall.

def get_random_got_character():
    try:
        response = requests.get("https://anapioficeandfire.com/api/characters")
        response.raise_for_status()
        characters = response.json()
        character = random.choice(characters)
        return {
            "name": character["name"],
            "image": None # A API de GOT não tem imagens, então vamos deixar como None
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter personagem de Game of Thrones: {e}")
        return None

def get_random_star_wars_people():
    try:
        response = requests.get("https://swapi.dev/api/people/")
        response.raise_for_status()
        people = response.json()["results"]
        random_person = random.choice(people)
        return {
            "name": random_person["name"],
            "image": None # A API de Star Wars não tem imagens, então vamos deixar como None
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter personagem de Star Wars: {e}")
        return None

def get_random_star_wars_planets():
    try:
        response = requests.get("https://swapi.dev/api/planets/")
        response.raise_for_status()
        planets = response.json()["results"]
        random_planet = random.choice(planets)
        return {
            "name": random_planet["name"],
            "image": None # A API de Star Wars não tem imagens, então vamos deixar como None
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter planeta de Star Wars: {e}")
        return None

def get_random_star_wars_starships():
    try:
        response = requests.get("https://swapi.dev/api/starships/")
        response.raise_for_status()
        starships = response.json()["results"]
        random_starship = random.choice(starships)
        return {
            "name": random_starship["name"],
            "image": None # A API de Star Wars não tem imagens, então vamos deixar como None
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter nave de Star Wars: {e}")
        return None

def get_dragonball_characters():
    try:
        response = requests.get("https://dragonball-api.com/api/characters")
        response.raise_for_status()
        characters = response.json()
        random_character = random.choice(characters)
        return {
            "name": random_character["name"],
            "image": random_character["image"]
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter personagem de Dragon Ball: {e}")
        return None

def get_dnd_races():
    try:
        response = requests.get("https://www.dnd5eapi.co/api/races")
        response.raise_for_status()
        races = response.json()["results"]
        random_race = random.choice(races)
        return {
            "name": random_race["name"],
            "url": random_race["url"]
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter raça de D&D: {e}")
        return None

def get_dnd_classes():
    try:
        response = requests.get("https://www.dnd5eapi.co/api/classes")
        response.raise_for_status()
        classes = response.json()["results"]
        random_class = random.choice(classes)
        return {
            "name": random_class["name"],
            "url": random_class["url"]
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter classe de D&D: {e}")
        return None

def get_dnd_spells():
    try:
        response = requests.get("https://www.dnd5eapi.co/api/spells")
        response.raise_for_status()
        spells = response.json()["results"]
        random_spell = random.choice(spells)
        return {
            "name": random_spell["name"],
            "url": random_spell["url"]
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter feitiço de D&D: {e}")
        return None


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

@app.route("/api/crossover/random", methods=["GET"])
def get_crossover():
    """Endpoint para gerar um crossover aleatório."""
    crossover_data = get_random_crossover()
    if crossover_data:
        return jsonify(crossover_data)
    else:
        return jsonify({"error": "Não foi possível gerar um crossover."}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

