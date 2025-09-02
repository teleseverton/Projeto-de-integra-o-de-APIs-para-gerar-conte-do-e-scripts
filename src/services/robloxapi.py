import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Pegue as variáveis de ambiente do seu .env
ROBLOX_API_KEY = os.getenv("ROBLOX_API_KEY")
UNIVERSE_ID = "Seu_Universe_ID" # Substitua pelo seu Universe ID
# IMPORTANTE: Use o nome exato do seu Data Store Ordenado
DATASTORE_NAME = "Seu_DataStore_Ordenado" 

def get_roblox_leaderboard_data():
    """
    Busca os 10 primeiros dados de um placar de líderes da Roblox.
    """
    print("🔹 Acessando Roblox Open Cloud API (Placar de Líderes)...")

    if not all([ROBLOX_API_KEY, UNIVERSE_ID, DATASTORE_NAME]):
        print("❌ Verifique se as variáveis de ambiente estão configuradas.")
        return

    # Endpoint para A R M A Z E N A M E N T O S  D E  D A D O S  O R D E N A D O S
    url = f"https://apis.roblox.com/ordered-data-stores/v1/universes/{UNIVERSE_ID}/orderedDataStores/{DATASTORE_NAME}/scopes/global/entries"
    
    headers = {
        "x-api-key": ROBLOX_API_KEY
    }
    
    # Parâmetros para buscar as 10 primeiras entradas em ordem decrescente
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
            print(f"⚠️ Nenhuma entrada encontrada no placar de líderes '{DATASTORE_NAME}'.")
            return

        print(f"✅ Entradas encontradas para o placar '{DATASTORE_NAME}':")
        for i, entry in enumerate(entries, 1):
            key = entry.get('key')
            value = entry.get('value')
            print(f"  {i}. Chave: {key}, Valor: {value}")

    except requests.exceptions.HTTPError as http_err:
        print(f"❌ Erro HTTP: {http_err.response.status_code} - {http_err.response.text}")
        if http_err.response.status_code == 401:
            print("Verifique sua chave de API e as permissões.")
    except requests.exceptions.RequestException as req_err:
        print(f"❌ Ocorreu um erro na requisição: {req_err}")
    except Exception as e:
        print(f"❌ Ocorreu um erro inesperado: {e}")

# ---
if __name__ == "__main__":
    get_roblox_leaderboard_data()