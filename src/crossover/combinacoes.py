import random
from ..services.pokeapi import get_random_pokemon_details, get_pokemon_list
from ..services.thronesapi import get_random_got_character
from ..services.rick_and_morty_api import get_random_rick_and_morty_character
from ..services.dragonball_api import get_dragonball_characters
from ..services.swapi import get_random_star_wars_people, get_random_star_wars_planets, get_random_star_wars_starships
from ..services.dnd_api import get_dnd_races, get_dnd_classes, get_dnd_spells

# Combinações pré-definidas de crossover
COMBINACOES_ESPECIAIS = {
    "jedi_pokemon": {
        "nome": "Jedi Pokémon Mestre",
        "descricao": "Um Jedi que domina os poderes dos Pokémon",
        "universos": ["star_wars", "pokemon"],
        "habilidades": ["Força Jedi", "Pokémon Attack", "Telecinese com Pokébolas"]
    },
    "dragon_dnd": {
        "nome": "Dragão de Game of Thrones com Magia D&D",
        "descricao": "Um dragão com habilidades mágicas de D&D",
        "universos": ["game_of_thrones", "dnd"],
        "habilidades": ["Sopro de Fogo Arcano", "Feitiços de Dragão", "Imunidade Mágica"]
    },
    "winterfell_jedi": {
        "nome": "Cavaleiro de Winterfell Jedi",
        "descricao": "Um cavaleiro Stark com poderes da Força",
        "universos": ["game_of_thrones", "star_wars"],
        "habilidades": ["Espada de Luz Valiriana", "Precognição em Batalha", "Força do Norte"]
    },
    "pokemon_dragon": {
        "nome": "Pokémon Dragão",
        "descricao": "Um Pokémon com características de dragão",
        "universos": ["pokemon", "game_of_thrones"],
        "habilidades": ["Sopro Elemental", "Escamas de Aço", "Evolução Dragônica"]
    },
    "rick_and_morty_pokemon": {
        "nome": "Rick e Morty Pokémon Mestre",
        "descricao": "Um personagem de Rick e Morty que domina os poderes dos Pokémon",
        "universos": ["rick_and_morty", "pokemon"],
        "habilidades": ["Portal Interdimensional", "Dispositivo de Viagem no Tempo", "Invocar Pokémon"]
    },
    "dbz_jedi": {
        "nome": "Guerreiro Z Jedi",
        "descricao": "Um lutador de Dragon Ball que usa a Força",
        "universos": ["dragon_ball", "star_wars"],
        "habilidades": ["Kamehameha", "Sabre de Luz", "Voo Rápido"]
    },
    "dnd_starship": {
        "nome": "Nave Estelar de D&D",
        "descricao": "Uma nave de Star Wars controlada por magos de D&D",
        "universos": ["dnd", "star_wars"],
        "habilidades": ["Feitiços de Ataque", "Invisibilidade", "Proteção Divina"]
    },
    "got_dnd_dragon": {
        "nome": "Dragão D&D de Westeros",
        "descricao": "Um dragão de Game of Thrones com classes de D&D",
        "universos": ["game_of_thrones", "dnd"],
        "habilidades": ["Sopro de Fogo", "Magia Negra", "Resistência Mágica"]
    },
}

def get_random_crossover():
    """
    Cria um crossover aleatório entre dois universos selecionados.
    Agora usa uma das combinações pré-definidas.
    """
    # Inicializa a variável antes do bloco try para garantir que ela exista
    character_data = {}
    try:
        # Pega uma combinação especial aleatória
        special_crossover_key = random.choice(list(COMBINACOES_ESPECIAIS.keys()))
        special_crossover_data = COMBINACOES_ESPECIAIS[special_crossover_key]

        universos = special_crossover_data['universos']
        
        # Obtém os dados de cada universo
        for universe in universos:
            if universe == "pokemon":
                pokemon_list = get_pokemon_list()
                character_data["pokemon"] = get_random_pokemon_details(pokemon_list)
            elif universe == "game_of_thrones":
                character_data["game_of_thrones"] = get_random_got_character()
            elif universe == "rick_and_morty":
                character_data["rick_and_morty"] = get_random_rick_and_morty_character()
            elif universe == "dragon_ball":
                character_data["dragon_ball"] = get_dragonball_characters()
            elif universe == "star_wars":
                # Seleciona aleatoriamente entre personagens, planetas ou naves
                sw_choices = [get_random_star_wars_people, get_random_star_wars_planets, get_random_star_wars_starships]
                chosen_sw_api = random.choice(sw_choices)
                character_data["star_wars"] = chosen_sw_api()
            elif universe == "dnd":
                # Seleciona aleatoriamente entre raças, classes ou feitiços
                dnd_choices = [get_dnd_races, get_dnd_classes, get_dnd_spells]
                chosen_dnd_api = random.choice(dnd_choices)
                character_data["dnd"] = chosen_dnd_api()

        # Verifica se todos os dados foram obtidos com sucesso antes de continuar
        if all(char_info and char_info.get("name") for char_info in character_data.values()):
            descricao_crossover = f"Um crossover entre {character_data[universos[0]]['name']} e {character_data[universos[1]]['name']}. O crossover tem as seguintes habilidades: {', '.join(special_crossover_data['habilidades'])}"
            return {
                "name": f"{character_data[universos[0]]['name']} + {character_data[universos[1]]['name']}",
                "description": descricao_crossover,
                "data": character_data,
                "special_crossover": special_crossover_data
            }
        else:
            return None
    except Exception as e:
        print(f"❌ Erro ao gerar crossover: {e}")
        return None

# Este bloco de código é executado apenas quando o arquivo é rodado diretamente
# e não quando ele é importado como um módulo
if __name__ == '__main__':
    crossover_data = get_random_crossover()
    if crossover_data:
        print("Crossover gerado com sucesso!")
        print(f"Nome: {crossover_data['name']}")
        print(f"Descrição: {crossover_data['description']}")
    else:
        print("Falha ao gerar o crossover. Verifique as APIs.")
