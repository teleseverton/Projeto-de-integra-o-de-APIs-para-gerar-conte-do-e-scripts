import requests
import random
import logging

# Configura o logger para a exibição de logs
logging.basicConfig(level=logging.INFO)

def get_random_kitsu_anime():
    """
    Obtém um anime aleatório da API do Kitsu.
    A API do Kitsu não tem um endpoint para "aleatório", então a lógica é:
    1. Obter a contagem total de animes.
    2. Escolher um offset aleatório.
    3. Fazer uma nova requisição para obter um único item nesse offset.
    """
    try:
        logging.info("⭐ Conectando à API do Kitsu...")
        # Primeiro, obtenha a contagem total para calcular o offset
        total_anime_response = requests.get("https://kitsu.io/api/edge/anime")
        total_anime_response.raise_for_status()
        total_count = total_anime_response.json()["meta"]["count"]

        # Escolha um offset aleatório para obter um anime específico
        random_offset = random.randint(0, total_count - 1)
        
        # Faça a requisição para o anime aleatório
        anime_response = requests.get(
            f"https://kitsu.io/api/edge/anime?page[limit]=1&page[offset]={random_offset}"
        )
        anime_response.raise_for_status()
        anime_data = anime_response.json()["data"][0]["attributes"]
        
        # Extraia os dados relevantes
        title = anime_data.get("canonicalTitle", "Título desconhecido")
        image_url = anime_data.get("posterImage", {}).get("original")

        logging.info(f"✅ Anime do Kitsu obtido: {title}")
        return {
            "name": title,
            "image": image_url
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter anime do Kitsu: {e}")
        return None
