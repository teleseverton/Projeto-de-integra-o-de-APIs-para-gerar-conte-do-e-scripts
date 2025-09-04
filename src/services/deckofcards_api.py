import requests
import random
import logging

# Configura o logger
logging.basicConfig(level=logging.INFO)

def get_random_card():
    """
    Obtém uma carta aleatória da API Deck of Cards.
    """
    try:
        logging.info("⭐ Conectando à API Deck of Cards...")
        response = requests.get("https://deckofcardsapi.com/api/deck/new/draw/?count=1")
        response.raise_for_status()
        card_data = response.json()["cards"][0]
        
        name = f"{card_data['value']} of {card_data['suit']}".title()
        image_url = card_data["image"]

        logging.info(f"✅ Carta obtida: {name}")
        return {
            "name": name,
            "image": image_url
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter carta da API Deck of Cards: {e}")
        return None