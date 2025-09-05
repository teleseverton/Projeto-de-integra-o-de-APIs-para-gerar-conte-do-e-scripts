import requests
import random
import logging

# Nota: A API oficial da Marvel requer chaves de API para autenticação.
# Para evitar a necessidade de configuração complexa, este serviço
# simula uma resposta da API com dados fixos para fins de demonstração.

def get_random_marvel_character():
    """
    Simula a busca por um personagem aleatório da Marvel.
    
    Returns:
        dict: Um dicionário com os detalhes de um personagem aleatório.
              Retorna um dicionário vazio se a busca falhar (neste caso,
              a simulação sempre retornará dados).
    """
    logging.info("Simulando a busca por um personagem aleatório da Marvel...")
    
    # Dados de exemplo para simular a resposta da API
    characters = [
        {"name": "Spider-Man", "real_name": "Peter Parker", "affiliation": "Avengers", "abilities": "Super-força, agilidade, sentido aranha"},
        {"name": "Iron Man", "real_name": "Tony Stark", "affiliation": "Avengers", "abilities": "Gênio, bilionário, playboy, filantropo, armadura de alta tecnologia"},
        {"name": "Captain America", "real_name": "Steve Rogers", "affiliation": "Avengers", "abilities": "Super-força, agilidade, cura acelerada, escudo de vibranium"},
        {"name": "Black Widow", "real_name": "Natasha Romanoff", "affiliation": "S.H.I.E.L.D.", "abilities": "Mestre em artes marciais, espionagem, habilidades táticas"}
    ]
    
    try:
        # A API oficial da Marvel requer autenticação e pode falhar,
        # mas aqui nós apenas escolhemos um personagem aleatório da nossa lista.
        random_character = random.choice(characters)
        logging.info(f"Personagem encontrado: {random_character.get('name')}")
        return random_character
    except Exception as e:
        logging.error(f"Erro inesperado durante a simulação da API da Marvel: {e}")
        return {}

if __name__ == '__main__':
    # Exemplo de uso para teste
    character_info = get_random_marvel_character()
    if character_info:
        print("Detalhes do personagem:")
        for key, value in character_info.items():
            print(f"- {key}: {value}")
    else:
        print("Não foi possível buscar um personagem.")
