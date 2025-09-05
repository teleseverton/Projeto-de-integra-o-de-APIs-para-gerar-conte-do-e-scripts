import requests
import os
import random
import time
import hashlib
import logging
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# Configura o logger para mostrar informações no terminal
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_random_marvel_character():
    """
    Obtém um personagem verdadeiramente aleatório da API da Marvel.
    Requer as chaves de API MARVEL_PUBLIC_KEY e MARVEL_PRIVATE_KEY no arquivo .env.
    Retorna um dicionário com o nome e a URL da imagem do personagem, ou None em caso de erro.
    """
    try:
        # Obtém as chaves de ambiente
        public_key = os.getenv("MARVEL_PUBLIC_KEY")
        private_key = os.getenv("MARVEL_PRIVATE_KEY")
        if not public_key or not private_key:
            raise ValueError("Chaves da API da Marvel não configuradas no arquivo .env.")
        
        base_url = "http://gateway.marvel.com/v1/public/characters"
        
        # Etapa 1: Obter o número total de personagens
        logging.info("⭐ Conectando à API da Marvel para obter o total de personagens...")
        ts = str(time.time())
        auth_string = ts + private_key + public_key
        md5_hash = hashlib.md5(auth_string.encode('utf-8')).hexdigest()
        
        params_total = {
            'ts': ts,
            'apikey': public_key,
            'hash': md5_hash,
            'limit': 1 # Usamos um limite de 1 para ser mais rápido
        }
        
        response_total = requests.get(base_url, params=params_total, timeout=10)
        response_total.raise_for_status()
        
        total_characters = response_total.json().get('data', {}).get('total', 0)
        logging.info(f"✅ Total de personagens encontrado: {total_characters}")

        if total_characters == 0:
            logging.warning("Nenhum personagem encontrado na API.")
            return None

        # Etapa 2: Obter um personagem aleatório com um offset
        random_offset = random.randint(0, total_characters - 1)
        logging.info(f"✨ Obtendo um personagem na posição (offset) {random_offset}...")

        # Re-calcula o ts e hash para a nova requisição
        ts = str(time.time())
        auth_string = ts + private_key + public_key
        md5_hash = hashlib.md5(auth_string.encode('utf-8')).hexdigest()

        params_character = {
            'ts': ts,
            'apikey': public_key,
            'hash': md5_hash,
            'limit': 1,
            'offset': random_offset
        }

        response_character = requests.get(base_url, params=params_character, timeout=10)
        response_character.raise_for_status()

        data = response_character.json()
        characters = data.get('data', {}).get('results', [])
        
        if not characters:
            logging.warning("Nenhum personagem encontrado com o offset especificado.")
            return None
            
        random_character = characters[0]

        # A API da Marvel não oferece a imagem diretamente. Vamos pegar o caminho e a extensão
        # para montar a URL completa da imagem.
        image_path = random_character['thumbnail']['path']
        image_extension = random_character['thumbnail']['extension']
        image_url = f"{image_path}.{image_extension}"

        logging.info(f"✅ Personagem da Marvel obtido: {random_character['name']}")
        
        return {
            "name": random_character['name'],
            "image": image_url
        }
        
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Erro de requisição ao obter personagem da Marvel: {e}")
        return None
    except (ValueError, KeyError) as e:
        logging.error(f"❌ Erro de dados ou configuração: {e}. Verifique suas chaves.")
        return None
    except Exception as e:
        logging.error(f"❌ Erro inesperado ao processar os dados da Marvel: {e}")
        return None

if __name__ == "__main__":
    logging.info("🚀 Iniciando a busca por um personagem da Marvel...")
    character = get_random_marvel_character()

    if character:
        print("\n--- Resultado da Busca ---")
        print(f"Nome do Personagem: {character['name']}")
        print(f"URL da Imagem: {character['image']}")
        print("--------------------------")
        logging.info("✅ Operação concluída com sucesso.")
    else:
        print("\n❌ Não foi possível obter um personagem. Verifique os logs acima para mais detalhes.")
        logging.info("❌ Operação falhou.")
