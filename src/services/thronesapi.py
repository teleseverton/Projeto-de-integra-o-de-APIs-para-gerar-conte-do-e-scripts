import requests

def get_game_of_thrones_characters():
    """Obtém lista de personagens de Game of Thrones"""
    try:
        response = requests.get("https://thronesapi.com/api/v2/Characters")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_game_of_thrones_houses():
    """Obtém lista de casas de Game of Thrones"""
    try:
        response = requests.get("https://thronesapi.com/api/v2/Houses")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None