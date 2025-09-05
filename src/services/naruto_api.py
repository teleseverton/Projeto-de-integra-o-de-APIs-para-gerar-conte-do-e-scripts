import requests
import random
import logging

# Define a URL base da API do Naruto
BASE_URL = "https://dattebayo-api.onrender.com/characters"

def get_random_naruto_character():
    """
    Busca um personagem aleatório da API do Naruto.

    Returns:
        dict: Um dicionário com os detalhes de um personagem aleatório.
              Retorna um dicionário vazio se a busca falhar.
    """
    logging.info("Buscando um personagem aleatório da API do Naruto...")
    try:
        response = requests.get(BASE_URL)
        response.raise_for_status()  # Lança uma exceção para códigos de status HTTP de erro
        
        data = response.json()
        
        # A API retorna um dicionário com uma chave 'characters' que contém a lista.
        characters = data.get('characters', [])
        
        if characters:
            random_character = random.choice(characters)
            logging.info(f"Personagem encontrado: {random_character.get('name')}")
            return random_character
        else:
            logging.warning("Nenhum personagem encontrado na resposta da API.")
            return {}
            
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao buscar dados da API do Naruto: {e}")
        return {}
    except ValueError as e:
        logging.error(f"Erro ao decodificar JSON da resposta da API do Naruto: {e}")
        return {}

if __name__ == '__main__':
    # Exemplo de uso para teste
    character_info = get_random_naruto_character()
    if character_info:
        print("Detalhes do personagem:")
        for key, value in character_info.items():
            print(f"- {key}: {value}")
    else:
        print("Não foi possível buscar um personagem.")
