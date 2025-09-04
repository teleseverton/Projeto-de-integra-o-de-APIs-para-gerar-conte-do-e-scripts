import requests
import random

def get_random_rick_and_morty_character():
    """
    Obtém um personagem aleatório da API do Rick and Morty.
    """
    try:
        # Primeiro, obtemos o número total de personagens para poder escolher um aleatório
        url_count = "https://rickandmortyapi.com/api/character"
        response_count = requests.get(url_count, timeout=10)
        response_count.raise_for_status()
        
        count_data = response_count.json()
        total_characters = count_data['info']['count']
        
        # Escolhe um ID de personagem aleatório
        random_id = random.randint(1, total_characters)
        
        # Em seguida, obtém os detalhes desse personagem específico
        url_char = f"https://rickandmortyapi.com/api/character/{random_id}"
        response_char = requests.get(url_char, timeout=10)
        response_char.raise_for_status()
        
        character_data = response_char.json()
        
        # Extrai os dados relevantes
        character_details = {
            "name": character_data.get("name"),
            "status": character_data.get("status"),
            "species": character_data.get("species"),
            "image": character_data.get("image")
        }
        
        return character_details
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter personagem de Rick and Morty: {e}")
        return None

