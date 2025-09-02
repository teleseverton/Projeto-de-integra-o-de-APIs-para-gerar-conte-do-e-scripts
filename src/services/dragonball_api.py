import requests

def get_dragonball_characters():
    """Obtém lista de personagens de Dragon Ball"""
    try:
        response = requests.get("https://dragonball-api.com/api/characters")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_dragonball_character_by_id(character_id):
    """Obtém detalhes de um personagem específico de Dragon Ball"""
    try:
        response = requests.get(f"https://dragonball-api.com/api/characters/{character_id}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_dragonball_planets():
    """Obtém lista de planetas de Dragon Ball"""
    try:
        response = requests.get("https://dragonball-api.com/api/planets")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_dragonball_transformaciones():
    """Obtém lista de transformações disponíveis"""
    # Como a API não tem endpoint específico para transformações, simulamos algumas
    transformaciones = [
        {"nombre": "Super Saiyajin", "nivel": 1, "multiplicador_ki": 50},
        {"nombre": "Super Saiyajin 2", "nivel": 2, "multiplicador_ki": 100},
        {"nombre": "Super Saiyajin 3", "nivel": 3, "multiplicador_ki": 400},
        {"nombre": "Dios Saiyajin", "nivel": 4, "multiplicador_ki": 1000},
        {"nombre": "Ultra Instinto", "nivel": 5, "multiplicador_ki": 50000},
        {"nombre": "Kaio-Ken", "nivel": 1, "multiplicador_ki": 20},
        {"nombre": "Forma Definitiva", "nivel": 3, "multiplicador_ki": 300},
        {"nombre": "Forma de Androide", "nivel": 2, "multiplicador_ki": 150}
    ]
    return transformaciones

def get_dragonball_esferas():
    """Obtém informações sobre as Esferas do Dragão"""
    try:
        response = requests.get("https://dragonball-api.com/api/dragon-balls")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        # Fallback caso a API não esteja disponível
        return {
            "esferas": [
                {"numero": 1, "estrella": 1, "planeta": "Tierra"},
                {"numero": 2, "estrella": 2, "planeta": "Tierra"},
                {"numero": 3, "estrella": 3, "planeta": "Tierra"},
                {"numero": 4, "estrella": 4, "planeta": "Tierra"},
                {"numero": 5, "estrella": 5, "planeta": "Tierra"},
                {"numero": 6, "estrella": 6, "planeta": "Tierra"},
                {"numero": 7, "estrella": 7, "planeta": "Tierra"}
            ]
        }