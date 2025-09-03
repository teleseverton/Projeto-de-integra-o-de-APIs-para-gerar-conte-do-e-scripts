import random
import requests

from .services.swapi import get_star_wars_people
from services.dnd_api import get_dnd_races
from services.pokeapi import get_pokemon_list
from services.thronesapi import get_game_of_thrones_characters

def gerar_ficha_aleatoria():
    """
    Sorteia uma API e exibe uma informação-chave dela.
    """
    apis = ["swapi", "dnd_api", "thronesapi", "pokeapi"]
    escolha = random.choice(apis)
    
    print("--- Gerador de Fichas Multiverso ---\n")
    print(f"Sorteando a API: {escolha.upper()}...")
    
    try:
        if escolha == "swapi":
            response = get_star_wars_people()
            if response and response.get('results'):
                personagem = random.choice(response['results'])
                print(f"Nome do Personagem: {personagem['name']}")

        elif escolha == "dnd_api":
            response = get_dnd_races()
            if response and response.get('results'):
                raca = random.choice(response['results'])
                print(f"Raça de D&D: {raca['name']}")

        elif escolha == "thronesapi":
            response = get_game_of_thrones_characters()
            if response and isinstance(response, list):
                personagem = random.choice(response)
                print(f"Personagem de GoT: {personagem['fullName']}")
        
        elif escolha == "pokeapi":
            response = get_pokemon_list()
            if response and response.get('results'):
                pokemon = random.choice(response['results'])
                print(f"Pokémon: {pokemon['name'].capitalize()}")

    except requests.exceptions.RequestException as e:
        print(f"❌ Ocorreu um erro na requisição: {e}")
    except KeyError:
        print(f"❌ Ocorreu um erro ao processar os dados da API.")
    except Exception as e:
        print(f"❌ Um erro inesperado ocorreu: {e}")
    
    print("\n------------------------------------")

if __name__ == "__main__":
    gerar_ficha_aleatoria()