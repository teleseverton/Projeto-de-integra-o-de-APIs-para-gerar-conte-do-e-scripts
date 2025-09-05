import requests
import random
import hashlib
import time
import os
from dotenv import load_dotenv
from flask import Flask, jsonify

# Carrega as variáveis do arquivo .env
load_dotenv()

app = Flask(__name__)

# --- CONFIGURAÇÕES E FUNÇÕES DE API ---
# Suas chaves da Marvel, agora obtidas do .env
MARVEL_PUBLIC_KEY = os.getenv("MARVEL_PUBLIC_KEY")
MARVEL_PRIVATE_KEY = os.getenv("MARVEL_PRIVATE_KEY")

def get_star_wars_people():
    try:
        response = requests.get("https://swapi.dev/api/people/")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro na requisição à SWAPI: {e}")
        return None

def get_dnd_races():
    try:
        response = requests.get("https://www.dnd5eapi.co/api/races")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro na requisição à D&D API: {e}")
        return None

def get_game_of_thrones_characters():
    try:
        response = requests.get("https://thronesapi.com/api/v2/Characters")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro na requisição à ThronesAPI: {e}")
        return None

def get_pokemon_list():
    try:
        response = requests.get("https://pokeapi.co/api/v2/pokemon/?limit=150")
        response.raise_for_status()
        return response.json()["results"]
    except requests.exceptions.RequestException as e:
        print(f"Erro ao obter lista de Pokémon: {e}")
        return None

def get_marvel_characters():
    if not MARVEL_PUBLIC_KEY or not MARVEL_PRIVATE_KEY:
        print("❌ Chaves da API da Marvel não configuradas.")
        return None

    ts = str(time.time())
    m = hashlib.md5()
    m.update(ts.encode('utf-8'))
    m.update(MARVEL_PRIVATE_KEY.encode('utf-8'))
    m.update(MARVEL_PUBLIC_KEY.encode('utf-8'))
    hash_auth = m.hexdigest()

    params = {
        'ts': ts,
        'apikey': MARVEL_PUBLIC_KEY,
        'hash': hash_auth,
        'limit': 100,
        'orderBy': 'name'
    }

    try:
        response = requests.get(
            "https://gateway.marvel.com/v1/public/characters",
            params=params
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro na requisição à API da Marvel: {e}")
        return None

# --- ENDPOINTS DO SERVIDOR ---

@app.route("/crossover/random", methods=["GET"])
def get_random_crossover():
    apis = ["swapi", "dnd_api", "thronesapi", "pokeapi", "marvel"]
    
    escolha1 = random.choice(apis)
    escolha2 = random.choice([api for api in apis if api != escolha1])

    try:
        personagem1 = None
        if escolha1 == "swapi":
            response1 = get_star_wars_people()
            if response1 and 'results' in response1:
                personagem1 = random.choice(response1['results'])['name']
        elif escolha1 == "dnd_api":
            response1 = get_dnd_races()
            if response1 and 'results' in response1:
                personagem1 = random.choice(response1['results'])['name']
        elif escolha1 == "thronesapi":
            response1 = get_game_of_thrones_characters()
            if response1:
                personagem1 = random.choice(response1)['fullName']
        elif escolha1 == "pokeapi":
            response1 = get_pokemon_list()
            if response1:
                personagem1 = random.choice(response1)['name'].capitalize()
        elif escolha1 == "marvel":
            response1 = get_marvel_characters()
            if response1 and 'data' in response1 and 'results' in response1['data']:
                personagem1 = random.choice(response1['data']['results'])['name']
        
        personagem2 = None
        if escolha2 == "swapi":
            response2 = get_star_wars_people()
            if response2 and 'results' in response2:
                personagem2 = random.choice(response2['results'])['name']
        elif escolha2 == "dnd_api":
            response2 = get_dnd_races()
            if response2 and 'results' in response2:
                personagem2 = random.choice(response2['results'])['name']
        elif escolha2 == "thronesapi":
            response2 = get_game_of_thrones_characters()
            if response2:
                personagem2 = random.choice(response2)['fullName']
        elif escolha2 == "pokeapi":
            response2 = get_pokemon_list()
            if response2:
                personagem2 = random.choice(response2)['name'].capitalize()
        elif escolha2 == "marvel":
            response2 = get_marvel_characters()
            if response2 and 'data' in response2 and 'results' in response2['data']:
                personagem2 = random.choice(response2['data']['results'])['name']

        if personagem1 and personagem2:
            return jsonify({
                "personagem1": personagem1,
                "universo1": escolha1,
                "personagem2": personagem2,
                "universo2": escolha2,
                "crossover_idea": f"{personagem1} vs. {personagem2}"
            })
        else:
            return jsonify({"error": "Não foi possível gerar um crossover. Tente novamente."}), 500

    except Exception as e:
        return jsonify({"error": f"Erro inesperado: {e}"}), 500

@app.route("/pokemon/random", methods=["GET"])
def get_random_pokemon():
    pokemon_list = get_pokemon_list()
    if not pokemon_list:
        return jsonify({"error": "Não foi possível obter a lista de Pokémon."}), 500

    random_pokemon = random.choice(pokemon_list)
    pokemon_details = requests.get(random_pokemon["url"]).json()
    
    name = pokemon_details["name"].capitalize()
    types = [t["type"]["name"].capitalize() for t in pokemon_details["types"]]
    image_url = pokemon_details["sprites"]["front_default"]

    response_data = {
        "name": name,
        "types": types,
        "image_url": image_url
    }
    return jsonify(response_data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
