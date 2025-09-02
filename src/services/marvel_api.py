import os
import requests
import time
import hashlib
from dotenv import load_dotenv

# Carrega as variáveis de ambiente
load_dotenv()

def get_marvel_characters():
    """
    Busca e exibe uma lista de personagens da Marvel usando o sistema
    de autenticação de timestamp e hash.
    """
    print("🔹 Buscando personagens na Marvel API...")

    # Obtém as chaves do seu arquivo .env
    public_key = os.getenv("MARVEL_PUBLIC_KEY")
    private_key = os.getenv("MARVEL_PRIVATE_KEY")

    if not public_key or not private_key:
        print("❌ Verifique se as chaves da Marvel estão no seu arquivo .env.")
        return

    # Gera o timestamp e o hash para autenticação
    ts = str(time.time())
    auth_string = ts + private_key + public_key
    md5_hash = hashlib.md5(auth_string.encode('utf-8')).hexdigest()

    # Define os parâmetros de requisição
    params = {
        'ts': ts,
        'apikey': public_key,
        'hash': md5_hash,
        'limit': 5 # Limita a 5 resultados para o exemplo
    }
    
    url = "http://gateway.marvel.com/v1/public/characters"

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()

        data = response.json()
        characters = data.get('data', {}).get('results', [])

        if not characters:
            print("❌ Nenhum personagem encontrado.")
            return

        print("✅ Lista de personagens da Marvel obtida:")
        for char in characters:
            print(f"🔹 Nome: {char.get('name', 'N/A')}")
            print("-" * 20)

    except requests.exceptions.RequestException as e:
        print(f"❌ Ocorreu um erro na requisição: {e}")
    except KeyError:
        print("❌ A resposta da API da Marvel não está no formato esperado.")

# ---
if __name__ == "__main__":
    get_marvel_characters()