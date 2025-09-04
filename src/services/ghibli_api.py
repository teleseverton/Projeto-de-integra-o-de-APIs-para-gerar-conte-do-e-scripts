import requests
import random
import logging

# Configura o logger
logging.basicConfig(level=logging.INFO)

def get_random_ghibli_film():
    """
    Obtém um filme aleatório da API do Studio Ghibli.
    """
    try:
        logging.info("⭐ Conectando à API do Studio Ghibli...")
        response = requests.get("https://ghibliapi.vercel.app/films")
        response.raise_for_status()
        films = response.json()
        
        random_film = random.choice(films)
        
        title = random_film["title"]
        image_url = random_film["image"]

        logging.info(f"✅ Filme do Studio Ghibli obtido: {title}")
        return {
            "name": title,
            "image": image_url
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter filme da API do Studio Ghibli: {e}")
        return None