import requests
import random
import logging

# Configura o logger
logging.basicConfig(level=logging.INFO)

def get_random_mtg_card():
    """
    Obtém uma carta aleatória da API Magic: The Gathering.
    A API não tem um endpoint para "aleatório", então a lógica é:
    1. Obter uma página aleatória de cartas.
    2. Escolher uma carta aleatória dessa página.
    """
    try:
        logging.info("⭐ Conectando à API Magic: The Gathering...")
        # A API tem muitas cartas, então vamos pegar uma página aleatória.
        # Existe um total de ~280 páginas com 100 cartas por página.
        random_page = random.randint(1, 280)
        response = requests.get(f"https://api.magicthegathering.io/v1/cards?page={random_page}")
        response.raise_for_status()
        cards = response.json()["cards"]
        
        if not cards:
            raise ValueError("Nenhuma carta encontrada na página.")
            
        random_card = random.choice(cards)
        
        name = random_card.get("name", "Nome desconhecido")
        image_url = random_card.get("imageUrl")

        logging.info(f"✅ Carta de Magic obtida: {name}")
        return {
            "name": name,
            "image": image_url
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter carta de Magic: {e}")
        return None
