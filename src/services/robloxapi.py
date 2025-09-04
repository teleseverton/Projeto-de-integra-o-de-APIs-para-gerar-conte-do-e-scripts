import requests
import random
import os
from dotenv import load_dotenv

# As funções deste arquivo podem ser importadas por outros módulos.
# As variáveis de ambiente devem ser carregadas no ponto de entrada do seu aplicativo (app.py).

def get_random_roblox_character():
    """
    Obtém um personagem aleatório do Roblox.
    Atualmente, esta é uma função de exemplo que não faz uma chamada real à API.
    A API pública do Roblox é limitada, e este é um espaço reservado para
    uma futura integração.
    """
    try:
        # Retorna um personagem fixo para que o exemplo funcione.
        return {
            "name": "Robloxian Aleatório",
            "image": "https://www.roblox.com/asset-thumbnail/image?assetid=5635032&width=420&height=420"
        }
    except Exception as e:
        print(f"❌ Erro ao obter personagem do Roblox: {e}")
        return None

def get_roblox_leaderboard_data():
    """
    Busca os 10 primeiros dados de um placar de líderes da Roblox usando
    a Open Cloud API.
    """
    print("🔹 Acessando Roblox Open Cloud API (Placar de Líderes)...")
    
    # Pegue as variáveis de ambiente.
    roblox_api_key = os.getenv("ROBLOX_API_KEY")
    universe_id = os.getenv("ROBLOX_UNIVERSE_ID")
    datastore_name = os.getenv("ROBLOX_DATASTORE_NAME") 
    
    if not all([roblox_api_key, universe_id, datastore_name]):
        print("❌ Verifique se as variáveis de ambiente da Roblox estão configuradas.")
        return {"error": "Variáveis de ambiente ausentes"}, 500

    url = f"https://apis.roblox.com/ordered-data-stores/v1/universes/{universe_id}/orderedDataStores/{datastore_name}/scopes/global/entries"
    
    headers = {
        "x-api-key": roblox_api_key
    }
    
    params = {
        "limit": 10,
        "sortOrder": "Desc"
    }

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()

        data = response.json()
        entries = data.get('entries', [])

        if not entries:
            print(f"⚠️ Nenhuma entrada encontrada no placar de líderes '{datastore_name}'.")
            return {"message": "Nenhuma entrada encontrada"}, 200
        
        return {"entries": entries}, 200

    except requests.exceptions.HTTPError as http_err:
        print(f"❌ Erro HTTP: {http_err.response.status_code} - {http_err.response.text}")
        return {"error": f"Erro HTTP: {http_err.response.text}"}, http_err.response.status_code
    except requests.exceptions.RequestException as req_err:
        print(f"❌ Ocorreu um erro na requisição: {req_err}")
        return {"error": f"Erro na requisição: {req_err}"}, 500
    except Exception as e:
        print(f"❌ Ocorreu um erro inesperado: {e}")
        return {"error": f"Erro inesperado: {e}"}, 500


