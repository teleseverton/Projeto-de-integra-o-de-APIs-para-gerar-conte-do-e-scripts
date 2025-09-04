import requests
import random
import logging

# Configura o logger
logging.basicConfig(level=logging.INFO)

def get_random_naruto_character():
    """
    Obtém um personagem aleatório da API de Naruto.
    """
    try:
        logging.info("⭐ Conectando à API de Naruto...")
        response = requests.get("https://naruto-api.herokuapp.com/api/v1/characters")
        response.raise_for_status()
        characters = response.json()["characters"]
        
        random_character = random.choice(characters)
        
        name = random_character["name"]
        
        # A API retorna um array de imagens, vamos pegar a primeira
        image_url = random_character["images"][0] if random_character["images"] else None

        logging.info(f"✅ Personagem de Naruto obtido: {name}")
        return {
            "name": name,
            "image": image_url
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter personagem da API de Naruto: {e}")
        return None
