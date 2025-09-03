import requests
import os
import random
import time
import hashlib

def get_random_marvel_character():
    """
    Obtém um personagem aleatório da API da Marvel.
    Requer as chaves de API MARVEL_PUBLIC_KEY e MARVEL_PRIVATE_KEY no arquivo .env.
    """
    try:
        public_key = os.getenv("MARVEL_PUBLIC_KEY")
        private_key = os.getenv("MARVEL_PRIVATE_KEY")
        if not public_key or not private_key:
            raise ValueError("Chaves da API da Marvel não configuradas.")
        
        ts = str(time.time())
        auth_string = ts + private_key + public_key
        md5_hash = hashlib.md5(auth_string.encode('utf-8')).hexdigest()
        
        url = "http://gateway.marvel.com/v1/public/characters"
        params = {
            'ts': ts,
            'apikey': public_key,
            'hash': md5_hash
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        characters = data.get('data', {}).get('results', [])
        
        if not characters:
            return None
            
        random_character = random.choice(characters)

        # A API da Marvel não oferece a imagem diretamente. Vamos pegar o caminho e a extensão
        # para montar a URL completa da imagem.
        image_path = random_character['thumbnail']['path']
        image_extension = random_character['thumbnail']['extension']
        image_url = f"{image_path}.{image_extension}"

        return {
            "name": random_character['name'],
            "image": image_url
        }
        
    except (requests.exceptions.RequestException, ValueError, KeyError) as e:
        print(f"❌ Erro ao obter personagem da Marvel: {e}")
        return None