import requests
import random
import logging

# Configura o logger
logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(message)s')

BASE_URL = "https://minecraft-api.com/api"

def get_minecraft_data(endpoint):
    """
    Busca dados de um endpoint específico da API do Minecraft.
    """
    try:
        response = requests.get(f"{BASE_URL}/{endpoint}", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao conectar à API do Minecraft no endpoint {endpoint}: {e}")
        return None

def get_random_minecraft_item():
    """
    Busca um item aleatório na API do Minecraft.
    """
    data = get_minecraft_data("items")
    if data and "data" in data and len(data["data"]) > 0:
        item = random.choice(data["data"])
        logging.info(f"✅ Item de Minecraft obtido: {item.get('name')}")
        return {
            "name": item.get("name"),
            "image": item.get("image"),
            "description": item.get("description")
        }
    return None

def get_random_minecraft_block():
    """
    Busca um bloco aleatório na API do Minecraft.
    """
    data = get_minecraft_data("blocks")
    if data and "data" in data and len(data["data"]) > 0:
        block = random.choice(data["data"])
        logging.info(f"✅ Bloco de Minecraft obtido: {block.get('name')}")
        return {
            "name": block.get("name"),
            "image": block.get("image"),
            "description": block.get("description")
        }
    return None

def get_random_minecraft_mob():
    """
    Busca uma criatura aleatória na API do Minecraft.
    """
    data = get_minecraft_data("mobs")
    if data and "data" in data and len(data["data"]) > 0:
        mob = random.choice(data["data"])
        logging.info(f"✅ Criatura de Minecraft obtida: {mob.get('name')}")
        return {
            "name": mob.get("name"),
            "image": mob.get("image"),
            "description": mob.get("description")
        }
    return None
