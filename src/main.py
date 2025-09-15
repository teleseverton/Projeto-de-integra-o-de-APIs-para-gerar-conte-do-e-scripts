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

# Serviços de API
def get_star_wars_people():
    """Busca personagens na API de Star Wars."""
    url = "https://swapi.dev/api/people/"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar personagens de Star Wars: {e}")
        return {"results": []}

def get_star_wars_planets():
    """Busca planetas na API de Star Wars."""
    url = "https://swapi.dev/api/planets/"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar planetas de Star Wars: {e}")
        return {"results": []}

def get_star_wars_starships():
    """Busca naves na API de Star Wars."""
    url = "https://swapi.dev/api/starships/"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar naves de Star Wars: {e}")
        return {"results": []}

def get_dnd_races():
    """Busca raças na API de Dungeons & Dragons."""
    url = "https://www.dnd5eapi.co/api/races"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar raças de D&D: {e}")
        return {"results": []}

def get_dnd_classes():
    """Busca classes na API de Dungeons & Dragons."""
    url = "https://www.dnd5eapi.co/api/classes"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar classes de D&D: {e}")
        return {"results": []}

def get_dnd_spells():
    """Busca feitiços na API de Dungeons & Dragons."""
    url = "https://www.dnd5eapi.co/api/spells"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar feitiços de D&D: {e}")
        return {"results": []}

def get_pokemon_list(limit=150):
    """Busca uma lista de Pokémon na PokeAPI."""
    url = f"https://pokeapi.co/api/v2/pokemon?limit={limit}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar lista de Pokémon: {e}")
        return {"results": []}

def get_pokemon_details(url):
    """Busca detalhes de um Pokémon na PokeAPI."""
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar detalhes do Pokémon: {e}")
        return None

def get_game_of_thrones_characters():
    """Busca personagens na API de Game of Thrones."""
    url = "https://thronesapi.com/api/v2/Characters"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar personagens de Game of Thrones: {e}")
        return []

def get_game_of_thrones_houses():
    """Busca casas na API de Game of Thrones."""
    url = "https://api.gameofthronesquotes.xyz/v1/houses"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar casas de Game of Thrones: {e}")
        return []

def get_dragonball_characters():
    """Busca personagens na API de Dragon Ball."""
    url = "https://dragonball-api.com/api/characters"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar personagens de Dragon Ball: {e}")
        return {"items": []}

def get_dragonball_character_by_id(char_id):
    """Busca detalhes de um personagem de Dragon Ball pelo ID."""
    url = f"https://dragonball-api.com/api/characters/{char_id}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar detalhes do personagem de Dragon Ball: {e}")
        return None

def get_dragonball_planets():
    """Busca planetas na API de Dragon Ball."""
    url = "https://dragonball-api.com/api/planets"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar planetas de Dragon Ball: {e}")
        return {"items": []}

def get_dragonball_transformacoes():
    """Busca transformações na API de Dragon Ball."""
    url = "https://dragonball-api.com/api/transformations"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar transformações de Dragon Ball: {e}")
        return []

def get_dragonball_esferas():
    """Busca esferas do dragão na API de Dragon Ball."""
    url = "https://dragonball-api.com/api/dragon-balls"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Erro ao buscar esferas de Dragon Ball: {e}")
        return {"esferas": []}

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
        
        intro += "Inicialmente desconfiados, logo perceberam que compartilhavam um destino comum.\n"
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
        epilogo += "A ameaça é derrotada, mas o multiverso nunca mais será o mesmo.\n"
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
        quantity = simpledialog.askinteger("Quantidade", "Quantas fichas deseja gerar? (1-10)", minvalue=1, maxvalue=10, parent=self.root)
        if quantity:
            thread = threading.Thread(target=self._gerar_varias_thread, args=(quantity,))
            thread.daemon = True
            thread.start()
    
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
        else: # nave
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
        return None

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
        else: # feitico
            response = get_dnd_spells()
            if response and response.get("results"):
                feitico = random.choice(response["results"])
                return {
                    "tipo": "Feitiço",
                    "nome": feitico['name'],
                    "detalhes": [f"ID: {feitico.get('index', 'N/A')}"],
                    "imagem": "✨"
                }
        return None

    def gerar_ficha_pokemon(self):
        """Gera ficha de Pokémon"""
        response = get_pokemon_list(150)
        if response and response.get("results"):
            pokemon_data = random.choice(response["results"])
            detalhes = get_pokemon_details(pokemon_data["url"])
            if detalhes:
                tipos = ", ".join([tipo["type"]["name"].capitalize() for tipo in detalhes["types"]])
                habilidades = ", ".join([habilidade["ability"]["name"].capitalize() for habilidade in detalhes["abilities"][:2]])
                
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
        else: # casa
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
        opcoes = ["personagem", "planeta", "transformacao"]
        escolha = random.choice(opcoes)
        if escolha == "personagem":
            response = get_dragonball_characters()
            if response and response.get("items"):
                personagem_data = random.choice(response["items"])
                detalhes = get_dragonball_character_by_id(personagem_data["id"])
                if detalhes:
                    return {
                        "tipo": "Personagem",
                        "nome": detalhes['name'],
                        "detalhes": [
                            f"Raça: {detalhes.get('race', 'N/A')}",
                            f"Ki: {detalhes.get('ki', 'N/A')}",
                            f"Gênero: {detalhes.get('gender', 'N/A')}",
                            f"Transformações: {', '.join(detalhes.get('transformations', []))}"
                        ],
                        "imagem": "🐉"
                    }
        elif escolha == "planeta":
            response = get_dragonball_planets()
            if response and response.get("items"):
                planeta = random.choice(response["items"])
                return {
                    "tipo": "Planeta",
                    "nome": planeta['name'],
                    "detalhes": [
                        f"Diâmetro: {planeta.get('diameter', 'N/A')}",
                        f"População: {planeta.get('population', 'N/A')}",
                        f"Clima: {planeta.get('climate', 'N/A')}",
                        f"Gravidade: {planeta.get('gravity', 'N/A')}"
                    ],
                    "imagem": "🪐"
                }
        else: # transformacao
            response = get_dragonball_transformacoes()
            if response and isinstance(response, list):
                transformacao = random.choice(response)
                return {
                    "tipo": "Transformação",
                    "nome": transformacao['nombre'],
                    "detalhes": [
                        f"Nível: {transformacao.get('nivel', 'N/A')}",
                        f"Multiplicador de Ki: {transformacao.get('multiplicador_ki', 'N/A')}"
                    ],
                    "imagem": "💥"
                }
        return None

    def exibir_ficha(self, ficha):
        """Exibe uma ficha na interface gráfica"""
        card_frame = ttk.Frame(self.scrollable_frame, padding="15", style='Card.TFrame')
        card_frame.pack(fill=tk.X, pady=10)
        
        # Cor de fundo do card
        card_frame.configure(style=f'Card.{ficha["universo"]}.TFrame')
        self.style.configure(f'Card.{ficha["universo"]}.TFrame', background=self.obter_cor_universo(ficha["universo"]))
        
        # Título da ficha
        title_label = ttk.Label(card_frame, text=f"Ficha #{ficha['id']}: {ficha['nome']}", 
                                style=f'Title.{ficha["universo"]}.TLabel')
        self.style.configure(f'Title.{ficha["universo"]}.TLabel', background=self.obter_cor_universo(ficha["universo"]), foreground='white', font=('Arial', 12, 'bold'))
        title_label.pack(anchor=tk.W, pady=(0, 5))
        
        # Ícone do universo
        universo_label = ttk.Label(card_frame, text=f"Universo: {self.obter_imagem_universo(ficha['universo'])}", 
                                   style=f'Label.{ficha["universo"]}.TLabel')
        self.style.configure(f'Label.{ficha["universo"]}.TLabel', background=self.obter_cor_universo(ficha["universo"]), foreground='white')
        universo_label.pack(anchor=tk.W)

        # Imagem do Pokémon (se aplicável)
        if ficha.get("imagem_url"):
            threading.Thread(target=self.carregar_imagem, args=(ficha["imagem_url"], card_frame)).start()
        else:
            imagem_label = ttk.Label(card_frame, text=ficha.get("imagem", "❓"), font=('Arial', 40))
            imagem_label.pack(pady=10)

        # Detalhes da ficha
        detalhes_frame = ttk.Frame(card_frame, style='TFrame')
        detalhes_frame.pack(fill=tk.X)
        
        detalhes_frame.configure(style=f'Card.{ficha["universo"]}.TFrame')
        
        for detalhe in ficha["detalhes"]:
            detalhe_label = ttk.Label(detalhes_frame, text=f"• {detalhe}", style=f'Label.{ficha["universo"]}.TLabel')
            detalhe_label.pack(anchor=tk.W)
            
        self.fichas_geradas.append(ficha)
        
        # Adiciona o botão de seleção
        ttk.Button(card_frame, text="Selecionar para Crossover", 
                   command=lambda: self.selecionar_para_crossover(ficha)).pack(pady=5)
                   
    def carregar_imagem(self, url, parent_frame):
        """Carrega uma imagem da internet em uma thread"""
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status()
            image_data = BytesIO(response.content)
            img = Image.open(image_data)
            img = img.resize((96, 96), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)

            # Crie o label na thread principal
            self.root.after(0, lambda: self._exibir_imagem_na_thread_principal(photo, parent_frame))
        except Exception as e:
            print(f"Erro ao carregar imagem: {e}")
            self.root.after(0, lambda: self._exibir_imagem_na_thread_principal(None, parent_frame, error=True))

    def _exibir_imagem_na_thread_principal(self, photo, parent_frame, error=False):
        """Exibe a imagem no widget Tkinter na thread principal"""
        if error or not photo:
            imagem_label = ttk.Label(parent_frame, text="❓", font=('Arial', 40))
            imagem_label.pack(pady=10)
        else:
            imagem_label = ttk.Label(parent_frame, image=photo)
            imagem_label.image = photo  # Mantém uma referência
            imagem_label.pack(pady=10)

    def selecionar_para_crossover(self, ficha):
        """Adiciona uma ficha à lista de seleção para crossover"""
        if ficha in self.personagens_selecionados:
            messagebox.showinfo("Crossover", "Este personagem já foi selecionado!")
        else:
            self.personagens_selecionados.append(ficha)
            messagebox.showinfo("Crossover", f"{ficha['nome']} foi adicionado(a) à seleção!")

    def mostrar_selecao_crossover(self):
        """Abre uma janela para selecionar personagens para crossover"""
        dialogo = simpledialog.askstring("Seleção de Fichas", "Digite os IDs das fichas (separados por vírgula) para selecionar para o crossover:", parent=self.root)
        if dialogo:
            try:
                ids_selecionados = [int(x.strip()) for x in dialogo.split(',')]
                self.personagens_selecionados = [f for f in self.fichas_geradas if f['id'] in ids_selecionados]
                messagebox.showinfo("Seleção", f"{len(self.personagens_selecionados)} fichas selecionadas!")
            except ValueError:
                messagebox.showerror("Erro", "IDs inválidos. Por favor, digite números separados por vírgula.")

    def ver_selecionados(self):
        """Exibe os personagens atualmente selecionados"""
        if not self.personagens_selecionados:
            messagebox.showinfo("Seleção Vazia", "Nenhum personagem foi selecionado para o crossover.")
            return

        lista = "\n".join([f"ID {p['id']}: {p['nome']} ({p['universo']})" for p in self.personagens_selecionados])
        messagebox.showinfo("Personagens Selecionados", "Personagens para Crossover:\n\n" + lista)

    def limpar_selecao(self):
        """Limpa a lista de personagens selecionados"""
        self.personagens_selecionados = []
        messagebox.showinfo("Limpar Seleção", "A seleção para crossover foi limpa.")
    
    def gerar_crossover(self):
        """Gera um crossover com base nos personagens selecionados"""
        if len(self.personagens_selecionados) < 2:
            messagebox.showwarning("Aviso", "Selecione no mínimo dois personagens para gerar um crossover.")
            return

        crossover = {
            "id": len(self.crossovers_gerados) + 1,
            "personagens": self.personagens_selecionados,
            "historia": self.gerador_historia.gerar_historia(self.personagens_selecionados),
            "dialogo": self.gerador_historia.gerar_dialogo(self.personagens_selecionados[0], self.personagens_selecionados[1]),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.crossovers_gerados.append(crossover)
        self.exibir_crossover(crossover)
        messagebox.showinfo("Crossover Gerado", "Um novo crossover foi gerado!")

    def exibir_crossover(self, crossover):
        """Exibe um crossover na interface gráfica"""
        crossover_frame = ttk.Frame(self.scrollable_frame, padding="15", style='Crossover.TFrame')
        crossover_frame.pack(fill=tk.X, pady=20)
        
        # Título
        title_label = ttk.Label(crossover_frame, text=f"✨ CROSSOVER #{crossover['id']}", 
                                style='Crossover.TLabel')
        title_label.pack(pady=(0, 10))
        
        # Personagens
        pers_text = "🤝 Personagens Envolvidos:\n"
        for p in crossover["personagens"]:
            pers_text += f"- {p['nome']} ({p['universo']})\n"
        
        pers_label = ttk.Label(crossover_frame, text=pers_text, style='TLabel')
        pers_label.pack(anchor=tk.W)
        
        # Histórias
        historia_label = ttk.Label(crossover_frame, text=crossover['historia'], style='TLabel', wraplength=1000)
        historia_label.pack(fill=tk.X, pady=(10, 0))

        # Diálogo
        dialogo_label = ttk.Label(crossover_frame, text=crossover['dialogo'], style='TLabel', wraplength=1000)
        dialogo_label.pack(fill=tk.X, pady=(10, 0))

    def batalha_crossovers(self):
        """Simula uma batalha entre dois crossovers gerados"""
        if len(self.crossovers_gerados) < 2:
            messagebox.showwarning("Aviso", "Gere no mínimo dois crossovers para simular uma batalha.")
            return

        c1 = random.choice(self.crossovers_gerados)
        c2 = random.choice([c for c in self.crossovers_gerados if c != c1])

        vencedor = random.choice([c1, c2])
        perdedor = c1 if vencedor == c2 else c2

        batalha_info = f"⚔️ **BATALHA DE CROSSOVERS** ⚔️\n\n"
        batalha_info += f"Combate Épico: Crossover #{c1['id']} vs Crossover #{c2['id']}\n\n"
        batalha_info += f"O grupo de {', '.join([p['nome'] for p in vencedor['personagens']])} (Crossover #{vencedor['id']}) se enfrenta "
        batalha_info += f"o grupo de {', '.join([p['nome'] for p in perdedor['personagens']])} (Crossover #{perdedor['id']}).\n\n"
        
        # Determina o vencedor com base em uma lógica simples (por exemplo, mais personagens)
        if len(vencedor['personagens']) > len(perdedor['personagens']):
            vencedor_logica = "tendo uma vantagem numérica"
        else:
            vencedor_logica = "graças a uma estratégia genial"
        
        batalha_info += f"O Crossover vencedor é o #{vencedor['id']}, {vencedor_logica}.\n\n"
        batalha_info += f"👑 **VITÓRIA DO CROSSOVER #{vencedor['id']}** 👑"

        messagebox.showinfo("Resultado da Batalha", batalha_info)

    def salvar_fichas(self):
        """Salva as fichas geradas em um arquivo JSON"""
        if not self.fichas_geradas:
            messagebox.showwarning("Aviso", "Nenhuma ficha para salvar.")
            return

        try:
            with open("fichas_geradas.json", "w", encoding="utf-8") as f:
                json.dump(self.fichas_geradas, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Salvar Fichas", "Fichas salvas com sucesso em 'fichas_geradas.json'!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar fichas: {e}")
            
    def salvar_crossovers(self):
        """Salva os crossovers gerados em um arquivo JSON"""
        if not self.crossovers_gerados:
            messagebox.showwarning("Aviso", "Nenhum crossover para salvar.")
            return

        try:
            with open("crossovers_gerados.json", "w", encoding="utf-8") as f:
                json.dump(self.crossovers_gerados, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Salvar Crossovers", "Crossovers salvos com sucesso em 'crossovers_gerados.json'!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar crossovers: {e}")

    def mostrar_estatisticas(self):
        """Mostra estatísticas sobre as fichas geradas"""
        if not self.fichas_geradas:
            messagebox.showinfo("Estatísticas", "Nenhuma ficha gerada ainda.")
            return
            
        # Contagem por universo
        universos = {}
        for ficha in self.fichas_geradas:
            universo = ficha.get("universo", "desconhecido")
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
            
            messagebox.showinfo("Limpar", "Todas as fichas e crossovers foram limpos.")

if __name__ == "__main__":
    root = tk.Tk()
    app = FichaMultiversoApp(root)
    root.mainloop()