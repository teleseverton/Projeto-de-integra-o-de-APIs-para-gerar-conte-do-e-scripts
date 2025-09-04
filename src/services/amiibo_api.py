import requests
import random
import logging

# Configura o logger
logging.basicConfig(level=logging.INFO)

def get_random_amiibo():
    """
    Obtém um Amiibo aleatório da API.
    """
    try:
        logging.info("⭐ Conectando à API de Amiibo...")
        response = requests.get("https://www.amiiboapi.com/api/amiibo/")
        response.raise_for_status()
        amiibos = response.json()["amiibo"]
        
        random_amiibo = random.choice(amiibos)
        
        name = random_amiibo["character"]
        image_url = random_amiibo["image"]

        logging.info(f"✅ Amiibo obtido: {name}")
        return {
            "name": name,
            "image": image_url
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter Amiibo da API: {e}")
        return None