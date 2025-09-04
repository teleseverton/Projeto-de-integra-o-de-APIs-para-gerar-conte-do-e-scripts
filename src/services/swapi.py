import requests
import random
import os

def get_random_star_wars_people():
    """Obtém um personagem aleatório da SWAPI."""
    try:
        response = requests.get("https://swapi.dev/api/people/")
        response.raise_for_status()
        data = response.json()
        people = data.get('results', [])
        
        # Seleciona um personagem aleatório da lista.
        random_person = random.choice(people)
        return {"name": random_person['name']}
    except (requests.exceptions.RequestException, IndexError, KeyError) as e:
        print(f"❌ Erro ao obter personagem de Star Wars: {e}")
        return None

def get_random_star_wars_planets():
    """Obtém um planeta aleatório da SWAPI."""
    try:
        response = requests.get("https://swapi.dev/api/planets/")
        response.raise_for_status()
        data = response.json()
        planets = data.get('results', [])
        
        # Seleciona um planeta aleatório da lista.
        random_planet = random.choice(planets)
        return {"name": random_planet['name']}
    except (requests.exceptions.RequestException, IndexError, KeyError) as e:
        print(f"❌ Erro ao obter planeta de Star Wars: {e}")
        return None

def get_random_star_wars_starships():
    """Obtém uma nave estelar aleatória da SWAPI."""
    try:
        response = requests.get("https://swapi.dev/api/starships/")
        response.raise_for_status()
        data = response.json()
        starships = data.get('results', [])
        
        # Seleciona uma nave aleatória da lista.
        random_starship = random.choice(starships)
        return {"name": random_starship['name']}
    except (requests.exceptions.RequestException, IndexError, KeyError) as e:
        print(f"❌ Erro ao obter nave estelar de Star Wars: {e}")
        return None
