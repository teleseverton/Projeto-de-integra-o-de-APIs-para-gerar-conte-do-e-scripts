import requests
import random

def get_random_got_character():
    """
    Obtém um personagem aleatório da API de Game of Thrones.
    """
    try:
        response = requests.get("https://thronesapi.com/api/v2/Characters")
        response.raise_for_status()
        characters = response.json()
        
        # Garante que a lista de personagens não está vazia.
        if not characters:
            print("⚠️ Nenhum personagem encontrado na API de Game of Thrones.")
            return None
            
        # Seleciona um personagem aleatório da lista
        random_character = random.choice(characters)
        
        # Retorna o nome do personagem e a imagem, se existirem
        return {
            "name": random_character.get('fullName'),
            "image": random_character.get('imageUrl')
        }
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter personagem de Game of Thrones: {e}")
        return None

def get_game_of_thrones_houses():
    """Obtém lista de casas de Game of Thrones"""
    try:
        response = requests.get("https://thronesapi.com/api/v2/Houses")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter casas de Game of Thrones: {e}")
        return None
