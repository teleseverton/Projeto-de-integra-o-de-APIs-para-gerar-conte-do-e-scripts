import requests
import logging
import os
from datetime import datetime

# Configura o logger para a exibição de logs
logging.basicConfig(level=logging.INFO)

# --- CHAVE DA API DA NASA ---
NASA_API_KEY = os.getenv("NASA_API_KEY") or "SUA_CHAVE_DE_API_AQUI" 

def get_nasa_sentry_data(api_key):
    """Obtém dados de objetos Sentry da API da NASA."""
    try:
        url = f"https://api.nasa.gov/neo/rest/v1/sentry?api_key={api_key}"
        logging.info("⭐ Conectando à API da NASA (Sentry)...")
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        logging.info("✅ Dados Sentry da NASA obtidos com sucesso.")
        return data
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter dados Sentry da NASA: {e}")
        return None

def get_nasa_neows_data(api_key, start_date, end_date):
    """Obtém dados de objetos próximos à Terra (NeoWs) para um intervalo de datas."""
    try:
        url = f"https://api.nasa.gov/neo/rest/v1/feed?start_date={start_date}&end_date={end_date}&api_key={api_key}"
        logging.info("⭐ Conectando à API da NASA (NeoWs)...")
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        logging.info("✅ Dados NeoWs da NASA obtidos com sucesso.")
        return data
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter dados NeoWs da NASA: {e}")
        return None

def get_nasa_apod(api_key):
    """Obtém a Astronomy Picture of the Day (APOD)."""
    try:
        url = f"https://api.nasa.gov/planetary/apod?api_key={api_key}"
        logging.info("⭐ Conectando à API da NASA (APOD)...")
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        logging.info(f"✅ Imagem APOD da NASA obtida: {data.get('title', 'N/A')}")
        return data
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter APOD da NASA: {e}")
        return None

def get_nasa_earth_imagery(api_key, lat, lon, date, dim=0.25):
    """Obtém uma imagem de satélite da Terra para uma latitude e longitude específicas."""
    try:
        url = f"https://api.nasa.gov/planetary/earth/imagery?lon={lon}&lat={lat}&date={date}&dim={dim}&api_key={api_key}"
        logging.info(f"⭐ Conectando à API da NASA (Earth Imagery) para lat: {lat}, lon: {lon}, data: {date}...")
        response = requests.get(url)
        response.raise_for_status()
        
        if 'image/jpeg' in response.headers['content-type']:
            logging.info("✅ Imagem da Terra da NASA obtida com sucesso.")
            return response.content
        else:
            logging.warning("⚠️ Retorno inesperado da API da NASA (Earth Imagery).")
            return None

    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro ao obter imagem da Terra da NASA: {e}")
        return None

if __name__ == "__main__":
    print("-" * 50)
    
    if NASA_API_KEY == "SUA_CHAVE_DE_API_AQUI":
        logging.warning("⚠️ Por favor, substitua 'SUA_CHAVE_DE_API_AQUI' pela sua chave da NASA para que os testes funcionem.")
    else:
        sentry_data = get_nasa_sentry_data(NASA_API_KEY)
        if sentry_data:
            print("Dados Sentry:")
            print(f"  Total de objetos: {sentry_data.get('count', 0)}")
        print("-" * 50)

        neows_data = get_nasa_neows_data(NASA_API_KEY, "2025-09-14", "2025-09-15")
        if neows_data:
            print("Dados NeoWs:")
            print(f"  Número de objetos em 15/09/2025: {len(neows_data.get('near_earth_objects', {}).get('2025-09-15', []))}")
        print("-" * 50)

        apod_data = get_nasa_apod(NASA_API_KEY)
        if apod_data:
            print("Dados APOD:")
            print(f"  Título da imagem: {apod_data.get('title', 'N/A')}")
            print(f"  URL da imagem: {apod_data.get('url', 'N/A')}")
        print("-" * 50)
        
        earth_image = get_nasa_earth_imagery(NASA_API_KEY, -23.327, -46.726, "2025-09-15")
        if earth_image:
            print("Dados Earth Imagery: Imagem obtida (conteúdo binário).")
            with open("earth_image_nasa.jpg", "wb") as f:
                f.write(earth_image)
            print("  Imagem salva como earth_image_nasa.jpg")
        print("-" * 50)