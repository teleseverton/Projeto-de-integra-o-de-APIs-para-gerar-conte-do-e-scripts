import requests
import random
import logging

# Configura o logger
logging.basicConfig(level=logging.INFO)

def get_random_valorant_agent():
    """
    Obtém um agente aleatório da API do Valorant.
    A API tem um endpoint que retorna todos os agentes.
    """
    try:
        logging.info("⭐ Conectando à API do Valorant...")
        # O endpoint 'isPlayableCharacter=true' garante que só agentes jogáveis serão retornados
        response = requests.get("https://valorant-api.com/v1/agents?isPlayableCharacter=true")
        response.raise_for_status()
        agents = response.json()["data"]
        
        random_agent = random.choice(agents)
        
        name = random_agent["displayName"]
        # Usa a imagem full portrait, que é mais detalhada
        image_url = random_agent["fullPortrait"]

        logging.info(f"✅ Agente de Valorant obtido: {name}")
        return {
            "name": name,
            "image": image_url
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter agente da API do Valorant: {e}")
        return None
