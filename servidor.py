import socket
import json
import random


def enviar_json(conexao, dados):
    mensagem = json.dumps(dados, ensure_ascii=False) + "\n"
    conexao.sendall(mensagem.encode("utf-8"))


def receber_json(conexao):
    dados = b""

    while b"\n" not in dados:
        parte = conexao.recv(4096)

        if not parte:
            return None

        dados += parte

    mensagem = dados.decode("utf-8").strip()
    return json.loads(mensagem)


def contar_vivos(equipe):
    quantidade = 0

    for pokemon in equipe:
        if pokemon["hp_atual"] > 0:
            quantidade += 1

    return quantidade


def proximo_vivo(equipe, indice_atual):
    for i in range(len(equipe)):
        if equipe[i]["hp_atual"] > 0:
            return i

    return indice_atual


def calcular_dano(ataque, atacante, defensor):
    dano = ataque["dano"]

    tipo_atacante = atacante["tipo"].lower()
    tipo_defensor = defensor["tipo"].lower()

    tipo_atacante = tipo_atacante.replace("á", "a")
    tipo_defensor = tipo_defensor.replace("á", "a")

    multiplicador = 1

    if tipo_atacante == "fogo" and tipo_defensor == "planta":
        multiplicador = 1.5

    elif tipo_atacante == "fogo" and tipo_defensor == "agua":
        multiplicador = 0.5

    elif tipo_atacante == "planta" and tipo_defensor == "agua":
        multiplicador = 1.5

    elif tipo_atacante == "planta" and tipo_defensor == "fogo":
        multiplicador = 0.5

    elif tipo_atacante == "agua" and tipo_defensor == "fogo":
        multiplicador = 1.5

    elif tipo_atacante == "agua" and tipo_defensor == "planta":
        multiplicador = 0.5

    dano = int(dano * multiplicador)

    return dano, multiplicador


def salvar_hall_da_fama(vencedor, treinador, equipe, turnos):
    try:
        with open("hall_da_fama.json", "r", encoding="utf-8") as arquivo:
            historico = json.load(arquivo)

    except FileNotFoundError:
        historico = []

    partida = {
        "vencedor": vencedor,
        "treinador": treinador,
        "equipe_vencedora": [],
        "turnos": turnos
    }

    for pokemon in equipe:
        partida["equipe_vencedora"].append(pokemon["nome"])

    historico.append(partida)

    with open("hall_da_fama.json", "w", encoding="utf-8") as arquivo:
        json.dump(historico, arquivo, indent=4, ensure_ascii=False)


while True:
    ip = input("IP para hospedar (127.0.0.1 ou 0.0.0.0): ")

    if ip == "":
        ip = "127.0.0.1"

    try:
        socket.inet_aton(ip)
        break
    except OSError:
        print("IP Inválido. Tente Novamente.")

while True:
    porta = input("Porta do servidor (padrão 8080): ")

    if porta == "":
        porta = 8080
        break

    try:
        porta = int(porta)
        if porta >= 1 and porta <= 65535:
            break
        else:
            print("A porta deve estar entre 1 e 65535.")

    except ValueError:
        print("Digite apenas números para a porta.")


with open("pokedex.json", "r", encoding="utf-8") as arquivo:
    pokedex = json.load(arquivo)


servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    servidor.bind((ip, porta))
    servidor.listen()

    print("\nServidor aguardando conexão...")

except OSError as erro:
    print("Não foi possível iniciar o servidor.")
    print("Verifique o IP e se a porta estar disponível.")
    print(f"Detalhes: {erro}")

    servidor.close()
    exit()

conexao, endereco = servidor.accept()

print(f"Cliente conectado: {endereco}")


enviar_json(conexao, {
    "tipo": "pokedex",
    "pokemon": pokedex
})

print("Pokédex enviada ao cliente!")


dados_jogador = receber_json(conexao)

if dados_jogador is None:
    print("Cliente desconectado.")
    conexao.close()
    servidor.close()
    exit()

treinador = dados_jogador["treinador"]
nomes_equipe = dados_jogador["equipe"]


equipe_valida = True

if len(nomes_equipe) != 3:
    equipe_valida = False

if len(set(nomes_equipe)) != 3:
    equipe_valida = False

for nome in nomes_equipe:
    encontrado = False

    for pokemon in pokedex:
        if pokemon["nome"] == nome:
            encontrado = True

    if not encontrado:
        equipe_valida = False


if not equipe_valida:
    enviar_json(conexao, {
        "tipo": "erro",
        "mensagem": "Equipe inválida."
    })

    conexao.close()
    servidor.close()
    exit()


equipe_jogador = []

for nome in nomes_equipe:
    for pokemon in pokedex:
        if pokemon["nome"] == nome:
            novo_pokemon = pokemon.copy()
            novo_pokemon["hp_atual"] = pokemon["hp"]
            equipe_jogador.append(novo_pokemon)


disponiveis = []

for pokemon in pokedex:
    if pokemon["nome"] not in nomes_equipe:
        disponiveis.append(pokemon)

sorteados = random.sample(disponiveis, 3)

equipe_cpu = []

for pokemon in sorteados:
    novo_pokemon = pokemon.copy()
    novo_pokemon["hp_atual"] = pokemon["hp"]
    equipe_cpu.append(novo_pokemon)


print("\nTreinador:", treinador)
print("Equipe do jogador:", nomes_equipe)

nomes_cpu = []

for pokemon in equipe_cpu:
    nomes_cpu.append(pokemon["nome"])

print("Equipe do computador:", nomes_cpu)


indice_jogador = 0
indice_cpu = 0

pocoes_usadas = 0

turnos = 0


while True:

    turnos += 1


    enviar_json(conexao, {
        "tipo": "sua_vez",
        "rodada": turnos,
        "equipe_jogador": equipe_jogador,
        "equipe_cpu": equipe_cpu,
        "indice_jogador": indice_jogador,
        "indice_cpu": indice_cpu,
        "pocoes_usadas": pocoes_usadas
    })

    acao = receber_json(conexao)

    if acao is None:
        print("Cliente desconectado.")
        break

    log = []
    cpu_foi_derrotado = False

    pokemon_jogador = equipe_jogador[indice_jogador]
    pokemon_cpu = equipe_cpu[indice_cpu]

    if acao["acao"] == "atacar":

        numero_ataque = acao["ataque"]

        if numero_ataque < 0 or numero_ataque > 3:
            log.append("Ataque inválido.")
            enviar_json(conexao, {
                "tipo": "erro",
                "mensagem": "Ataque inválido."
            })
            break

        ataque = pokemon_jogador["ataques"][numero_ataque]

        sorteio = random.randint(1, 100)

        if sorteio <= ataque["precisao"]:

            dano, multiplicador = calcular_dano(
                ataque, pokemon_jogador, pokemon_cpu
            )

            pokemon_cpu["hp_atual"] -= dano

            if pokemon_cpu["hp_atual"] < 0:
                pokemon_cpu["hp_atual"] = 0

            log.append(f"{pokemon_jogador['nome']} usou {ataque['nome']} e causou {dano} de dano!")

            if multiplicador == 1.5:
                log.append("Foi super efetivo!")

            elif multiplicador == 0.5:
                log.append("Não foi muito efetivo...")

        else:
            log.append(f"{pokemon_jogador['nome']} errou o ataque!")

        if pokemon_cpu["hp_atual"] == 0:

            log.append(f"{pokemon_cpu['nome']} foi derrotado!")

            vivos = contar_vivos(equipe_cpu)

            if vivos > 0:
                indice_cpu = proximo_vivo(
                    equipe_cpu, indice_cpu
                )

                log.append(f"O computador enviou {equipe_cpu[indice_cpu]['nome']}!")

            cpu_foi_derrotado = True


    elif acao["acao"] == "trocar":

        nome_escolhido = acao["nome"]
        encontrado = False

        for i in range(len(equipe_jogador)):

            if equipe_jogador[i]["nome"] == nome_escolhido:
                if equipe_jogador[i]["hp_atual"] > 0:
                    if i != indice_jogador:
                        indice_jogador = i
                        encontrado = True

        if encontrado:
            log.append(f"O jogador trocou para {equipe_jogador[indice_jogador]['nome']}!")
        else:
            enviar_json(conexao, {
                "tipo": "erro",
                "mensagem": "Troca inválida."
            })
            break


    elif acao["acao"] == "pocao":

        pokemon_jogador = equipe_jogador[indice_jogador]

        if pocoes_usadas >= 2:
            enviar_json(conexao, {
                "tipo": "erro",
                "mensagem": "Você já utilizou suas duas poções."
            })
            break

        if pokemon_jogador["hp_atual"] == pokemon_jogador["hp"]:
            enviar_json(conexao, {
                "tipo": "erro",
                "mensagem": "O Pokémon já está com HP máximo."
            })
            break

        pokemon_jogador["hp_atual"] += 35

        if pokemon_jogador["hp_atual"] > pokemon_jogador["hp"]:
            pokemon_jogador["hp_atual"] = pokemon_jogador["hp"]

        pocoes_usadas += 1

        log.append(f"{pokemon_jogador['nome']} recuperou HP usando uma poção!")


    else:
        enviar_json(conexao, {
            "tipo": "erro",
            "mensagem": "Ação inválida."
        })
        break


    if not cpu_foi_derrotado and contar_vivos(equipe_jogador) > 0:

        pokemon_cpu = equipe_cpu[indice_cpu]
        pokemon_jogador = equipe_jogador[indice_jogador]

        ataque_cpu = random.choice(pokemon_cpu["ataques"])

        sorteio = random.randint(1, 100)

        if sorteio <= ataque_cpu["precisao"]:

            dano, multiplicador = calcular_dano(
                ataque_cpu, pokemon_cpu, pokemon_jogador
            )

            pokemon_jogador["hp_atual"] -= dano

            if pokemon_jogador["hp_atual"] < 0:
                pokemon_jogador["hp_atual"] = 0

            log.append(f"{pokemon_cpu['nome']} usou {ataque_cpu['nome']} e causou {dano} de dano!")

            if multiplicador == 1.5:
                log.append("O ataque foi super efetivo!")

            elif multiplicador == 0.5:
                log.append("O ataque não foi muito efetivo...")

        else:
            log.append(f"{pokemon_cpu['nome']} errou o ataque!")

        if pokemon_jogador["hp_atual"] == 0:

            log.append(f"{pokemon_jogador['nome']} foi derrotado!")


    vivos_jogador = contar_vivos(equipe_jogador)
    vivos_cpu = contar_vivos(equipe_cpu)

    troca_obrigatoria = False
    fim = ""

    if vivos_cpu == 0:
        fim = "VITORIA"

    elif vivos_jogador == 0:
        fim = "DERROTA"

    elif equipe_jogador[indice_jogador]["hp_atual"] == 0:
        troca_obrigatoria = True


    enviar_json(conexao, {
        "tipo": "resumo",
        "rodada": turnos,
        "log": log,
        "equipe_jogador": equipe_jogador,
        "equipe_cpu": equipe_cpu,
        "indice_jogador": indice_jogador,
        "indice_cpu": indice_cpu,
        "vivos_jogador": vivos_jogador,
        "vivos_cpu": vivos_cpu,
        "troca_obrigatoria": troca_obrigatoria,
        "fim": fim,
        "pocoes_usadas": pocoes_usadas
    })


    if fim != "":

        if fim == "VITORIA":
            salvar_hall_da_fama(
                treinador, treinador, equipe_jogador, turnos
            )

        else:
            salvar_hall_da_fama(
                "Computador", treinador, equipe_cpu, turnos
            )

        print(f"\nBatalha finalizada: {fim}")
        break


    resposta = receber_json(conexao)

    if resposta is None:
        break

    if troca_obrigatoria:

        nome_escolhido = resposta["nome"]
        encontrado = False

        for i in range(len(equipe_jogador)):

            if equipe_jogador[i]["nome"] == nome_escolhido:
                if equipe_jogador[i]["hp_atual"] > 0:
                    indice_jogador = i
                    encontrado = True

        if not encontrado:
            print("Troca obrigatória inválida.")
            break

    else:
        if resposta["acao"] != "continuar":
            break


print("\nConexão encerrada.")

conexao.close()
servidor.close()