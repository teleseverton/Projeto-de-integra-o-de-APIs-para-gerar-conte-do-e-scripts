import requests
import logging

# Importa todas as funções de serviço que você usa
from src.services.pokeapi import get_random_pokemon_details, get_pokemon_list
from src.services.thronesapi import get_random_got_character
from src.services.rick_and_morty_api import get_random_rick_and_morty_character
from src.services.dragonball_api import get_dragonball_characters
from src.services.swapi import get_random_star_wars_people, get_random_star_wars_planets, get_random_star_wars_starships
from src.services.dnd_api import get_dnd_races, get_dnd_classes, get_dnd_spells
from src.services.kitsu_api import get_random_kitsu_anime
from src.services.deckofcards_api import get_random_card
from src.services.magicthegathering_api import get_random_mtg_card
from src.services.valorant_api import get_random_valorant_agent
from src.services.ghibli_api import get_random_ghibli_film
from src.services.amiibo_api import get_random_amiibo
from src.services.robloxapi import get_random_roblox_character, get_roblox_leaderboard_data

# Importa as novas APIs de Naruto e Marvel que estavam faltando
from src.services.naruto_api import get_random_naruto_character
from src.services.marvel_api import get_random_marvel_character

# Importa os novos serviços da NASA
from src.services.nasa_api import get_nasa_sentry_data, get_nasa_neows_data, get_nasa_apod, get_nasa_earth_imagery, NASA_API_KEY

# Configura o logger para mostrar informações
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s', datefmt='%H:%M:%S')

# Mapeia os nomes das APIs para as funções de teste.
# Algumas APIs precisam de dados de entrada, então elas são tratadas de forma diferente.
APIS_TO_TEST = {
    "Pokémon": get_random_pokemon_details,
    "Game of Thrones": get_random_got_character,
    "Rick and Morty": get_random_rick_and_morty_character,
    "Dragon Ball": get_dragonball_characters,
    "Star Wars (Personagem)": get_random_star_wars_people,
    "Star Wars (Planeta)": get_random_star_wars_planets,
    "Star Wars (Nave)": get_random_star_wars_starships,
    "Dungeons & Dragons (Raças)": get_dnd_races,
    "Dungeons & Dragons (Classes)": get_dnd_classes,
    "Dungeons & Dragons (Feitiços)": get_dnd_spells,
    "Kitsu (Anime)": get_random_kitsu_anime,
    "Deck of Cards": get_random_card,
    "Magic: The Gathering": get_random_mtg_card,
    "Valorant": get_random_valorant_agent,
    "Naruto": get_random_naruto_character,
    "Studio Ghibli": get_random_ghibli_film,
    "Amiibo": get_random_amiibo,
    "Roblox": get_random_roblox_character,
    "Marvel": get_random_marvel_character,
    # Novos testes da NASA
    "NASA (Sentry)": lambda: get_nasa_sentry_data(NASA_API_KEY),
    "NASA (NeoWs)": lambda: get_nasa_neows_data(NASA_API_KEY, "2025-09-15"),
    "NASA (APOD)": lambda: get_nasa_apod(NASA_API_KEY),
    "NASA (Earth Imagery)": lambda: get_nasa_earth_imagery(NASA_API_KEY, -15.7801, -47.9292, "2025-09-15"),
}

def test_apis():
    """
    Testa cada API na lista e reporta o resultado.
    """
    logging.info("⭐ Iniciando teste de todas as APIs...")
    print("-" * 50)
    
    # Pré-testagem para APIs com dependências
    logging.info("Pré-testando APIs com dependências...")
    try:
        pokemon_list = get_pokemon_list()
        if pokemon_list:
            logging.info("✅ get_pokemon_list() funcionou.")
        else:
            logging.warning("⚠️ get_pokemon_list() retornou uma lista vazia.")
    except Exception as e:
        logging.error(f"❌ Falha ao pré-testar get_pokemon_list(): {e}")
        
    print("-" * 50)

    for api_name, api_function in APIS_TO_TEST.items():
        try:
            logging.info(f"⏳ Testando API: {api_name}...")
            
            # Algumas APIs precisam de uma lista como entrada.
            # Este é um caso especial para a API do Pokémon.
            if api_name == "Pokémon":
                result = api_function(pokemon_list)
            else:
                result = api_function()

            if result and (isinstance(result, dict) or isinstance(result, list)):
                logging.info(f"✅ {api_name}: Sucesso!")
            else:
                logging.warning(f"⚠️ {api_name}: Retorno inesperado. Verifique os dados.")
        
        except requests.exceptions.RequestException as e:
            logging.error(f"❌ {api_name}: Falha de conexão. O endpoint pode estar fora do ar. Erro: {e}")
        except Exception as e:
            logging.error(f"❌ {api_name}: Erro inesperado. Erro: {e}")
            
        print("-" * 50)

    logging.info("🎉 Teste de APIs concluído.")

if __name__ == "__main__":
    test_apis()
