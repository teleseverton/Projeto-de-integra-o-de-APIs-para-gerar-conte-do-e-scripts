import random
import json
from datetime import datetime
from .combinacoes import COMBINACOES_ESPECIAIS, HABILIDADES_UNIVERSO, ELEMENTOS
from .historia_generator import GeradorHistoria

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
                habilidades.extend(random.sample(habilidades_universo, 2))
        
        # Adiciona algumas habilidades especiais de crossover
        habilidades_crossover = [
            "Teleporte Dimensional",
            "Visão Multiversal",
            "Manipulação de Realidade",
            "Barreira Interdimensional",
            "Comunicação Universal"
        ]
        
        habilidades.extend(random.sample(habilidades_crossover, 2))
        return list(set(habilidades))[:6]  # Limita a 6 habilidades únicas
    
    def _gerar_habilidades_aleatorias(self, quantidade):
        """Gera habilidades aleatórias baseadas na quantidade de personagens"""
        return random.sample([
            "Explosão Dimensional", "Campo de Força Multiversal", 
            "Teletransporte entre Realidades", "Manipulação Temporal",
            "Cura Interdimensional", "Visão de Possibilidades"
        ], min(quantidade, 3))
    
    def _obter_imagem_combinacao(self, universos):
        """Obtém emoji representativo para a combinação"""
        emojis = {
            "star_wars": "⭐",
            "pokemon": "🎮", 
            "dnd": "⚔️",
            "game_of_thrones": "🛡️"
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
        
        os.makedirs("crossovers", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"crossovers/crossovers_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.crossovers_gerados, f, ensure_ascii=False, indent=2)
        
        return filename

# Instância global do motor de crossover
motor_crossover = MotorCrossover()