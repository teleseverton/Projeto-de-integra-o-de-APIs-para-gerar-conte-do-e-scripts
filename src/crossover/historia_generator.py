import random
from datetime import datetime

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