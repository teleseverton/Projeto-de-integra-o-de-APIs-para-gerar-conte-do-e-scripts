import requests
import random
import logging

def get_random_naruto_character():
    """
    Obtém um personagem aleatório da API de Naruto (narutoql.vercel.app).
    """
    try:
        # URL da API
        url = "https://narutoql.vercel.app/api/characters"
        
        logging.info("⭐ Conectando à API de Naruto...")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        characters = data.get('characters', [])
        
        if not characters:
            logging.warning("⚠️ A API de Naruto retornou uma lista vazia de personagens.")
            return None

        # Seleciona um personagem aleatório da lista
        character = random.choice(characters)
        
        return {
            "name": character.get('name', 'Nome Desconhecido'),
            "image": character.get('images', [None])[0]
        }
    
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter personagem da API de Naruto: {e}")
        return None
    except Exception as e:
        logging.error(f"❌ Erro inesperado ao processar os dados de Naruto: {e}")
        return None




