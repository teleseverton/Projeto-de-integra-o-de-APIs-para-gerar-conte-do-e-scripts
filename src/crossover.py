import random
import json
import logging
import os
from datetime import datetime

# Importa as funções das APIs de serviço
from .services.pokeapi import get_random_pokemon_details, get_pokemon_list
from .services.thronesapi import get_random_got_character
from .services.rick_and_morty_api import get_random_rick_and_morty_character
from .services.dragonball_api import get_dragonball_characters
from .services.swapi import get_random_star_wars_people, get_random_star_wars_planets, get_random_star_wars_starships
from .services.dnd_api import get_dnd_races, get_dnd_classes, get_dnd_spells
from .services.kitsu_api import get_random_kitsu_anime
from .services.deckofcards_api import get_random_card
from .services.magicthegathering_api import get_random_mtg_card
from .services.valorant_api import get_random_valorant_agent
from .services.ghibli_api import get_random_ghibli_film
from .services.amiibo_api import get_random_amiibo
from .services.robloxapi import get_random_roblox_character
from .services.marvel_api import get_random_marvel_character # Importação adicionada
from .services.naruto_api import get_random_naruto_character # Importação adicionada


# Configura o logger
logging.basicConfig(level=logging.INFO)

# --- MAPAS DE UNIVERSOS E HABILIDADES ---
# Dicionário de APIs por faixa etária, agora de forma mais estruturada.
API_MAP = {
    "livre": {
        "Pokemon": get_random_pokemon_details,
        "Rick and Morty": get_random_rick_and_morty_character,
        "Star Wars Character": get_random_star_wars_people,
        "Star Wars Planet": get_random_star_wars_planets,
        "Star Wars Starship": get_random_star_wars_starships,
        "D&D Race": get_dnd_races,
        "D&D Class": get_dnd_classes,
        "D&D Spell": get_dnd_spells,
        "Dragon Ball": get_dragonball_characters,
        "Kitsu Anime": get_random_kitsu_anime,
        "Deck of Cards": get_random_card,
        "Magic: The Gathering": get_random_mtg_card,
        "Roblox": get_random_roblox_character,
        "Studio Ghibli": get_random_ghibli_film,
        "Amiibo": get_random_amiibo,
    },
    "13_anos": {
        "Rick and Morty": get_random_rick_and_morty_character,
        "Game of Thrones": get_random_got_character,
        "Star Wars Character": get_random_star_wars_people,
        "Star Wars Planet": get_random_star_wars_planets,
        "Star Wars Starship": get_random_star_wars_starships,
        "D&D Race": get_dnd_races,
        "D&D Class": get_dnd_classes,
        "D&D Spell": get_dnd_spells,
        "Dragon Ball": get_dragonball_characters,
        "Kitsu Anime": get_random_kitsu_anime,
        "Deck of Cards": get_random_card,
        "Magic: The Gathering": get_random_mtg_card,
        "Roblox": get_random_roblox_character,
        "Valorant Agent": get_random_valorant_agent,
        "Naruto Character": get_random_naruto_character,
        "Studio Ghibli": get_random_ghibli_film,
        "Amiibo": get_random_amiibo,
    },
    "18_anos": {
        "Game of Thrones": get_random_got_character,
        "Star Wars Character": get_random_star_wars_people,
        "Star Wars Planet": get_random_star_wars_planets,
        "Star Wars Starship": get_random_star_wars_starships,
        "Dragon Ball": get_dragonball_characters,
        "Kitsu Anime": get_random_kitsu_anime,
        "Deck of Cards": get_random_card,
        "Magic: The Gathering": get_random_mtg_card,
        "Marvel": get_random_marvel_character,
        "Valorant Agent": get_random_valorant_agent,
        "Naruto Character": get_random_naruto_character,
        "Studio Ghibli": get_random_ghibli_film,
        "Amiibo": get_random_amiibo,
    }
}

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

# Habilidades por universo
HABILIDADES_UNIVERSO = {
    "pokemon": ["Ataque Rápido", "Trovão", "Grama Venenosa"],
    "game_of_thrones": ["Estrategista", "Espadachim", "Liderança"],
    "rick_and_morty": ["Ciência Maluca", "Portal Interdimensional", "Dispositivo de Viagem no Tempo"],
    "dragon_ball": ["Kamehameha", "Voo", "Transformação Super Saiyajin"],
    "star_wars": ["Força", "Sabre de Luz", "Pilotagem"],
    "dnd": ["Magia Arcana", "Ataque Místico", "Cura Divina"]
}

# Elementos temáticos
ELEMENTOS = ["Fogo", "Água", "Terra", "Ar", "Luz", "Escuridão", "Mágico", "Tecnológico"]


# --- CLASSES E FUNÇÕES CONSOLIDADAS ---
class GeradorHistoria:
    def __init__(self):
        self.acontecimentos = [
            "encontraram uma relíquia ancestral",
            "descobriram um portal interdimensional",
            "foram transportados por uma tempestade cósmica",
            "despertaram poderes adormecidos",
            "encontraram um artefato místico",
            "foram escolhidos por uma entidade cósmica",
            "ativaram uma tecnologia ancestral",
            "sobreviveram a uma catástrofe multidimensional"
        ]
        
        self.locais = [
            "nas ruínas de um templo esquecido",
            "no coração de uma floresta encantada",
            "nos confins do espaço",
            "em um reino entre dimensões",
            "nas profundezas do oceano",
            "no topo de uma montanha proibida",
            "em uma cidade futurista abandonada",
            "em um castelo flutuante"
        ]
        
        self.missoes = [
            "proteger o multiverso de uma ameaça iminente",
            "encontrar as chaves dimensionais perdidas",
            "restaurar o equilíbrio entre os universos",
            "derrotar um vilão que ameaça todas as realidades",
            "reunir aliados de diferentes dimensões",
            "desvendar os segredos da criação multiversal",
            "impedir uma colisão dimensional catastrófica",
            "criar uma aliança permanente entre os universos"
        ]
    
    def gerar_historia(self, personagens):
        """Gera uma história de crossover para os personagens"""
        if len(personagens) < 2:
            return "História insuficiente para crossover"
        
        protagonista1 = personagens[0]
        protagonista2 = personagens[1]
        
        acontecimento = random.choice(self.acontecimentos)
        local = random.choice(self.locais)
        missao = random.choice(self.missoes)
        data = datetime.now().strftime("%d/%m/%Y")
        
        historia = f"📖 CRONICA MULTIVERSAL - {data}\n\n"
        historia += f"Em uma reviravolta cósmica, {protagonista1['nome']} ({protagonista1['universo']}) "
        historia += f"e {protagonista2['nome']} ({protagonista2['universo']}) "
        historia += f"{acontecimento} {local}.\n\n"
        
        historia += "🌌 **ENREDO PRINCIPAL**\n"
        historia += f"Juntos, eles devem {missao}. "
        
        if len(personagens) > 2:
            aliados = ", ".join([f"{p['nome']} ({p['universo']})" for p in personagens[2:]])
            historia += f"Eles são acompanhados por {aliados} nesta jornada épica.\n\n"
        else:
            historia += "Sozinhos, eles enfrentam este desafio que determinará o destino de múltiplas realidades.\n\n"
        
        historia += "⚡ **PODERES COMBINADOS**\n"
        for i, personagem in enumerate(personagens[:3], 1):
            habilidades = getattr(personagem, 'habilidades_combinadas', 
                                  random.sample(HABILIDADES_UNIVERSO.get(personagem['universo'], []), 2))
            historia += f"{i}. {personagem['nome']}: {', '.join(habilidades)}\n"
        
        historia += f"\n🎯 **MISSÃO ATUAL**: {missao.upper()}"
        
        return historia

    def gerar_dialogo(self, personagem1, personagem2):
        """Gera um diálogo entre dois personagens de universos diferentes"""
        cumprimentos = [
            "Que lugar estranho é este?",
            "De que dimensão você vem, estranho?",
            "Seus poderes... são diferentes de tudo que já vi!",
            "Precisamos trabalhar juntos para sobreviver!",
            "O que está acontecendo com a realidade?",
            "Seu universo também está em perigo?"
        ]
        
        respostas = [
            "Meu nome é {nome}, vim de {universo}. E você?",
            "Parece que nossas realidades se entrelaçaram!",
            "Juntos somos mais fortes! Vamos descobrir o que está acontecendo.",
            "Tenho a sensação de que não foi por acaso que nos encontramos.",
            "Seus poderes são impressionantes! Podemos combiná-los."
        ]
        
        dialogo = f"💬 DIÁLOGO INTERDIMENSIONAL\n\n"
        dialogo += f"{personagem1['nome']}: \"{random.choice(cumprimentos)}\"\n"
        dialogo += f"{personagem2['nome']}: \"{random.choice(respostas).format(nome=personagem2['nome'], universo=personagem2['universo'].replace('_', ' '))}\"\n"
        dialogo += f"{personagem1['nome']}: \"Sim, eu sou {personagem1['nome']} de {personagem1['universo'].replace('_', ' ')}. Vamos explorar juntos!\""
        
        return dialogo


class MotorCrossover:
    def __init__(self):
        self.gerador_historia = GeradorHistoria()
        self.crossovers_gerados = []
    
    def combinar_personagens(self, personagens):
        """Combina múltiplos personagens em uma entidade de crossover"""
        if len(personagens) < 2:
            return None
        
        # Verifica se há combinação especial
        combinacao_especial = self._verificar_combinacao_especial([p['universo'] for p in personagens])
        
        if combinacao_especial:
            return self._criar_combinacao_especial(personagens, combinacao_especial)
        else:
            return self._criar_combinacao_aleatoria(personagens)
    
    def _verificar_combinacao_especial(self, universos):
        """Verifica se os universos têm uma combinação especial"""
        universos_set = set(universos)
        
        for chave, combinacao in COMBINACOES_ESPECIAIS.items():
            if set(combinacao['universos']) == universos_set:
                return combinacao
        
        return None
    
    def _criar_combinacao_especial(self, personagens, combinacao):
        """Cria uma combinação especial de crossover"""
        nome_personagens = " & ".join([p['nome'] for p in personagens])
        
        crossover = {
            "id": f"crossover_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "nome": f"{combinacao['nome']} - {nome_personagens}",
            "tipo": "Combinação Especial",
            "universos": combinacao['universos'],
            "personagens_originais": [p['nome'] for p in personagens],
            "descricao": combinacao['descricao'],
            "habilidades": combinacao['habilidades'] + self._gerar_habilidades_aleatorias(len(personagens)),
            "elemento": random.choice(ELEMENTOS),
            "nivel_poder": random.randint(70, 100),
            "historia": self.gerador_historia.gerar_historia(personagens),
            "timestamp": datetime.now().isoformat(),
            "imagem": self._obter_imagem_combinacao(combinacao['universos'])
        }
        
        self.crossovers_gerados.append(crossover)
        return crossover
    
    def _criar_combinacao_aleatoria(self, personagens):
        """Cria uma combinação aleatória de crossover"""
        nome_personagens = " & ".join([p['nome'] for p in personagens])
        universos = list(set([p['universo'] for p in personagens]))
        
        crossover = {
            "id": f"crossover_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "nome": f"Fusão {nome_personagens}",
            "tipo": "Fusão Multiversal",
            "universos": universos,
            "personagens_originais": [p['nome'] for p in personagens],
            "descricao": f"Fusão interdimensional de {len(personagens)} personagens",
            "habilidades": self._gerar_habilidades_combinadas(personagens),
            "elemento": random.choice(ELEMENTOS),
            "nivel_poder": random.randint(30, 90),
            "historia": self.gerador_historia.gerar_historia(personagens),
            "dialogo": self.gerador_historia.gerar_dialogo(personagens[0], personagens[1]) if len(personagens) >= 2 else "",
            "timestamp": datetime.now().isoformat(),
            "imagem": self._obter_imagem_combinacao(universos)
        }
        
        self.crossovers_gerados.append(crossover)
        return crossover
    
    def _gerar_habilidades_combinadas(self, personagens):
        """Gera habilidades combinadas dos personagens"""
        habilidades = []
        
        for personagem in personagens:
            habilidades_universo = HABILIDADES_UNIVERSO.get(personagem['universo'], [])
            if habilidades_universo:
                habilidades.extend(random.sample(habilidades_universo, min(len(habilidades_universo), 2)))
        
        # Adiciona algumas habilidades especiais de crossover
        habilidades_crossover = [
            "Teleporte Dimensional",
            "Visão Multiversal",
            "Manipulação de Realidade",
            "Barreira Interdimensional",
            "Comunicação Universal"
        ]
        
        habilidades.extend(random.sample(habilidades_crossover, min(len(habilidades_crossover), 2)))
        return list(set(habilidades))[:6] # Limita a 6 habilidades únicas
    
    def _gerar_habilidades_aleatorias(self, quantidade):
        """Gera habilidades aleatórias baseadas na quantidade de personagens"""
        habilidades_aleatorias = [
            "Explosão Dimensional", "Campo de Força Multiversal", 
            "Teletransporte entre Realidades", "Manipulação Temporal",
            "Cura Interdimensional", "Visão de Possibilidades"
        ]
        return random.sample(habilidades_aleatorias, min(quantidade, len(habilidades_aleatorias)))
    
    def _obter_imagem_combinacao(self, universos):
        """Obtém emoji representativo para a combinação"""
        emojis = {
            "star_wars": "⭐",
            "pokemon": "🎮", 
            "dnd": "⚔️",
            "game_of_thrones": "🛡️",
            "rick_and_morty": "🧪",
            "dragon_ball": "🐉",
            "roblox": "🧱",
            "ghibli": "🍃",
            "amiibo": " figurines"
        }
        
        return "".join([emojis.get(universo, "🌌") for universo in universos])
    
    def batalha_crossover(self, crossover1, crossover2):
        """Simula uma batalha entre dois crossovers"""
        poder1 = crossover1['nivel_poder'] + random.randint(-10, 10)
        poder2 = crossover2['nivel_poder'] + random.randint(-10, 10)
        
        vencedor = crossover1 if poder1 > poder2 else crossover2
        perdedor = crossover2 if poder1 > poder2 else crossover1
        
        return {
            "vencedor": vencedor['nome'],
            "perdedor": perdedor['nome'],
            "pontuacao": f"{poder1} x {poder2}",
            "dano": abs(poder1 - poder2),
            "elemento_eficaz": random.choice(ELEMENTOS),
            "descricao": f"{vencedor['nome']} derrotou {perdedor['nome']} usando {random.choice(vencedor['habilidades'])}!"
        }
    
    def salvar_crossovers(self):
        """Salva todos os crossovers gerados"""
        if not self.crossovers_gerados:
            return False
        
        # O módulo 'os' agora está importado e a função 'makedirs' pode ser usada
        os.makedirs("crossovers", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"crossovers/crossovers_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.crossovers_gerados, f, ensure_ascii=False, indent=2)
        
        return filename
    
def get_random_crossover(faixa_etaria="18_anos"):
    """
    Cria um crossover aleatório entre dois universos selecionados de uma faixa etária.
    """
    try:
        logging.info("⭐ Criando um crossover aleatório...")
        
        # Obtém o dicionário de APIs com base na faixa etária
        api_dict = API_MAP.get(faixa_etaria, API_MAP["18_anos"])
        all_apis = list(api_dict.keys())
        
        # Garante que há pelo menos duas APIs para o crossover
        if len(all_apis) < 2:
            logging.error("❌ Não há APIs suficientes para criar um crossover.")
            return None
        
        # Seleciona dois nomes de APIs aleatórios e únicos
        api1_name, api2_name = random.sample(all_apis, 2)
        
        logging.info(f"✨ Selecionando APIs para crossover: {api1_name} e {api2_name}")

        # Obtém os dados de cada API
        api1_func = api_dict[api1_name]
        api2_func = api_dict[api2_name]
        
        item1 = api1_func()
        item2 = api2_func()

        if item1 and item2:
            logging.info("✅ Crossover gerado com sucesso.")
            return {
                "universe1": api1_name,
                "universe2": api2_name,
                "item1": item1,
                "item2": item2
            }
        else:
            logging.error("❌ Falha ao obter dados de uma ou ambas as APIs.")
            return None
            
    except Exception as e:
        logging.error(f"❌ Ocorreu um erro inesperado ao criar o crossover: {e}")
        return None
