import random
import requests
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, Listbox, MULTIPLE, END
from io import BytesIO
from PIL import Image, ImageTk
import json
from datetime import datetime
import os
import threading

# Serviços de API (simulados para este exemplo)
def get_star_wars_people():
    """Simula a API de Star Wars - Personagens"""
    personagens = [
        {"name": "Luke Skywalker", "height": "172", "mass": "77", "birth_year": "19BBY", "gender": "male"},
        {"name": "Darth Vader", "height": "202", "mass": "136", "birth_year": "41.9BBY", "gender": "male"},
        {"name": "Leia Organa", "height": "150", "mass": "49", "birth_year": "19BBY", "gender": "female"},
        {"name": "Han Solo", "height": "180", "mass": "80", "birth_year": "29BBY", "gender": "male"},
        {"name": "Yoda", "height": "66", "mass": "17", "birth_year": "896BBY", "gender": "male"}
    ]
    return {"results": personagens}

def get_star_wars_planets():
    """Simula a API de Star Wars - Planetas"""
    planetas = [
        {"name": "Tatooine", "climate": "arid", "terrain": "desert", "population": "200000", "diameter": "10465"},
        {"name": "Hoth", "climate": "frozen", "terrain": "tundra, ice caves, mountain ranges", "population": "unknown", "diameter": "7200"},
        {"name": "Endor", "climate": "temperate", "terrain": "forests, mountains, lakes", "population": "30000000", "diameter": "4900"},
        {"name": "Coruscant", "climate": "temperate", "terrain": "cityscape, mountains", "population": "1000000000000", "diameter": "12240"},
        {"name": "Naboo", "climate": "temperate", "terrain": "grassy hills, swamps, forests, mountains", "population": "4500000000", "diameter": "12120"}
    ]
    return {"results": planetas}

def get_star_wars_starships():
    """Simula a API de Star Wars - Naves"""
    naves = [
        {"name": "Millennium Falcon", "model": "YT-1300 light freighter", "manufacturer": "Corellian Engineering Corporation", "crew": "4"},
        {"name": "X-wing", "model": "T-65 X-wing", "manufacturer": "Incom Corporation", "crew": "1"},
        {"name": "Imperial Star Destroyer", "model": "Imperial I-class Star Destroyer", "manufacturer": "Kuat Drive Yards", "crew": "37085"},
        {"name": "TIE Fighter", "model": "TIE/ln space superiority fighter", "manufacturer": "Sienar Fleet Systems", "crew": "1"},
        {"name": "Slave I", "model": "Firespray-31-class patrol and attack", "manufacturer": "Kuat Systems Engineering", "crew": "1"}
    ]
    return {"results": naves}

def get_dnd_races():
    """Simula a API de D&D - Raças"""
    racas = [
        {"index": "human", "name": "Human"},
        {"index": "elf", "name": "Elf"},
        {"index": "dwarf", "name": "Dwarf"},
        {"index": "halfling", "name": "Halfling"},
        {"index": "dragonborn", "name": "Dragonborn"}
    ]
    return {"results": racas}

def get_dnd_classes():
    """Simula a API de D&D - Classes"""
    classes = [
        {"index": "fighter", "name": "Fighter"},
        {"index": "wizard", "name": "Wizard"},
        {"index": "rogue", "name": "Rogue"},
        {"index": "cleric", "name": "Cleric"},
        {"index": "bard", "name": "Bard"}
    ]
    return {"results": classes}

def get_dnd_spells():
    """Simula a API de D&D - Feitiços"""
    feiticos = [
        {"index": "fireball", "name": "Fireball"},
        {"index": "magic-missile", "name": "Magic Missile"},
        {"index": "cure-wounds", "name": "Cure Wounds"},
        {"index": "invisibility", "name": "Invisibility"},
        {"index": "lightning-bolt", "name": "Lightning Bolt"}
    ]
    return {"results": feiticos}

def get_pokemon_list(limit=150):
    """Simula a API de Pokémon - Lista"""
    pokemons = [
        {"name": "pikachu", "url": "https://pokeapi.co/api/v2/pokemon/25/"},
        {"name": "charizard", "url": "https://pokeapi.co/api/v2/pokemon/6/"},
        {"name": "bulbasaur", "url": "https://pokeapi.co/api/v2/pokemon/1/"},
        {"name": "squirtle", "url": "https://pokeapi.co/api/v2/pokemon/7/"},
        {"name": "mewtwo", "url": "https://pokeapi.co/api/v2/pokemon/150/"}
    ]
    return {"results": pokemons[:limit]}

def get_pokemon_details(url):
    """Simula a API de Pokémon - Detalhes"""
    pokemon_map = {
        "pikachu": {
            "height": 4, "weight": 60, 
            "types": [{"type": {"name": "electric"}}],
            "abilities": [{"ability": {"name": "static"}}, {"ability": {"name": "lightning-rod"}}],
            "sprites": {"front_default": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/25.png"}
        },
        "charizard": {
            "height": 17, "weight": 905, 
            "types": [{"type": {"name": "fire"}}, {"type": {"name": "flying"}}],
            "abilities": [{"ability": {"name": "blaze"}}, {"ability": {"name": "solar-power"}}],
            "sprites": {"front_default": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/6.png"}
        },
        "bulbasaur": {
            "height": 7, "weight": 69, 
            "types": [{"type": {"name": "grass"}}, {"type": {"name": "poison"}}],
            "abilities": [{"ability": {"name": "overgrow"}}, {"ability": {"name": "chlorophyll"}}],
            "sprites": {"front_default": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/1.png"}
        },
        "squirtle": {
            "height": 5, "weight": 90, 
            "types": [{"type": {"name": "water"}}],
            "abilities": [{"ability": {"name": "torrent"}}, {"ability": {"name": "rain-dish"}}],
            "sprites": {"front_default": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/7.png"}
        },
        "mewtwo": {
            "height": 20, "weight": 1220, 
            "types": [{"type": {"name": "psychic"}}],
            "abilities": [{"ability": {"name": "pressure"}}, {"ability": {"name": "unnerve"}}],
            "sprites": {"front_default": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/150.png"}
        }
    }
    
    pokemon_name = url.split("/")[-2]
    return pokemon_map.get(pokemon_name, pokemon_map["pikachu"])

def get_game_of_thrones_characters():
    """Simula a API de Game of Thrones - Personagens"""
    personagens = [
        {"id": 1, "fullName": "Jon Snow", "title": "King in the North", "family": "House Stark"},
        {"id": 2, "fullName": "Daenerys Targaryen", "title": "Mother of Dragons", "family": "House Targaryen"},
        {"id": 3, "fullName": "Tyrion Lannister", "title": "Hand of the Queen", "family": "House Lannister"},
        {"id": 4, "fullName": "Arya Stark", "title": "No One", "family": "House Stark"},
        {"id": 5, "fullName": "Cersei Lannister", "title": "Queen of the Seven Kingdoms", "family": "House Lannister"}
    ]
    return personagens

def get_game_of_thrones_houses():
    """Simula a API de Game of Thrones - Casas"""
    casas = [
        {"id": 1, "name": "House Stark", "region": "The North", "coatOfArms": "A grey direwolf on a white field"},
        {"id": 2, "name": "House Lannister", "region": "The Westerlands", "coatOfArms": "A golden lion on a crimson field"},
        {"id": 3, "name": "House Targaryen", "region": "Crownlands", "coatOfArms": "A red three-headed dragon on a black field"},
        {"id": 4, "name": "House Baratheon", "region": "The Stormlands", "coatOfArms": "A black crowned stag on a gold field"},
        {"id": 5, "name": "House Greyjoy", "region": "Iron Islands", "coatOfArms": "A golden kraken on a black field"}
    ]
    return casas

def get_dragonball_characters():
    """Simula a API de Dragon Ball - Personagens"""
    personagens = {
        "items": [
            {"id": 1, "name": "Goku", "race": "Saiyan", "gender": "Male"},
            {"id": 2, "name": "Vegeta", "race": "Saiyan", "gender": "Male"},
            {"id": 3, "name": "Gohan", "race": "Half-Saiyan", "gender": "Male"},
            {"id": 4, "name": "Piccolo", "race": "Namekian", "gender": "Male"},
            {"id": 5, "name": "Freeza", "race": "Frieza Race", "gender": "Male"}
        ]
    }
    return personagens

def get_dragonball_character_by_id(char_id):
    """Simula a API de Dragon Ball - Detalhes do Personagem"""
    personagens = {
        1: {"race": "Saiyan", "ki": "9000", "transformations": ["Super Saiyan", "SSJ2", "SSJ3", "Ultra Instinct"], "gender": "Male", "originPlanet": {"name": "Earth"}, "image": "🐉"},
        2: {"race": "Saiyan", "ki": "8500", "transformations": ["Super Saiyan", "SSJ Blue"], "gender": "Male", "originPlanet": {"name": "Vegeta"}, "image": "🐉"},
        3: {"race": "Half-Saiyan", "ki": "6000", "transformations": ["Super Saiyan", "SSJ2"], "gender": "Male", "originPlanet": {"name": "Earth"}, "image": "🐉"},
        4: {"race": "Namekian", "ki": "5000", "transformations": ["Fusion", "Giant Form"], "gender": "Male", "originPlanet": {"name": "Namek"}, "image": "🐉"},
        5: {"race": "Frieza Race", "ki": "12000", "transformations": ["Final Form", "Golden Form"], "gender": "Male", "originPlanet": {"name": "Unknown"}, "image": "🐉"}
    }
    return personagens.get(char_id, personagens[1])

def get_dragonball_planets():
    """Simula a API de Dragon Ball - Planetas"""
    planetas = {
        "items": [
            {"id": 1, "name": "Earth", "diameter": "12742", "population": "7.8 bilhões", "climate": "Temperado", "gravity": "1g"},
            {"id": 2, "name": "Namek", "diameter": "20500", "population": "100", "climate": "Tropical", "gravity": "1.2g"},
            {"id": 3, "name": "Vegeta", "diameter": "15000", "population": "Destruído", "climate": "Árido", "gravity": "1.5g"},
            {"id": 4, "name": "Heaven", "diameter": "N/A", "population": "Angels", "climate": "Paradisíaco", "gravity": "0.8g"}
        ]
    }
    return planetas

def get_dragonball_transformaciones():
    """Simula a API de Dragon Ball - Transformações"""
    return [
        {"nombre": "Super Saiyajin", "nivel": 1, "multiplicador_ki": 50},
        {"nombre": "Super Saiyajin 2", "nivel": 2, "multiplicador_ki": 100},
        {"nombre": "Super Saiyajin 3", "nivel": 3, "multiplicador_ki": 400},
        {"nombre": "Dios Super Saiyajin", "nivel": 4, "multiplicador_ki": 1000},
        {"nombre": "Ultra Instinct", "nivel": 5, "multiplicador_ki": 5000}
    ]

def get_dragonball_esferas():
    """Simula a API de Dragon Ball - Esferas do Dragão"""
    return {
        "esferas": [
            {"numero": 1, "estrella": 1, "planeta": "Earth"},
            {"numero": 2, "estrella": 2, "planeta": "Earth"},
            {"numero": 3, "estrella": 3, "planeta": "Earth"},
            {"numero": 4, "estrella": 4, "planeta": "Earth"},
            {"numero": 5, "estrella": 5, "planeta": "Earth"},
            {"numero": 6, "estrella": 6, "planeta": "Earth"},
            {"numero": 7, "estrella": 7, "planeta": "Earth"}
        ]
    }

# Combinações e habilidades para crossover
COMBINACOES_ESPECIAIS = {
    "jedi_pokemon": {
        "nome": "Jedi Pokémon Mestre",
        "descricao": "Um Jedi que domina os poderes dos Pokémon",
        "universos": ["star_wars", "pokemon"],
        "habilidades": ["Força Jedi", "Pokémon Attack", "Telecinese com Pokébolas"]
    },
    "dragon_dnd": {
        "nome": "Dragão de Game of Thrones com Magia D&D",
        "descricao": "Um dragão avec des habilidades mágicas de D&D",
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
    "saiyajin_jedi": {
        "nome": "Saiyajin Jedi",
        "descricao": "Um Saiyajin com poderes da Força",
        "universos": ["dragonball", "star_wars"],
        "habilidades": ["Super Saiyajin com Sabre de Luz", "Kamehameha da Força", "Telecinese Super Saiyajin"]
    },
    "pokemon_saiyajin": {
        "nome": "Pokémon Saiyajin",
        "descricao": "Um Pokémon com transformações Saiyajin",
        "universos": ["pokemon", "dragonball"],
        "habilidades": ["Super Pokémon Saiyajin", "Kamehameha Pokémon", "Transformação Mega Evolution"]
    },
    "dragonball_dnd": {
        "nome": "Guerreiro Z com Magia D&D",
        "descricao": "Um guerreiro Z com feitiços de D&D",
        "universos": ["dragonball", "dnd"],
        "habilidades": ["Kamehameha Mágico", "Transformação Arcana", "Proteção Divina do Kaio"]
    }
}

HABILIDADES_UNIVERSO = {
    "star_wars": ["Força Jedi", "Sabre de Luz", "Telecinese", "Precognição", "Pulo da Força"],
    "pokemon": ["Bola Elétrica", "Jato de Água", "Lança-chamas", "Voar", "Corte", "Hyper Raio"],
    "dnd": ["Bola de Fogo", "Curar Ferimentos", "Invisibilidade", "Voar", "Proteção Divina"],
    "game_of_thrones": ["Estratégia de Batalha", "Lâmina Valiriana", "Diplomacia Real", "Montaria de Dragão", "Resistência do Norte"],
    "dragonball": ["Kamehameha", "Genki Dama", "Kaio-Ken", "Super Saiyajin", "Instant Transmission", "Destructo Disc", "Final Flash", "Big Bang Attack", "Special Beam Cannon", "Solar Flare"]
}

ELEMENTOS = ["Fogo", "Água", "Terra", "Ar", "Raio", "Gelo", "Luz", "Sombra", "Metal", "Natureza", "Ki", "Cosmic"]

class GeradorHistoria:
    def __init__(self):
        self.acontecimentos = [
            "foram transportados através de um vortex temporal",
            "despertaram em uma realidade alternativa após um colapso dimensional",
            "encontraram um artefato ancestral que desencadeiu uma fusão cósmica",
            "foram escolhidos por entidades cósmicas para uma missão interdimensional",
            "sobreviveram à colisão de múltiplas linhas do tempo",
            "ativaram inadvertidamente um dispositivo de teletransporte quântico",
            "foram fundidos por uma explosão de energia multiversal",
            "encontraram o Santuário dos Universos Perdidos"
        ]
        
        self.locais = [
            "nas Ruínas de Chronos, onde o tempo se dobra",
            "no Nexus Infinito, centro de todas as realidades",
            "no Templo dos Deuses Antigos, entre dimensões",
            "na Cidade Flutuante de Aetheria, no espaço interdimensional",
            "nas Bibliotecas de Alexandria Multiversal",
            "no Palácio de Cristal da Rainha Dimensional",
            "nos Jardins Suspensos de Babylon-7",
            "no Observatório Cósmico de Galileu"
        ]
        
        self.viloes = [
            "o Lorde do Caos, que busca destruir todos os universos",
            "a Rainha das Sombras, que corrompe realidades",
            "o Devorador de Mundos, uma entidade cósmica faminta",
            "o Mestre do Tempo, que quer reescrever a história",
            "a Legião de Androides Multidimensionais",
            "o Culto dos Universos Sombrios",
            "o Parasita Dimensional que consome energias vitais",
            "o Tirano Interdimensional que escraviza civilizações"
        ]
        
        self.artefatos = [
            "o Cristal Multiversal",
            "o Livro das Realidades Infinitas",
            "o Cetro da Unificação Dimensional",
            "as Esferas da Harmonia Cósmica",
            "o Amuleto dos Deuses Antigos",
            "a Chave dos Portais Eternos",
            "o Orbe da Convergência",
            "o Coração do Multiverso"
        ]
        
        self.missoes = [
            "proteger o Cristal Multiversal da corrupção",
            "restaurar o equilíbrio entre as dimensões",
            "derrotar o Lorde do Caos antes que ele destrua tudo",
            "encontrar as Chaves dos Portais Eternos",
            "selar as brechas dimensionais",
            "unificar as alianças interdimensionales",
            "purificar as energias corrompidas",
            "estabelecer o Conselho Multiversal"
        ]
        
        self.consequencias = [
            "mas isso desencadeará uma guerra entre dimensões",
            "porém o preço será o sacrifício de uma realidade",
            "entretanto, um poder maior será despertado",
            "no entanto, segredos ancestrais serão revelados",
            "mas aliados inesperados se juntarão à causa",
            "porém traidores surgirão nas fileiras",
            "entretanto, o tecido da realidade ficará instável",
            "no entanto, o destino do multiverso estará em jogo"
        ]
    
    def gerar_historia_elaborada(self, personagens):
        """Gera uma história detalhada e épica para o crossover"""
        if len(personagens) < 2:
            return self.gerar_historia_curta(personagens)
        
        protagonistas = personagens[:3]  # Até 3 protagonistas principais
        
        # Elementos da narrativa
        acontecimento = random.choice(self.acontecimentos)
        local = random.choice(self.locais)
        vilao = random.choice(self.viloes)
        artefato = random.choice(self.artefatos)
        missao = random.choice(self.missoes)
        consequencia = random.choice(self.consequencias)
        
        # Construção da história
        historia = self._gerar_introducao(protagonistas, acontecimento, local)
        historia += self._gerar_desafio(vilao, artefato, missao)
        historia += self._gerar_conflito(consequencia)
        historia += self._gerar_resolucao(protagonistas)
        historia += self._gerar_epilogo()
        
        return historia
    
    def _gerar_introducao(self, protagonistas, acontecimento, local):
        """Gera a introdução da história"""
        intro = f"📜 **CRÔNICA MULTIVERSAL - {datetime.now().strftime('%d/%m/%Y')}**\n\n"
        intro += "🌌 **CAPÍTULO 1: O ENCONTRO DESTINADO**\n\n"
        
        if len(protagonistas) == 2:
            intro += f"{protagonistas[0]['nome']} ({protagonistas[0]['universo']}) e {protagonistas[1]['nome']} ({protagonistas[1]['universo']}) {acontecimento} {local}.\n\n"
        else:
            nomes = ", ".join([f"{p['nome']} ({p['universo']})" for p in protagonistas[:-1]])
            intro += f"{nomes} e {protagonistas[-1]['nome']} ({protagonistas[-1]['universo']}) {acontecimento} {local}.\n\n"
        
        intro += "Inicialmente desconfiados, logo perceberam que compartilhavam um destino comum. "
        intro += "Através de visões compartilhadas, compreenderam que suas realidades estavam interligadas por um fio cármico.\n\n"
        
        return intro
    
    def _gerar_desafio(self, vilao, artefato, missao):
        """Gera o desafio principal"""
        desafio = "⚡ **CAPÍTULO 2: O DESAFIO CÓSMICO**\n\n"
        desafio += f"Através de revelações cósmicas, descobriram a ameaça de {vilao}, "
        desafio += f"que busca controlar {artefato.lower()} para dominar todos os universos.\n\n"
        
        desafio += f"Sua missão: {missao}, {random.choice(self.consequencias)}\n\n"
        
        return desafio
    
    def _gerar_conflito(self, consequencia):
        """Gera o conflito da história"""
        conflito = "🔥 **CAPÍTULO 3: O CONFLITO INTERDIMENSIONAL**\n\n"
        conflito += "O caminho à frente é repleto de perigos. Batalhas épicas são travadas em múltiplas dimensões, "
        conflito += "enquanto os heróis aprendem a combinar seus poderes únicos.\n\n"
        
        conflito += f"Conflitos internos surgem quando {consequencia.lower()}\n\n"
        
        return conflito
    
    def _gerar_resolucao(self, protagonistas):
        """Gera a resolução da história"""
        resolucao = "✨ **CAPÍTULO 4: A FUSÃO DESTINADA**\n\n"
        resolucao += "No momento crítico, quando tudo parece perdido, os heróis descobrem "
        resolucao += "que sua verdadeira força está na união de suas diferenças.\n\n"
        
        resolucao += "Através de um ritual ancestral ou tecnologia avançada, eles se fundem em uma única entidade, "
        resolucao += "combinando o melhor de cada universo em uma forma totalmente nova.\n\n"
        
        return resolucao
    
    def _gerar_epilogo(self):
        """Gera o epílogo da história"""
        epilogo = "🌠 **EPÍLOGO: O NOVO AMANHÃ**\n\n"
        epilogo += "A ameaça é derrotada, mas o multiverso nunca mais será o mesmo. "
        epilogo += "Novas alianças são formadas entre os universos, e uma era de cooperação interdimensional se inicia.\n\n"
        
        epilogo += "Os heróis, agora fundidos, tornam-se guardiões do equilíbrio multiversal, "
        epilogo += "prontos para proteger todas as realidades de ameaças futuras.\n\n"
        
        epilogo += "___\n"
        epilogo += "📖 *Esta crônica será preservada nos Arquivos da Biblioteca Multiversal*"
        
        return epilogo
    
    def gerar_historia_curta(self, personagens):
        """Gera uma história curta (fallback)"""
        if len(personagens) < 2:
            return "História insuficiente para crossover épico"
        
        p1, p2 = personagens[0], personagens[1]
        return f"{p1['nome']} e {p2['nome']} se encontram em uma aventura interdimensional!"

    def gerar_dialogo_elaborado(self, personagem1, personagem2):
        """Gera diálogos mais elaborados entre personagens"""
        dialogos = [
            {
                "pergunta": "Por que estou sentindo uma energia tão familiar vindo de você?",
                "resposta": "Porque nossos destinos estão entrelaçados através do tecido do multiverso, {nome}."
            },
            {
                "pergunta": "Este lugar... não é meu universo. O que está acontecendo?",
                "resposta": "O equilíbrio cósmico foi quebrado, {nome}. Nossas realidades estão convergindo."
            },
            {
                "pergunta": "Seus poderes são diferentes de tudo que já vi. Você não é deste mundo?",
                "resposta": "Assim como você, {nome}, venho de um universo distante. Algo maior nos une."
            },
            {
                "pergunta": "Por que consigo entender sua língua? Isso é algum tipo de magia?",
                "resposta": "É o fluxo cósmico, {nome}. No Nexus, todas as barreiras são quebradas."
            }
        ]
        
        dialogo_escolhido = random.choice(dialogos)
        
        dialogo = f"💬 **DIÁLOGO DO DESTINO**\n\n"
        dialogo += f"{personagem1['nome']}: \"{dialogo_escolhido['pergunta']}\"\n"
        dialogo += f"{personagem2['nome']}: \"{dialogo_escolhido['resposta'].format(nome=personagem1['nome'])}\"\n\n"
        
        # Adiciona reação
        reacoes = [
            "Um silêncio cósmico paira entre eles, seguido por um entendimento mútuo.",
            "Seus olhos se encontram, e em um instante, séculos de sabedoria são compartilhados.",
            "Uma energia palpável circula entre eles, criando um vínculo instantâneo.",
            "O universo parece fazer uma pausa para testemunhar este encontro histórico."
        ]
        
        dialogo += f"*{random.choice(reacoes)}*"
        
        return dialogo

    def gerar_historia(self, personagens):
        """Mantém compatibilidade com o método antigo"""
        return self.gerar_historia_elaborada(personagens)

    def gerar_dialogo(self, personagem1, personagem2):
        """Mantém compatibilidade"""
        return self.gerar_dialogo_elaborado(personagem1, personagem2)

class FichaMultiversoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌌 Gerador de Fichas Multiverso")
        self.root.geometry("1200x800")
        self.root.configure(bg="#2c3e50")
        
        # Configuração de estilo
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_styles()
        
        self.fichas_geradas = []
        self.crossovers_gerados = []
        self.personagens_selecionados = []
        self.imagens_cache = {}
        self.gerador_historia = GeradorHistoria()
        
        self.setup_ui()
        
    def configure_styles(self):
        """Configura os estilos da interface"""
        self.style.configure('TFrame', background='#2c3e50')
        self.style.configure('TLabel', background='#2c3e50', foreground='white', font=('Arial', 10))
        self.style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#3498db')
        self.style.configure('TButton', font=('Arial', 10), padding=10)
        self.style.configure('Action.TButton', background='#3498db', foreground='white')
        self.style.configure('Crossover.TButton', background='#9b59b6', foreground='white')
        self.style.configure('DragonBall.TButton', background='#ff3838', foreground='white')
        self.style.configure('Card.TFrame', background='#34495e', relief='raised', borderwidth=2)
        self.style.configure('Crossover.TFrame', background='#2c3e50', relief='raised', borderwidth=3)
        
    def setup_ui(self):
        """Configura a interface do usuário"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        title_label = ttk.Label(main_frame, text="🌌 GERADOR DE FICHAS MULTIVERSO", style='Title.TLabel')
        title_label.pack(pady=10)
        
        # Frame de controles
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=10)
        
        # Botões de ação principais
        btn_frame = ttk.Frame(control_frame)
        btn_frame.pack()
        
        ttk.Button(btn_frame, text="🎲 Gerar Uma Ficha", command=self.gerar_uma_ficha, style='Action.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📊 Gerar Várias Fichas", command=self.gerar_varias_fichas).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Salvar Fichas", command=self.salvar_fichas).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔄 Limpar Tudo", command=self.limpar_tudo).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📊 Estatísticas", command=self.mostrar_estatisticas).pack(side=tk.LEFT, padx=5)
        
        # Botões de crossover
        crossover_frame = ttk.Frame(control_frame)
        crossover_frame.pack(pady=5)
        
        ttk.Button(crossover_frame, text="🤝 Selecionar para Crossover", 
                  command=self.mostrar_selecao_crossover, style='Crossover.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(crossover_frame, text="👀 Ver Selecionados", 
                  command=self.ver_selecionados, style='Crossover.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(crossover_frame, text="⚡ Gerar Crossover", 
                  command=self.gerar_crossover, style='Crossover.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(crossover_frame, text="🗑️ Limpar Seleção", 
                  command=self.limpar_selecao, style='Crossover.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(crossover_frame, text="⚔️ Batalha de Crossovers", 
                  command=self.batalha_crossovers, style='Crossover.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(crossover_frame, text="💾 Salvar Crossovers", 
                  command=self.salvar_crossovers, style='Crossover.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(crossover_frame, text="🐉 Testar Dragon Ball", 
                  command=self.testar_dragonball, style='DragonBall.TButton').pack(side=tk.LEFT, padx=5)
        
        # Área de exibição das fichas (com scrollbar)
        canvas = tk.Canvas(main_frame, bg='#2c3e50', highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas, style='TFrame')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 5))
        scrollbar.pack(side="right", fill="y")
        
        # Bind do mouse para scroll
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(int(-1*(event.delta/120)), "units")))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        # Barra de status
        self.status_var = tk.StringVar()
        self.status_var.set("Pronto para gerar fichas!")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def testar_dragonball(self):
        """Testa a API de Dragon Ball"""
        self.atualizar_status("🐉 Testando API Dragon Ball...")
        try:
            personagens = get_dragonball_characters()
            if personagens and personagens.get("items"):
                messagebox.showinfo("Dragon Ball API", f"API conectada! {len(personagens['items'])} personagens encontrados.")
            else:
                messagebox.showinfo("Dragon Ball API", "API em modo simulado. Usando dados locais.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao testar API Dragon Ball: {e}")
        self.atualizar_status("Pronto para gerar fichas!")
    
    def atualizar_status(self, mensagem):
        """Atualiza a barra de status"""
        self.status_var.set(mensagem)
        self.root.update_idletasks()
    
    def gerar_uma_ficha(self):
        """Gera uma única ficha em uma thread separada"""
        thread = threading.Thread(target=self._gerar_ficha_thread)
        thread.daemon = True
        thread.start()
    
    def gerar_varias_fichas(self):
        """Gera várias fichas em uma thread separada"""
        def ask_quantity():
            quantity = simpledialog.askinteger("Quantidade", "Quantas fichas deseja gerar? (1-10)", 
                                              minvalue=1, maxvalue=10, parent=self.root)
            if quantity:
                thread = threading.Thread(target=self._gerar_varias_thread, args=(quantity,))
                thread.daemon = True
                thread.start()
        
        self.root.after(100, ask_quantity)
    
    def _gerar_ficha_thread(self):
        """Thread para gerar uma ficha"""
        self.atualizar_status("🎲 Gerando ficha...")
        ficha = self.gerar_ficha_aleatoria()
        if ficha:
            self.root.after(0, lambda: self.exibir_ficha(ficha))
        self.atualizar_status("Ficha gerada com sucesso!")
    
    def _gerar_varias_thread(self, quantity):
        """Thread para gerar várias fichas"""
        self.atualizar_status(f"🔮 Gerando {quantity} fichas...")
        for i in range(quantity):
            ficha = self.gerar_ficha_aleatoria()
            if ficha:
                self.root.after(0, lambda f=ficha: self.exibir_ficha(f))
        self.atualizar_status(f"{quantity} fichas geradas com sucesso!")
    
    def obter_imagem_universo(self, universo):
        """Obtém imagem representativa do universo"""
        imagens = {
            "star_wars": "⭐",
            "dnd": "⚔️",
            "pokemon": "🎮",
            "game_of_thrones": "🛡️",
            "dragonball": "🐉"
        }
        return imagens.get(universo, "🌌")
    
    def obter_cor_universo(self, universo):
        """Obtém cor temática do universo"""
        cores = {
            "star_wars": "#ff6b6b",
            "dnd": "#48dbfb",
            "pokemon": "#feca57",
            "game_of_thrones": "#ff9ff3",
            "dragonball": "#ff3838"
        }
        return cores.get(universo, "#3498db")
    
    def gerar_ficha_aleatoria(self):
        """Gera uma ficha aleatória de algum universo"""
        apis = {
            "star_wars": self.gerar_ficha_star_wars,
            "dnd": self.gerar_ficha_dnd,
            "pokemon": self.gerar_ficha_pokemon,
            "game_of_thrones": self.gerar_ficha_game_of_thrones,
            "dragonball": self.gerar_ficha_dragonball
        }
        
        escolha = random.choice(list(apis.keys()))
        
        try:
            ficha = apis[escolha]()
            if ficha:
                ficha["universo"] = escolha
                ficha["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ficha["id"] = len(self.fichas_geradas) + 1
                return ficha
        except Exception as e:
            print(f"Erro ao gerar ficha: {e}")
        
        return None
    
    def gerar_ficha_star_wars(self):
        """Gera ficha de Star Wars"""
        opcoes = ["personagem", "planeta", "nave"]
        escolha = random.choice(opcoes)
        
        if escolha == "personagem":
            response = get_star_wars_people()
            if response and response.get("results"):
                personagem = random.choice(response["results"])
                return {
                    "tipo": "Personagem",
                    "nome": personagem['name'],
                    "detalhes": [
                        f"Altura: {personagem.get('height', 'N/A')} cm",
                        f"Peso: {personagem.get('mass', 'N/A')} kg",
                        f"Ano de Nascimento: {personagem.get('birth_year', 'N/A')}",
                        f"Gênero: {personagem.get('gender', 'N/A')}"
                    ],
                    "imagem": self.obter_imagem_star_wars(personagem['name'])
                }
        
        elif escolha == "planeta":
            response = get_star_wars_planets()
            if response and response.get("results"):
                planeta = random.choice(response["results"])
                return {
                    "tipo": "Planeta",
                    "nome": planeta['name'],
                    "detalhes": [
                        f"Clima: {planeta.get('climate', 'N/A')}",
                        f"Terreno: {planeta.get('terrain', 'N/A')}",
                        f"População: {planeta.get('population', 'N/A')}",
                        f"Diâmetro: {planeta.get('diameter', 'N/A')} km"
                    ],
                    "imagem": "🌍"
                }
        
        else:  # nave
            response = get_star_wars_starships()
            if response and response.get("results"):
                nave = random.choice(response["results"])
                return {
                    "tipo": "Nave Espacial",
                    "nome": nave['name'],
                    "detalhes": [
                        f"Modelo: {nave.get('model', 'N/A')}",
                        f"Fabricante: {nave.get('manufacturer', 'N/A')}",
                        f"Classe: {nave.get('starship_class', 'N/A')}",
                        f"Tripulação: {nave.get('crew', 'N/A')}"
                    ],
                    "imagem": "🚀"
                }
    
    def obter_imagem_star_wars(self, nome):
        """Tenta obter imagem do personagem de Star Wars"""
        return "👤"
    
    def gerar_ficha_dnd(self):
        """Gera ficha de D&D"""
        opcoes = ["raca", "classe", "feitico"]
        escolha = random.choice(opcoes)
        
        if escolha == "raca":
            response = get_dnd_races()
            if response and response.get("results"):
                raca = random.choice(response["results"])
                return {
                    "tipo": "Raça",
                    "nome": raca['name'],
                    "detalhes": [f"ID: {raca.get('index', 'N/A')}"],
                    "imagem": "🧙"
                }
        
        elif escolha == "classe":
            response = get_dnd_classes()
            if response and response.get("results"):
                classe = random.choice(response["results"])
                return {
                    "tipo": "Classe",
                    "nome": classe['name'],
                    "detalhes": [f"ID: {classe.get('index', 'N/A')}"],
                    "imagem": "⚔️"
                }
        
        else:  # feitico
            response = get_dnd_spells()
            if response and response.get("results"):
                feitico = random.choice(response["results"])
                return {
                    "tipo": "Feitiço",
                    "nome": feitico['name'],
                    "detalhes": [f"ID: {feitico.get('index', 'N/A')}"],
                    "imagem": "✨"
                }
    
    def gerar_ficha_pokemon(self):
        """Gera ficha de Pokémon"""
        response = get_pokemon_list(150)
        if response and response.get("results"):
            pokemon_data = random.choice(response["results"])
            detalhes = get_pokemon_details(pokemon_data["url"])
            
            if detalhes:
                tipos = ", ".join([tipo["type"]["name"].capitalize() for tipo in detalhes["types"]])
                habilidades = ", ".join([habilidade["ability"]["name"].capitalize() for habilidade in detalhes["abilities"][:2]])
                
                # Tenta obter a imagem oficial do Pokémon
                imagem_url = detalhes["sprites"]["front_default"] if "sprites" in detalhes else None
                
                return {
                    "tipo": "Pokémon",
                    "nome": pokemon_data['name'].capitalize(),
                    "detalhes": [
                        f"Altura: {detalhes['height'] / 10:.1f} m",
                        f"Peso: {detalhes['weight'] / 10:.1f} kg",
                        f"Tipo(s): {tipos}",
                        f"Habilidades: {habilidades}"
                    ],
                    "imagem": imagem_url,
                    "imagem_url": imagem_url
                }
        return None
    
    def gerar_ficha_game_of_thrones(self):
        """Gera ficha de Game of Thrones"""
        opcoes = ["personagem", "casa"]
        escolha = random.choice(opcoes)
        
        if escolha == "personagem":
            response = get_game_of_thrones_characters()
            if response and isinstance(response, list):
                personagem = random.choice(response)
                return {
                    "tipo": "Personagem",
                    "nome": personagem['fullName'],
                    "detalhes": [
                        f"Título: {personagem.get('title', 'N/A')}",
                        f"Família: {personagem.get('family', 'N/A')}",
                        f"Personagem de: Game of Thrones"
                    ],
                    "imagem": "👑"
                }
        
        else:  # casa
            response = get_game_of_thrones_houses()
            if response and isinstance(response, list):
                casa = random.choice(response)
                return {
                    "tipo": "Casa",
                    "nome": casa['name'],
                    "detalhes": [
                        f"Região: {casa.get('region', 'N/A')}",
                        f"Lema: {casa.get('coatOfArms', 'N/A')}",
                        f"Casa de: Game of Thrones"
                    ],
                    "imagem": "🏰"
                }
        return None
    
    def gerar_ficha_dragonball(self):
        """Gera ficha de Dragon Ball"""
        opcoes = ["personagem", "planeta", "transformacao", "esfera"]
        escolha = random.choice(opcoes)
        
        if escolha == "personagem":
            response = get_dragonball_characters()
            if response and response.get("items"):
                personagem = random.choice(response["items"])
                detalles = get_dragonball_character_by_id(personagem["id"])
                
                if detalles:
                    return {
                        "tipo": "Personagem",
                        "nome": personagem['name'],
                        "detalhes": [
                            f"Raça: {detalles.get('race', 'Desconhecida')}",
                            f"Ki: {detalles.get('ki', 'N/A')}",
                            f"Transformações: {len(detalles.get('transformations', []))}",
                            f"Gênero: {detalles.get('gender', 'N/A')}",
                            f"Planeta: {detalles.get('originPlanet', {}).get('name', 'Desconhecido')}"
                        ],
                        "imagem": detalles.get('image', '🐉'),
                        "imagem_url": detalles.get('image'),
                        "ki": detalles.get('ki', 0),
                        "transformacoes": detalles.get('transformations', [])
                    }
            else:
                # Fallback para dados simulados se a API não estiver disponível
                personagens_db = [
                    {"name": "Goku", "race": "Saiyajin", "ki": "9000", "gender": "Male"},
                    {"name": "Vegeta", "race": "Saiyajin", "ki": "8500", "gender": "Male"},
                    {"name": "Gohan", "race": "Half-Saiyajin", "ki": "6000", "gender": "Male"},
                    {"name": "Piccolo", "race": "Namekian", "ki": "5000", "gender": "Male"},
                    {"name": "Freeza", "race": "Frieza Race", "ki": "12000", "gender": "Male"}
                ]
                personagem = random.choice(personagens_db)
                return {
                    "tipo": "Personagem",
                    "nome": personagem['name'],
                    "detalhes": [
                        f"Raça: {personagem['race']}",
                        f"Ki: {personagem['ki']}",
                        f"Transformações: {random.randint(1, 5)}",
                        f"Gênero: {personagem['gender']}",
                        f"Planeta: {random.choice(['Tierra', 'Vegeta', 'Namek', 'Earth'])}"
                    ],
                    "imagem": "🐉",
                    "ki": int(personagem['ki']),
                    "transformacoes": []
                }
        
        elif escolha == "planeta":
            response = get_dragonball_planets()
            if response and response.get("items"):
                planeta = random.choice(response["items"])
                return {
                    "tipo": "Planeta",
                    "nome": planeta['name'],
                    "detalhes": [
                        f"Diâmetro: {planeta.get('diameter', 'N/A')} km",
                        f"População: {planeta.get('population', 'N/A')}",
                        f"Gravidade: {planeta.get('gravity', 'N/A')} g",
                        f"Clima: {planeta.get('climate', 'N/A')}"
                    ],
                    "imagem": "🌍"
                }
            else:
                # Fallback para dados simulados
                planetas_db = [
                    {"name": "Tierra", "diameter": "12742", "population": "7.8 bilhões", "climate": "Temperado"},
                    {"name": "Namek", "diameter": "20500", "population": "100", "climate": "Tropical"},
                    {"name": "Vegeta", "diameter": "15000", "population": "Destruído", "climate": "Árido"},
                    {"name": "Heaven", "diameter": "N/A", "population": "Angels", "climate": "Paradisíaco"}
                ]
                planeta = random.choice(planetas_db)
                return {
                    "tipo": "Planeta",
                    "nome": planeta['name'],
                    "detalhes": [
                        f"Diâmetro: {planeta['diameter']} km",
                        f"População: {planeta['population']}",
                        f"Gravidade: {random.randint(1, 10)} g",
                        f"Clima: {planeta['climate']}"
                    ],
                    "imagem": "🌍"
                }
        
        elif escolha == "transformacao":
            transformacoes = get_dragonball_transformaciones()
            if transformacoes:
                transformacao = random.choice(transformacoes)
                return {
                    "tipo": "Transformação",
                    "nome": transformacao['nombre'],
                    "detalhes": [
                        f"Nível: {transformacao['nivel']}",
                        f"Multiplicador de Ki: {transformacao['multiplicador_ki']}x",
                        f"Tipo: {'Saiyajin' if 'Saiyajin' in transformacao['nombre'] else 'Técnica'}",
                        f"Requisitos: {'Ki elevado' if transformacao['nivel'] > 2 else 'Treinamento básico'}"
                    ],
                    "imagem": "✨",
                    "nivel": transformacao['nivel'],
                    "multiplicador_ki": transformacao['multiplicador_ki']
                }
        
        else:  # esfera
            response = get_dragonball_esferas()
            if response and response.get("esferas"):
                esfera = random.choice(response["esferas"])
                return {
                    "tipo": "Esfera do Dragão",
                    "nome": f"Esfera de {esfera.get('estrella', 'N/A')} Estrelas",
                    "detalhes": [
                        f"Número: {esfera['numero']}",
                        f"Estrelas: {esfera.get('estrella', 'N/A')}",
                        f"Planeta: {esfera.get('planeta', 'Tierra')}",
                        f"Estado: {'Encontrada' if random.random() > 0.5 else 'Perdida'}"
                    ],
                    "imagem": "🌟",
                    "numero_estrelas": esfera.get('estrella', 1)
                }
            else:
                # Fallback para dados simulados
                esfera_num = random.randint(1, 7)
                return {
                    "tipo": "Esfera do Dragão",
                    "nome": f"Esfera de {esfera_num} Estrelas",
                    "detalhes": [
                        f"Número: {esfera_num}",
                        f"Estrelas: {esfera_num}",
                        f"Planeta: {random.choice(['Tierra', 'Namek', 'Heaven'])}",
                        f"Estado: {'Encontrada' if random.random() > 0.5 else 'Perdida'}"
                    ],
                    "imagem": "🌟",
                    "numero_estrelas": esfera_num
                }
        
        return None
    
    def carregar_imagem_url(self, url):
        """Carrega imagem a partir de uma URL"""
        try:
            if url in self.imagens_cache:
                return self.imagens_cache[url]
            
            response = requests.get(url)
            response.raise_for_status()
            
            image_data = BytesIO(response.content)
            image = Image.open(image_data)
            image = image.resize((100, 100), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            self.imagens_cache[url] = photo
            return photo
        except:
            return None
    
    def exibir_ficha(self, ficha):
        """Exibe uma ficha na interface"""
        # Cria frame para a ficha
        card_frame = ttk.Frame(self.scrollable_frame, style='Card.TFrame')
        card_frame.pack(fill=tk.X, pady=5, padx=10)
        
        # Frame de conteúdo
        content_frame = ttk.Frame(card_frame)
        content_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Ícone do universo
        icon_label = ttk.Label(content_frame, text=self.obter_imagem_universo(ficha["universo"]), 
                              font=('Arial', 24))
        icon_label.grid(row=0, column=0, rowspan=3, padx=(0, 10), sticky='n')
        
        # Imagem (se disponível)
        img_label = ttk.Label(content_frame, text=ficha.get("imagem", "🌌"), 
                             font=('Arial', 48))
        
        # Se temos uma URL de imagem, tenta carregar
        if ficha.get("imagem_url"):
            photo = self.carregar_imagem_url(ficha["imagem_url"])
            if photo:
                img_label.configure(image=photo, text="")
                img_label.image = photo  # Manter referência
        
        img_label.grid(row=0, column=1, rowspan=3, padx=10, sticky='n')
        
        # Informações da ficha
        universo_nome = ficha["universo"].replace("_", " ").title()
        title_text = f"{ficha['tipo']} de {universo_nome}"
        
        title_label = ttk.Label(content_frame, text=title_text, 
                               font=('Arial', 12, 'bold'), 
                               foreground=self.obter_cor_universo(ficha["universo"]))
        title_label.grid(row=0, column=2, sticky='w')
        
        name_label = ttk.Label(content_frame, text=ficha['nome'], 
                              font=('Arial', 14, 'bold'))
        name_label.grid(row=1, column=2, sticky='w')
        
        # Detalhes
        details_frame = ttk.Frame(content_frame)
        details_frame.grid(row=2, column=2, sticky='w')
        
        for i, detalhe in enumerate(ficha['detalhes']):
            ttk.Label(details_frame, text=f"• {detalhe}").grid(row=i, column=0, sticky='w')
        
        # Informações especiais para Dragon Ball
        if ficha["universo"] == "dragonball" and ficha["tipo"] == "Personagem":
            if "ki" in ficha:
                ttk.Label(details_frame, text=f"• Poder de Luta: {ficha['ki']}").grid(row=len(ficha['detalhes']), column=0, sticky='w')
        
        # Timestamp
        time_label = ttk.Label(content_frame, text=ficha['timestamp'], 
                              font=('Arial', 8), foreground='#95a5a6')
        time_label.grid(row=3, column=2, sticky='e')
        
        # Botão para selecionar para crossover
        ttk.Button(content_frame, text="🤝 Selecionar para Crossover", 
                  command=lambda: self.selecionar_ficha_especifica(ficha)).grid(row=4, column=2, sticky='w', pady=5)
        
        # Adiciona à lista de fichas
        self.fichas_geradas.append(ficha)
    
    def selecionar_ficha_especifica(self, ficha):
        """Seleciona uma ficha específica para crossover"""
        self.personagens_selecionados.append(ficha)
        messagebox.showinfo("Selecionado", 
                           f"{ficha['nome']} selecionado para crossover!\n"
                           f"Total selecionados: {len(self.personagens_selecionados)}")
    
    def mostrar_selecao_crossover(self):
        """Mostra janela de seleção visual para crossover"""
        if len(self.fichas_geradas) < 2:
            messagebox.showwarning("Aviso", "Precisa de pelo menos 2 fichas para crossover!")
            return
        
        # Cria janela de seleção
        selecao_window = tk.Toplevel(self.root)
        selecao_window.title("🤝 Selecionar Personagens para Crossover")
        selecao_window.geometry("500x400")
        selecao_window.configure(bg="#2c3e50")
        
        # Frame principal
        main_frame = ttk.Frame(selecao_window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        ttk.Label(main_frame, text="Selecione os personagens para crossover:", 
                 font=('Arial', 12, 'bold')).pack(pady=5)
        
        # Listbox com scroll
        frame_lista = ttk.Frame(main_frame)
        frame_lista.pack(fill=tk.BOTH, expand=True, pady=10)
        
        scrollbar = ttk.Scrollbar(frame_lista)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        lista_selecao = Listbox(frame_lista, selectmode=MULTIPLE, 
                               yscrollcommand=scrollbar.set,
                               font=('Arial', 10), height=15)
        lista_selecao.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=lista_selecao.yview)
        
        # Preenche a lista
        for i, ficha in enumerate(self.fichas_geradas):
            lista_selecao.insert(END, f"{ficha['nome']} ({ficha['universo']})")
        
        # Frame de botões
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)
        
        def confirmar_selecao():
            selecionados = lista_selecao.curselection()
            if len(selecionados) < 2:
                messagebox.showwarning("Aviso", "Selecione pelo menos 2 personagens!")
                return
            
            self.personagens_selecionados = []
            for index in selecionados:
                self.personagens_selecionados.append(self.fichas_geradas[index])
            
            messagebox.showinfo("Selecionados", 
                               f"{len(selecionados)} personagens selecionados para crossover!")
            selecao_window.destroy()
        
        ttk.Button(btn_frame, text="✅ Confirmar Seleção", 
                  command=confirmar_selecao, style='Action.TButton').pack(side=tk.LEFT, padx=5)
        
        ttk.Button(btn_frame, text="❌ Cancelar", 
                  command=selecao_window.destroy).pack(side=tk.LEFT, padx=5)

    def ver_selecionados(self):
        """Mostra os personagens atualmente selecionados"""
        if not self.personagens_selecionados:
            messagebox.showinfo("Selecionados", "Nenhum personagem selecionado!")
            return
        
        janela = tk.Toplevel(self.root)
        janela.title("👀 Personagens Selecionados")
        janela.geometry("400x300")
        
        frame = ttk.Frame(janela, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Personagens Selecionados para Crossover:", 
                 font=('Arial', 12, 'bold')).pack(pady=5)
        
        for i, personagem in enumerate(self.personagens_selecionados, 1):
            ttk.Label(frame, text=f"{i}. {personagem['nome']} ({personagem['universo']})").pack(anchor='w')
        
        ttk.Button(frame, text="Fechar", command=janela.destroy).pack(pady=10)

    def limpar_selecao(self):
        """Limpa a seleção atual de personagens"""
        self.personagens_selecionados = []
        messagebox.showinfo("Limpo", "Seleção de personagens limpa!")

    def gerar_crossover(self):
        """Gera um crossover com os personagens selecionados"""
        if len(self.personagens_selecionados) < 2:
            messagebox.showwarning("Aviso", "Selecione pelo menos 2 personagens para crossover!")
            return
        
        # Verifica combinações especiais
        universos = [p['universo'] for p in self.personagens_selecionados]
        combinacao_encontrada = None
        
        for chave, combinacao in COMBINACOES_ESPECIAIS.items():
            if set(combinacao['universos']) == set(universos):
                combinacao_encontrada = combinacao
                break
        
        # Cria a ficha de crossover
        crossover = {
            "tipo": "Crossover Especial" if combinacao_encontrada else "Crossover",
            "nome": combinacao_encontrada['nome'] if combinacao_encontrada else "Fusão Multiversal",
            "descricao": combinacao_encontrada['descricao'] if combinacao_encontrada else "Uma fusão de poderes de múltiplos universos",
            "universos": universos,
            "personagens": [p['nome'] for p in self.personagens_selecionados],
            "habilidades": self.gerar_habilidades_crossover(universos, combinacao_encontrada),
            "historia": self.gerador_historia.gerar_historia(self.personagens_selecionados),
            "dialogo": self.gerador_historia.gerar_dialogo(self.personagens_selecionados[0], self.personagens_selecionados[1]),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Exibe o crossover
        self.exibir_crossover(crossover)
        self.crossovers_gerados.append(crossover)

    def gerar_habilidades_crossover(self, universos, combinacao_especial=None):
        """Gera habilidades para o crossover"""
        if combinacao_especial:
            return combinacao_especial['habilidades']
        
        habilidades = []
        for universo in universos:
            if universo in HABILIDADES_UNIVERSO:
                habilidades.extend(random.sample(HABILIDADES_UNIVERSO[universo], 2))
        
        # Adiciona habilidades elementais aleatórias
        elemento = random.choice(ELEMENTOS)
        habilidades.append(f"Ataque de {elemento}")
        habilidades.append(f"Proteção de {elemento}")
        
        return list(set(habilidades))[:5]  # Limita a 5 habilidades únicas

    def exibir_crossover(self, crossover):
        """Exibe um crossover na interface"""
        # Cria frame para o crossover
        crossover_frame = ttk.Frame(self.scrollable_frame, style='Crossover.TFrame')
        crossover_frame.pack(fill=tk.X, pady=10, padx=10)
        
        content_frame = ttk.Frame(crossover_frame, padding="15")
        content_frame.pack(fill=tk.X)
        
        # Título
        title_label = ttk.Label(content_frame, text="🌌 CROSSOVER MULTIVERSAL", 
                               font=('Arial', 16, 'bold'), foreground='#9b59b6')
        title_label.pack(pady=5)
        
        # Nome do crossover
        name_label = ttk.Label(content_frame, text=crossover['nome'], 
                              font=('Arial', 14, 'bold'))
        name_label.pack(pady=5)
        
        # Descrição
        desc_label = ttk.Label(content_frame, text=crossover['descricao'], 
                              font=('Arial', 10, 'italic'))
        desc_label.pack(pady=2)
        
        # Personagens envolvidos
        personagens_text = " + ".join([f"{p['nome']} ({p})" for p in crossover['universos']])
        ttk.Label(content_frame, text=f"Personagens: {personagens_text}").pack(pady=2)
        
        # Habilidades
        ttk.Label(content_frame, text="Habilidades:", font=('Arial', 11, 'bold')).pack(pady=(10, 5))
        for habilidade in crossover['habilidades']:
            ttk.Label(content_frame, text=f"• {habilidade}").pack(anchor='w')
        
        # História
        ttk.Label(content_frame, text="História:", font=('Arial', 11, 'bold')).pack(pady=(10, 5))
        historia_text = tk.Text(content_frame, height=8, width=60, wrap=tk.WORD, 
                               font=('Arial', 9), bg='#34495e', fg='white')
        historia_text.insert('1.0', crossover['historia'])
        historia_text.config(state='disabled')
        historia_text.pack(fill=tk.X, pady=5)
        
        # Diálogo (se houver)
        if crossover.get('dialogo'):
            ttk.Label(content_frame, text="Diálogo Destino:", font=('Arial', 11, 'bold')).pack(pady=(10, 5))
            dialogo_text = tk.Text(content_frame, height=4, width=60, wrap=tk.WORD, 
                                  font=('Arial', 9, 'italic'), bg='#34495e', fg='white')
            dialogo_text.insert('1.0', crossover['dialogo'])
            dialogo_text.config(state='disabled')
            dialogo_text.pack(fill=tk.X, pady=5)
        
        # Timestamp
        ttk.Label(content_frame, text=crossover['timestamp'], 
                 font=('Arial', 8), foreground='#95a5a6').pack(pady=5)

    def batalha_crossovers(self):
        """Simula uma batalha entre crossovers"""
        if len(self.crossovers_gerados) < 2:
            messagebox.showwarning("Aviso", "Precisa de pelo menos 2 crossovers para batalha!")
            return
        
        # Seleciona dois crossovers aleatórios
        crossover1, crossover2 = random.sample(self.crossovers_gerados, 2)
        
        # Simula a batalha
        vencedor = crossover1 if random.random() > 0.5 else crossover2
        perdedor = crossover2 if vencedor == crossover1 else crossover1
        
        # Cria resultado da batalha
        resultado = {
            "tipo": "Batalha de Crossovers",
            "vencedor": vencedor['nome'],
            "perdedor": perdedor['nome'],
            "dano_total": random.randint(1000, 10000),
            "duracao": f"{random.randint(1, 10)} minutos",
            "habilidade_decisiva": random.choice(vencedor['habilidades']),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Exibe resultado
        self.exibir_batalha(resultado)

    def exibir_batalha(self, batalha):
        """Exibe resultado de batalha"""
        battle_frame = ttk.Frame(self.scrollable_frame, style='Crossover.TFrame')
        battle_frame.pack(fill=tk.X, pady=10, padx=10)
        
        content_frame = ttk.Frame(battle_frame, padding="15")
        content_frame.pack(fill=tk.X)
        
        # Título
        ttk.Label(content_frame, text="⚔️ BATALHA DE CROSSOVERS", 
                 font=('Arial', 16, 'bold'), foreground='#e74c3c').pack(pady=5)
        
        # Resultado
        ttk.Label(content_frame, text=f"Vencedor: {batalha['vencedor']}", 
                 font=('Arial', 14, 'bold'), foreground='#27ae60').pack(pady=2)
        ttk.Label(content_frame, text=f"Perdedor: {batalha['perdedor']}", 
                 font=('Arial', 12)).pack(pady=2)
        
        # Estatísticas
        ttk.Label(content_frame, text=f"Dano Total: {batalha['dano_total']}").pack(pady=2)
        ttk.Label(content_frame, text=f"Duração: {batalha['duracao']}").pack(pady=2)
        ttk.Label(content_frame, text=f"Habilidade Decisiva: {batalha['habilidade_decisiva']}").pack(pady=2)
        
        # Descrição épica
        descricoes = [
            f"Uma batalha épica que ecoará através das dimensões!",
            f"O multiverso nunca mais será o mesmo após este confronto!",
            f"Os deuses do cosmos testemunharam esta batalha lendária!",
            f"O equilíbrio do poder multiversal mudará para sempre!"
        ]
        ttk.Label(content_frame, text=random.choice(descricoes), 
                 font=('Arial', 10, 'italic')).pack(pady=10)
        
        ttk.Label(content_frame, text=batalha['timestamp'], 
                 font=('Arial', 8), foreground='#95a5a6').pack(pady=5)

    def salvar_fichas(self):
        """Salva as fichas geradas em um arquivo JSON"""
        if not self.fichas_geradas:
            messagebox.showwarning("Aviso", "Nenhuma ficha para salvar!")
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"fichas_multiverso_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.fichas_geradas, f, ensure_ascii=False, indent=2)
            
            messagebox.showinfo("Sucesso", f"Fichas salvas em {filename}!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {e}")

    def salvar_crossovers(self):
        """Salva os crossovers gerados"""
        if not self.crossovers_gerados:
            messagebox.showwarning("Aviso", "Nenhum crossover para salvar!")
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"crossovers_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.crossovers_gerados, f, ensure_ascii=False, indent=2)
            
            messagebox.showinfo("Sucesso", f"Crossovers salvos em {filename}!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {e}")

    def mostrar_estatisticas(self):
        """Mostra estatísticas das fichas geradas"""
        if not self.fichas_geradas:
            messagebox.showinfo("Estatísticas", "Nenhuma ficha gerada ainda!")
            return
        
        # Contagem por universo
        universos = {}
        for ficha in self.fichas_geradas:
            universo = ficha['universo']
            universos[universo] = universos.get(universo, 0) + 1
        
        # Cria texto de estatísticas
        stats_text = "📊 ESTATÍSTICAS DAS FICHAS\n\n"
        stats_text += f"Total de fichas: {len(self.fichas_geradas)}\n"
        stats_text += f"Total de crossovers: {len(self.crossovers_gerados)}\n\n"
        
        stats_text += "📈 Por Universo:\n"
        for universo, quantidade in universos.items():
            stats_text += f"• {universo.replace('_', ' ').title()}: {quantidade}\n"
        
        # Universo mais comum
        if universos:
            mais_comum = max(universos.items(), key=lambda x: x[1])
            stats_text += f"\n🎯 Universo mais comum: {mais_comum[0].replace('_', ' ').title()} ({mais_comum[1]})\n"
        
        messagebox.showinfo("Estatísticas", stats_text)

    def limpar_tudo(self):
        """Limpa todas as fichas e crossovers"""
        if messagebox.askyesno("Confirmar", "Deseja limpar TODAS as fichas e crossovers?"):
            self.fichas_geradas = []
            self.crossovers_gerados = []
            self.personagens_selecionados = []
            
            # Limpa a interface
            for widget in self.scrollable_frame.winfo_children():
                widget.destroy()
            
            messagebox.showinfo("Limpo", "Tudo foi limpo!")
            self.atualizar_status("Pronto para gerar fichas!")

def main():
    """Função principal"""
    root = tk.Tk()
    app = FichaMultiversoApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()