import requests
import random

def get_pokemon_list():
    """
    Obtém uma lista de todos os Pokémon da PokeAPI.
    Retorna uma lista de nomes ou None em caso de erro.
    """
    try:
        url = "https://pokeapi.co/api/v2/pokemon?limit=10000"
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Levanta um erro para códigos de status HTTP ruins
        
        data = response.json()
        pokemon_names = [pokemon['name'] for pokemon in data.get('results', [])]
        return pokemon_names
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter a lista de Pokémon: {e}")
        return None

def get_random_pokemon_details(pokemon_list):
    """
    Obtém os detalhes de um Pokémon aleatório da lista.
    Retorna um dicionário com os detalhes ou None em caso de erro.
    """
    if not pokemon_list:
        return None
        
    random_pokemon_name = random.choice(pokemon_list)
    
    try:
        url = f"https://pokeapi.co/api/v2/pokemon/{random_pokemon_name}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Extrai os dados relevantes
        pokemon_details = {
            "name": data.get("name").capitalize(),
            "id": data.get("id"),
            "height": data.get("height"),
            "weight": data.get("weight"),
            "types": [t['type']['name'].capitalize() for t in data.get("types", [])],
            "image": data.get("sprites", {}).get("front_default")
        }
        
        return pokemon_details
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter detalhes do Pokémon: {e}")
        return None