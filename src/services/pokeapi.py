import requests

def get_pokemon_list(limit=100):
    """Obtém lista de Pokémon com limite personalizado"""
    try:
        response = requests.get(f"https://pokeapi.co/api/v2/pokemon?limit={limit}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_pokemon_details(url):
    """Obtém detalhes completos de um Pokémon"""
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_pokemon_types():
    """Obtém lista de tipos de Pokémon"""
    try:
        response = requests.get("https://pokeapi.co/api/v2/type/")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None