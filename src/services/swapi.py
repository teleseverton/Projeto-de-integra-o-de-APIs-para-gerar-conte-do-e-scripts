import requests
import logging
import random

def get_random_star_wars_people():
    """
    Obtém um personagem aleatório da API de Star Wars.
    """
    try:
        base_url = "https://swapi.tech/api/people/"
        
        count_response = requests.get(base_url, timeout=10)
        count_response.raise_for_status()
        total_count = count_response.json().get('total_records', 82)
        
        random_id = random.randint(1, total_count)
        
        url = f"{base_url}{random_id}"
        logging.info(f"⭐ Conectando à API de Star Wars para o personagem {random_id}...")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        character = data.get('result', {}).get('properties', {})
        
        return {
            "name": character.get('name', 'Nome Desconhecido'),
            "gender": character.get('gender', 'Gênero Desconhecido'),
        }
    
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter personagem de Star Wars: {e}")
        return None
    except Exception as e:
        logging.error(f"❌ Erro inesperado ao processar os dados de Star Wars: {e}")
        return None

def get_random_star_wars_planets():
    """
    Obtém um planeta aleatório da API de Star Wars.
    """
    try:
        base_url = "https://swapi.tech/api/planets/"
        
        count_response = requests.get(base_url, timeout=10)
        count_response.raise_for_status()
        total_count = count_response.json().get('total_records', 60)
        
        random_id = random.randint(1, total_count)
        
        url = f"{base_url}{random_id}"
        logging.info(f"⭐ Conectando à API de Star Wars para o planeta {random_id}...")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        planet = data.get('result', {}).get('properties', {})
        
        return {
            "name": planet.get('name', 'Nome Desconhecido'),
            "climate": planet.get('climate', 'Clima Desconhecido'),
        }
    
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter planeta de Star Wars: {e}")
        return None
    except Exception as e:
        logging.error(f"❌ Erro inesperado ao processar os dados de Star Wars: {e}")
        return None

def get_random_star_wars_starships():
    """
    Obtém uma nave estelar aleatória da API de Star Wars.
    """
    try:
        base_url = "https://swapi.tech/api/starships/"
        
        count_response = requests.get(base_url, timeout=10)
        count_response.raise_for_status()
        total_count = count_response.json().get('total_records', 36)
        
        random_id = random.randint(1, total_count)
        
        url = f"{base_url}{random_id}"
        logging.info(f"⭐ Conectando à API de Star Wars para a nave {random_id}...")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        starship = data.get('result', {}).get('properties', {})
        
        return {
            "name": starship.get('name', 'Nome Desconhecido'),
            "model": starship.get('model', 'Modelo Desconhecido'),
        }
    
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter nave estelar de Star Wars: {e}")
        return None
    except Exception as e:
        logging.error(f"❌ Erro inesperado ao processar os dados de Star Wars: {e}")
        return None
