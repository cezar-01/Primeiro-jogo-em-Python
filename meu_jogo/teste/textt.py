import random
import json
import os

ARQUIVO_PERSONAGENS = "personagens.json"

# ----------------- RAÇAS -----------------
class Raca:
    # CORREÇÃO: O nome do método construtor é __init__, com dois underscores.
    def __init__(self, nome, bonus_atributos, movimento, infravisao, alinhamento, habilidades):
        self.nome = nome
        self.bonus_atributos = bonus_atributos
        self.movimento = movimento
        self.infravisao = infravisao
        self.alinhamento = alinhamento
        self.habilidades = habilidades

    def aplicar_bonus(self, atributos):
        for attr, bonus in self.bonus_atributos.items():
            if attr in atributos:
                atributos[attr] += bonus
        return atributos

RAÇAS = {
    "Humano": Raca("Humano", {}, 6, 0, "Variável", ["Adaptabilidade"]),
    "Elfo": Raca("Elfo", {"Destreza": 2, "Inteligência": 1}, 6, 3, "Neutro", ["Visão aguçada", "Resistência a sono mágico"]),
    "Anão": Raca("Anão", {"Constituição": 2, "Força": 1}, 5, 3, "Leal", ["Resistência a venenos", "Habilidade com armas pesadas"]),
    "Halfling": Raca("Halfling", {"Destreza": 2, "Carisma": 1}, 5, 0, "Bom", ["Sorte", "Furtividade"])
}

# ----------------- CLASSES -----------------
class Classe:
    # CORREÇÃO: O nome do método construtor é __init__, com dois underscores.
    def __init__(self, nome, atributos_principais, habilidades):
        self.nome = nome
        self.atributos_principais = atributos_principais
        self.habilidades = habilidades

CLASSES = {
    "Guerreiro": Classe("Guerreiro", ["Força", "Constituição"], ["Ataque físico", "Uso de armas pesadas"]),
    "Ladrão": Classe("Ladrão", ["Destreza"], ["Furtividade", "Abrir fechaduras"]),
    "Mago": Classe("Mago", ["Inteligência"], ["Magias", "Conjuração"])
}

# ----------------- PERSONAGEM -----------------
class Personagem:
    # CORREÇÃO: O nome do método construtor é __init__, com dois underscores.
    def __init__(self, nome, atributos, raca=None, classe=None):
        self.nome = nome
        self.forca = atributos.get("Força", 0)
        self.destreza = atributos.get("Destreza", 0)
        self.constituicao = atributos.get("Constituição", 0)
        self.inteligencia = atributos.get("Inteligência", 0)
        self.sabedoria = atributos.get("Sabedoria", 0)
        self.carisma = atributos.get("Carisma", 0)
        self.raca = raca
        self.classe = classe
        # CORREÇÃO LÓGICA: Removida a chamada automática de bônus daqui para evitar
        # que o bônus seja aplicado duas vezes ao carregar um personagem.

    def aplicar_bonus_raca(self):
        # Apenas aplica o bônus se a raça estiver definida.
        if not self.raca:
            return
            
        attrs = {
            "Força": self.forca,
            "Destreza": self.destreza,
            "Constituição": self.constituicao,
            "Inteligência": self.inteligencia,
            "Sabedoria": self.sabedoria,
            "Carisma": self.carisma
        }
        # A raça calcula e retorna os novos atributos com bônus
        attrs_atualizados = self.raca.aplicar_bonus(attrs)
        
        # Atualiza os atributos do personagem
        self.forca = attrs_atualizados["Força"]
        self.destreza = attrs_atualizados["Destreza"]
        self.constituicao = attrs_atualizados["Constituição"]
        self.inteligencia = attrs_atualizados["Inteligência"]
        self.sabedoria = attrs_atualizados["Sabedoria"]
        self.carisma = attrs_atualizados["Carisma"]

    def mostrar_atributos(self):
        print(f"\n--- Personagem: {self.nome} ---")
        print(f"Raça: {self.raca.nome if self.raca else 'Nenhuma'}")
        print(f"Classe: {self.classe.nome if self.classe else 'Nenhuma'}")
        print(f"Força: {self.forca}")
        print(f"Destreza: {self.destreza}")
        print(f"Constituição: {self.constituicao}")
        print(f"Inteligência: {self.inteligencia}")
        print(f"Sabedoria: {self.sabedoria}")
        print(f"Carisma: {self.carisma}")
        if self.raca:
            print(f"Habilidades da raça: {', '.join(self.raca.habilidades)}")
        if self.classe:
            print(f"Habilidades da classe: {', '.join(self.classe.habilidades)}")
        print("-------------------------------")

    def salvar(self):
        personagens = {}
        if os.path.exists(ARQUIVO_PERSONAGENS):
            # Garante que o arquivo não está vazio para evitar erros de JSON
            if os.path.getsize(ARQUIVO_PERSONAGENS) > 0:
                with open(ARQUIVO_PERSONAGENS, "r") as f:
                    try:
                        personagens = json.load(f)
                    except json.JSONDecodeError:
                        personagens = {} # Arquivo corrompido ou mal formatado

        personagens[self.nome] = {
            "forca": self.forca,
            "destreza": self.destreza,
            "constituicao": self.constituicao,
            "inteligencia": self.inteligencia,
            "sabedoria": self.sabedoria,
            "carisma": self.carisma,
            "raca": self.raca.nome if self.raca else None,
            "classe": self.classe.nome if self.classe else None
        }
        with open(ARQUIVO_PERSONAGENS, "w") as f:
            json.dump(personagens, f, indent=4)
        print(f"\nPersonagem '{self.nome}' salvo com sucesso!")

    @staticmethod
    def carregar(nome):
        if not os.path.exists(ARQUIVO_PERSONAGENS):
            print("\nNenhum personagem salvo ainda!")
            return None
        with open(ARQUIVO_PERSONAGENS, "r") as f:
            personagens = json.load(f)
        dados = personagens.get(nome)
        if not dados:
            print(f"\nPersonagem '{nome}' não encontrado!")
            return None
        raca = RAÇAS.get(dados.get("raca"))
        classe = CLASSES.get(dados.get("classe"))
        atributos = {
            "Força": dados["forca"],
            "Destreza": dados["destreza"],
            "Constituição": dados["constituicao"],
            "Inteligência": dados["inteligencia"],
            "Sabedoria": dados["sabedoria"],
            "Carisma": dados["carisma"]
        }
        # Os atributos carregados do arquivo já incluem o bônus, por isso não o aplicamos de novo.
        personagem = Personagem(nome, atributos, raca, classe)
        print(f"\nPersonagem '{nome}' carregado com sucesso!")
        return personagem

    @staticmethod
    def listar_personagens():
        if not os.path.exists(ARQUIVO_PERSONAGENS) or os.path.getsize(ARQUIVO_PERSONAGENS) == 0:
            print("\nNenhum personagem salvo ainda!")
            return []
        with open(ARQUIVO_PERSONAGENS, "r") as f:
            personagens = json.load(f)
        if not personagens:
            print("\nNenhum personagem salvo ainda!")
            return []
        print("\nPersonagens salvos:")
        for nome in personagens:
            print(f"- {nome}")
        return list(personagens.keys())

# ----------------- DISTRIBUIDOR DE ATRIBUTOS -----------------
class DistribuidorAtributos:
    @staticmethod
    def rolar_3d6():
        return sum(random.randint(1, 6) for _ in range(3))

    @staticmethod
    def rolar_4d6_descarta_menor():
        dados = [random.randint(1, 6) for _ in range(4)]
        dados.remove(min(dados))
        return sum(dados)

    @staticmethod
    def estilo_classico():
        return dict(zip(
            ["Força","Destreza","Constituição","Inteligência","Sabedoria","Carisma"],
            [DistribuidorAtributos.rolar_3d6() for _ in range(6)]
        ))

    @staticmethod
    def estilo_aventureiro():
        valores = sorted([DistribuidorAtributos.rolar_3d6() for _ in range(6)], reverse=True)
        atributos = ["Força","Destreza","Constituição","Inteligência","Sabedoria","Carisma"]
        distribuicao = {}
        
        valores_copia = list(valores)
        atributos_disponiveis = list(atributos)

        for valor in valores_copia:
            while True:
                print(f"\nValores restantes: {valores}")
                print(f"Atributos disponíveis: {atributos_disponiveis}")
                escolha = input(f"Em qual atributo deseja colocar o valor {valor}? ").capitalize()
                
                if escolha in atributos_disponiveis:
                    distribuicao[escolha] = valor
                    valores.remove(valor)
                    atributos_disponiveis.remove(escolha)
                    break
                else:
                    print("Escolha inválida ou atributo já preenchido. Tente novamente.")
        return distribuicao

    @staticmethod
    def estilo_heroico():
        atributos = ["Força","Destreza","Constituição","Inteligência","Sabedoria","Carisma"]
        valores = []
        print("\nRolar 4d6 descartando o menor para cada valor:")
        for i in range(6):
            input(f"\nPressione Enter para rolar os 4 dados para o valor {i+1}...")
            valor = DistribuidorAtributos.rolar_4d6_descarta_menor()
            print(f"Valor obtido: {valor}")
            valores.append(valor)
        
        valores.sort(reverse=True)
        distribuicao = {}
        
        valores_copia = list(valores)
        atributos_disponiveis = list(atributos)
        
        for valor in valores_copia:
            while True:
                print(f"\nValores restantes: {valores}")
                print(f"Atributos disponíveis: {atributos_disponiveis}")
                escolha = input(f"Em qual atributo deseja colocar o valor {valor}? ").capitalize()
                
                if escolha in atributos_disponiveis:
                    distribuicao[escolha] = valor
                    valores.remove(valor)
                    atributos_disponiveis.remove(escolha)
                    break
                else:
                    print("Escolha inválida ou atributo já preenchido. Tente novamente.")
        return distribuicao

# ----------------- FUNÇÕES AUXILIARES -----------------
def selecionar_opcao_com_lista(lista, tipo):
    while True:
        print(f"\nEscolha a {tipo} do personagem:")
        for i, item in enumerate(lista, 1):
            print(f"{i} - {item}")
        try:
            escolha = int(input(f"Digite o número da sua escolha: "))
            if 1 <= escolha <= len(lista):
                return lista[escolha - 1]
            else:
                print("Opção inválida! Por favor, escolha um número da lista.")
        except ValueError:
            print("Entrada inválida! Por favor, digite um número.")

# ----------------- MENU PRINCIPAL -----------------
def main():
    # CORREÇÃO: Removidos espaços extras (indentação) no início de todas as linhas da função.
    print("Bem-vindo ao criador de personagem OldDragon!")
    while True:
        print("\nEscolha uma opção:")
        print("1 - Criar novo personagem")
        print("2 - Listar personagens salvos")
        print("3 - Carregar personagem existente")
        print("4 - Sair")

        try:
            opcao = int(input("Digite sua escolha: "))
        except ValueError:
            print("Opção inválida! Digite um número.")
            continue

        if opcao == 1:
            nome = input("Digite o nome do seu personagem: ")

            raca_nome = selecionar_opcao_com_lista(list(RAÇAS.keys()), "raça")
            raca = RAÇAS[raca_nome]

            classe_nome = selecionar_opcao_com_lista(list(CLASSES.keys()), "classe")
            classe = CLASSES[classe_nome]

            print("\nEscolha o estilo de distribuição de atributos:")
            print("1 - Estilo Clássico (rolar 3d6 em ordem)")
            print("2 - Estilo Aventureiro (rolar 3d6 e distribuir)")
            print("3 - Estilo Heróico (rolar 4d6, tirar o menor e distribuir)")
            try:
                escolha_atributos = int(input("Digite sua escolha: "))
                if escolha_atributos not in [1, 2, 3]:
                    print("Opção inválida! Usando estilo clássico por padrão.")
                    escolha_atributos = 1
            except ValueError:
                print("Opção inválida! Usando estilo clássico por padrão.")
                escolha_atributos = 1

            if escolha_atributos == 1:
                atributos = DistribuidorAtributos.estilo_classico()
            elif escolha_atributos == 2:
                atributos = DistribuidorAtributos.estilo_aventureiro()
            elif escolha_atributos == 3:
                atributos = DistribuidorAtributos.estilo_heroico()
            
            # 1. Cria o personagem com os atributos base
            personagem = Personagem(nome, atributos, raca, classe)
            # 2. Aplica os bônus da raça
            personagem.aplicar_bonus_raca()
            # 3. Mostra e salva o resultado final
            personagem.mostrar_atributos()
            personagem.salvar()

        elif opcao == 2:
            Personagem.listar_personagens()

        elif opcao == 3:
            nomes = Personagem.listar_personagens()
            if not nomes:
                continue
            escolha = input("Digite o nome do personagem que deseja carregar: ")
            if escolha in nomes:
                personagem = Personagem.carregar(escolha)
                if personagem:
                    personagem.mostrar_atributos()
            else:
                print("Nome inválido!")

        elif opcao == 4:
            print("Saindo do criador de personagens. Até mais!")
            break

        else:
            print("Opção inválida! Tente novamente.")

# CORREÇÃO: A verificação de execução do script é com __name__ == "__main__" (dois underscores)
if __name__ == "__main__":
    main()