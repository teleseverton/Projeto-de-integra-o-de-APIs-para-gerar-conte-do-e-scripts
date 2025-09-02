import requests

def get_star_wars_people():
    """Obtém lista de personagens de Star Wars"""
    try:
        response = requests.get("https://swapi.dev/api/people/")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_star_wars_planets():
    """Obtém lista de planetas de Star Wars"""
    try:
        response = requests.get("https://swapi.dev/api/planets/")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_star_wars_starships():
    """Obtém lista de naves de Star Wars"""
    try:
        response = requests.get("https://swapi.dev/api/starships/")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None