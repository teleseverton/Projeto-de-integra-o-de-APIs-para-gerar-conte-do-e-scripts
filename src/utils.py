import requests
import random
import logging

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_random_valorant_agent():
    """
    Busca um agente aleatório do Valorant com todos os detalhes (descrição, habilidades, etc).
    """
    try:
        # 1. Busca todos os agentes para obter uma lista de UUIDs
        response = requests.get("https://valorant-api.com/v1/agents?isPlayableCharacter=true")
        response.raise_for_status()
        agents = response.json().get('data', [])

        if not agents:
            return None

        # 2. Escolhe um agente aleatório da lista
        random_agent_data = random.choice(agents)
        agent_uuid = random_agent_data['uuid']

        # 3. Faz uma segunda chamada para obter os dados completos do agente, em português
        agent_details_response = requests.get(f"https://valorant-api.com/v1/agents/{agent_uuid}?language=pt-BR")
        agent_details_response.raise_for_status()
        agent_details = agent_details_response.json().get('data', {})

        return agent_details

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados do Valorant: {e}")
        return None

def get_random_dragonball_character():
    """
    Busca um personagem aleatório da API de Dragon Ball.
    """
    try:
        response = requests.get("https://dragonballapi.com/api/characters")
        response.raise_for_status()
        characters = response.json().get('items', [])
        
        if not characters:
            return None

        random_character = random.choice(characters)
        return random_character

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da API Dragon Ball: {e}")
        return None

def get_random_naruto_character():
    """
    Busca um personagem aleatório da API de Naruto.
    """
    try:
        response = requests.get("https://narutodb.xyz/api/character?page=1&limit=2000")
        response.raise_for_status()
        characters = response.json().get('characters', [])
        
        if not characters:
            return None

        random_character = random.choice(characters)
        return random_character

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da API Naruto: {e}")
        return None

def get_random_star_wars_people():
    """
    Busca um personagem aleatório da API de Star Wars.
    """
    try:
        response = requests.get("https://swapi.dev/api/people/")
        response.raise_for_status()
        people = response.json().get('results', [])
        
        if not people:
            return None
        
        random_person = random.choice(people)
        return random_person

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da API Star Wars (Pessoas): {e}")
        return None

def get_random_star_wars_planets():
    """
    Busca um planeta aleatório da API de Star Wars.
    """
    try:
        response = requests.get("https://swapi.dev/api/planets/")
        response.raise_for_status()
        planets = response.json().get('results', [])
        
        if not planets:
            return None
        
        random_planet = random.choice(planets)
        return random_planet

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da API Star Wars (Planetas): {e}")
        return None

def get_random_star_wars_starships():
    """
    Busca uma nave aleatória da API de Star Wars.
    """
    try:
        response = requests.get("https://swapi.dev/api/starships/")
        response.raise_for_status()
        starships = response.json().get('results', [])
        
        if not starships:
            return None
        
        random_starship = random.choice(starships)
        return random_starship

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da API Star Wars (Naves): {e}")
        return None

def get_random_rick_and_morty_character():
    """
    Busca um personagem aleatório da API de Rick and Morty.
    """
    try:
        response = requests.get("https://rickandmortyapi.com/api/character")
        response.raise_for_status()
        characters = response.json().get('results', [])

        if not characters:
            return None

        random_character = random.choice(characters)
        return random_character

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao obter dados da API Rick and Morty: {e}")
        return None
