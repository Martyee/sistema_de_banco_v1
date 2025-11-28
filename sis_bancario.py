import os
from datetime import datetime
from abc import ABC, abstractmethod, abstractproperty

# ========== CLASSES ABSTRATAS ==========
class Transacao(ABC):
    @property
    @abstractproperty
    def valor(self):
        pass

    @abstractmethod
    def registrar(self, conta):
        pass

# ========== CLASSES DE DOMÍNIO ==========
class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self.contas.append(conta)

class PessoaFisica(Cliente):
    def __init__(self, nome, data_nascimento, cpf, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.cpf = cpf

class Conta:
    def __init__(self, numero, cliente):
        self._saldo = 0
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = Historico()

    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    @property
    def saldo(self):
        return self._saldo

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico

    def sacar(self, valor):
        saldo = self.saldo
        excedeu_saldo = valor > saldo

        if excedeu_saldo:
            print("\n❌ Saldo insuficiente!")
            return False
        elif valor > 0:
            self._saldo -= valor
            print("\n✅ Saque realizado com sucesso!")
            return True
        else:
            print("\n❌ Valor inválido!")
            return False

    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            print("\n✅ Depósito realizado com sucesso!")
            return True
        else:
            print("\n❌ Valor inválido!")
            return False

class ContaCorrente(Conta):
    def __init__(self, numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self._limite = limite
        self._limite_saques = limite_saques

    @property
    def limite(self):
        return self._limite

    @property
    def limite_saques(self):
        return self._limite_saques

    def sacar(self, valor):
        numero_saques = len(
            [transacao for transacao in self.historico.transacoes 
             if transacao["tipo"] == "Saque"]
        )

        excedeu_limite = valor > self.limite
        excedeu_saques = numero_saques >= self.limite_saques

        if excedeu_limite:
            print("❌ Valor do saque excede o limite!")
            return False
        elif excedeu_saques:
            print("❌ Número máximo de saques excedido!")
            return False
        else:
            return super().sacar(valor)

    def __str__(self):
        return f"""\
            Agência:\t{self.agencia}
            C/C:\t\t{self.numero}
            Titular:\t{self.cliente.nome}
        """

class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar_transacao(self, transacao):
        self._transacoes.append(
            {
                "tipo": transacao.__class__.__name__,
                "valor": transacao.valor,
                "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
            }
        )

# ========== TRANSAÇÕES CONCRETAS ==========
class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        sucesso_transacao = conta.sacar(self.valor)
        if sucesso_transacao:
            conta.historico.adicionar_transacao(self)
        return sucesso_transacao

class Deposito(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        sucesso_transacao = conta.depositar(self.valor)
        if sucesso_transacao:
            conta.historico.adicionar_transacao(self)
        return sucesso_transacao

# ========== SISTEMA BANCÁRIO ==========
class SistemaBancario:
    def __init__(self):
        self.clientes = {}
        self.contas = []
        self.menu = """
╔══════════════════════════════════════════════════════╗
║                    SISTEMA BANCÁRIO                  ║
╠══════════════════════════════════════════════════════╣
║  [D] - Depósito                                      ║
║  [S] - Saque                                         ║
║  [E] - Extrato                                       ║
║  [V] - Verificar Saldo                               ║
║  [NC] - Nova Conta                                   ║
║  [NU] - Novo Usuario                                 ║
║  [LC] - Listar Contas                                ║
║  [F] - Finalizar                                     ║
╚══════════════════════════════════════════════════════╝

Digite sua opção: """
        
        self.MENSAGENS = {
            "erro_valor": "❌ Valor deve ser maior que zero!",
            "erro_saldo": "❌ Saldo insuficiente para realizar saques!",
            "erro_opcao": "❌ Opção inválida, tente novamente",
            "sucesso_deposito": "✅ Depósito realizado com sucesso!",
            "sucesso_saque": "✅ Saque realizado com sucesso!",
            "erro_limite_saque": "❌ Valor excede o limite de R$ 500,00 por saque!",
            "erro_limite_diario": "❌ Limite de saques diários atingido!",
            "extrato_vazio": "📭 Seu extrato se encontra vazio!",
        }

    def formatar_moeda(self, valor):
        return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def limpar_tela(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def criar_usuario(self):
        self.limpar_tela()
        print("👤 CADASTRO DE USUÁRIO 👤\n")
        
        cpf = input("Informe o CPF (somente números): ").strip()
        if cpf in self.clientes:
            print("❌ Usuário já cadastrado!")
            input("\nPressione ENTER para continuar...")
            return

        nome = input("Informe seu nome completo: ")
        data_nascimento = input("Informe sua data de nascimento (dd-mm-aaaa): ")
        endereco = input("Informe seu endereço (logradouro, nro - bairro - cidade/UF): ")

        cliente = PessoaFisica(nome, data_nascimento, cpf, endereco)
        self.clientes[cpf] = cliente
        
        print(f"✅ {cliente.nome}, seu usuário foi cadastrado com sucesso!")
        input("\nPressione ENTER para continuar...")

    def criar_conta(self):
        self.limpar_tela()
        print("🏦 CRIAÇÃO DE CONTA 🏦\n")
        
        cpf = input("Informe o CPF do usuário: ").strip()
        cliente = self.clientes.get(cpf)
        
        if not cliente:
            print("❌ Usuário não encontrado! Cadastre o usuário primeiro.")
            input("\nPressione ENTER para continuar...")
            return

        numero_conta = len(self.contas) + 1
        conta = ContaCorrente.nova_conta(cliente, numero_conta)
        self.contas.append(conta)
        cliente.adicionar_conta(conta)
        
        print(f"✅ Conta criada com sucesso!")
        print(f"📋 Número da conta: {numero_conta}")
        print(f"👤 Titular: {cliente.nome}")
        input("\nPressione ENTER para continuar...")

    def listar_contas(self):
        self.limpar_tela()
        print("📋 CONTAS CADASTRADAS 📋\n")
        
        if not self.contas:
            print("📭 Nenhuma conta cadastrada até o momento!")
        else:
            for i, conta in enumerate(self.contas, 1):
                print(f"CONTA {i}:")
                print(f" 👤 Usuário: {conta.cliente.nome}")
                print(f" 🏦 Agência: {conta.agencia}")
                print(f" 🔢 Número: {conta.numero}")
                print(f" 💰 Saldo: {self.formatar_moeda(conta.saldo)}")
                print("-" * 40)
        
        input("\nPressione ENTER para continuar...")

    def depositar(self):
        self.limpar_tela()
        print("💰 DEPÓSITO 💰\n")
        
        try:
            numero_conta = int(input("Informe o número da conta: ")) - 1
            if numero_conta < 0 or numero_conta >= len(self.contas):
                print("❌ Conta não encontrada!")
                input("\nPressione ENTER para continuar...")
                return

            conta = self.contas[numero_conta]
            valor = float(input("Informe o valor do depósito: R$ "))
            
            transacao = Deposito(valor)
            cliente = conta.cliente
            cliente.realizar_transacao(conta, transacao)
            
        except (ValueError, IndexError):
            print("❌ Entrada inválida!")
        
        input("\nPressione ENTER para continuar...")

    def sacar(self):
        self.limpar_tela()
        print("💸 SAQUE 💸\n")
        
        try:
            numero_conta = int(input("Informe o número da conta: ")) - 1
            if numero_conta < 0 or numero_conta >= len(self.contas):
                print("❌ Conta não encontrada!")
                input("\nPressione ENTER para continuar...")
                return

            conta = self.contas[numero_conta]
            valor = float(input("Informe o valor do saque: R$ "))
            
            transacao = Saque(valor)
            cliente = conta.cliente
            cliente.realizar_transacao(conta, transacao)
            
        except (ValueError, IndexError):
            print("❌ Entrada inválida!")
        
        input("\nPressione ENTER para continuar...")

    def exibir_extrato(self):
        self.limpar_tela()
        print("📋 EXTRATO 📋\n")
        
        try:
            numero_conta = int(input("Informe o número da conta: ")) - 1
            if numero_conta < 0 or numero_conta >= len(self.contas):
                print("❌ Conta não encontrada!")
                input("\nPressione ENTER para continuar...")
                return

            conta = self.contas[numero_conta]
            
            print(f"👤 Titular: {conta.cliente.nome}")
            print(f"🏦 Agência: {conta.agencia}")
            print(f"🔢 Conta: {conta.numero}")
            print(f"💰 Saldo: {self.formatar_moeda(conta.saldo)}")
            print("\n📊 TRANSAÇÕES:")
            print("=" * 50)
            
            if not conta.historico.transacoes:
                print("📭 Nenhuma transação realizada")
            else:
                for transacao in conta.historico.transacoes:
                    tipo = "📥 Depósito" if transacao["tipo"] == "Deposito" else "📤 Saque"
                    valor = self.formatar_moeda(transacao["valor"])
                    print(f"{tipo} - {valor} - {transacao['data']}")
            
        except (ValueError, IndexError):
            print("❌ Entrada inválida!")
        
        input("\nPressione ENTER para continuar...")

    def verificar_saldo(self):
        self.limpar_tela()
        print("💳 SALDO 💳\n")
        
        try:
            numero_conta = int(input("Informe o número da conta: ")) - 1
            if numero_conta < 0 or numero_conta >= len(self.contas):
                print("❌ Conta não encontrada!")
                input("\nPressione ENTER para continuar...")
                return

            conta = self.contas[numero_conta]
            
            print(f"👤 Titular: {conta.cliente.nome}")
            print(f"💰 Saldo atual: {self.formatar_moeda(conta.saldo)}")
            
            # Contar saques realizados
            saques_realizados = len(
                [t for t in conta.historico.transacoes if t["tipo"] == "Saque"]
            )
            print(f"📊 Saques realizados hoje: {saques_realizados}/{conta.limite_saques}")
            print(f"💸 Limite por saque: {self.formatar_moeda(conta.limite)}")
            
        except (ValueError, IndexError):
            print("❌ Entrada inválida!")
        
        input("\nPressione ENTER para continuar...")

    def executar(self):
        loop = True
        
        while loop:
            self.limpar_tela()
            opcao = input(self.menu).upper()

            if opcao == "F":
                loop = False
            elif opcao == "NU":
                self.criar_usuario()
            elif opcao == "NC":
                self.criar_conta()
            elif opcao == "LC":
                self.listar_contas()
            elif opcao == "D":
                self.depositar()
            elif opcao == "S":
                self.sacar()
            elif opcao == "E":
                self.exibir_extrato()
            elif opcao == "V":
                self.verificar_saldo()
            else:
                print("\n❌ Opção inválida!")
                input("Pressione ENTER para continuar...")

        self.limpar_tela()
        print("👋 Obrigado por usar nosso sistema bancário!")
        print("🚀 Até a próxima!")

# ========== EXECUÇÃO DO PROGRAMA ==========
if __name__ == "__main__":
    sistema = SistemaBancario()
    sistema.executar()