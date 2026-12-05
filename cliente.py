import socket
import json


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


def mostrar_equipe(equipe, indice_ativo):
    for i in range(len(equipe)):

        pokemon = equipe[i]

        if pokemon["hp_atual"] > 0:
            situacao = "VIVO"
        else:
            situacao = "DERROTADO"

        if i == indice_ativo:
            situacao += " - ATIVO"

        print(
            str(i + 1) + ". " +
            pokemon["nome"] +
            " | HP: " + str(pokemon["hp_atual"]) +
            "/" + str(pokemon["hp"]) +
            " | " + situacao
        )


ip = input("IP do servidor: ")

porta = input("Porta do servidor: ")
porta = int(porta)

treinador = input("Nome do treinador: ")


cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

cliente.connect((ip, porta))

print("\nConectado ao servidor!")


dados = receber_json(cliente)

if dados is None or dados["tipo"] != "pokedex":
    print("Não foi possível receber a Pokédex.")
    cliente.close()
    exit()

pokedex = dados["pokemon"]


print("\n---------- POKÉDEX ----------")

for i in range(len(pokedex)):

    pokemon = pokedex[i]

    print(
        str(i + 1) + ". " +
        pokemon["nome"] +
        " | Tipo: " + pokemon["tipo"] +
        " | HP: " + str(pokemon["hp"])
    )


equipe_escolhida = []

print("\nEscolha três Pokémon diferentes para sua equipe.")

while len(equipe_escolhida) < 3:

    print(f"\nPokémon escolhidos: {equipe_escolhida}")

    escolha = input(
        "Digite o número do Pokémon " +
        str(len(equipe_escolhida) + 1) + ": "
    )

    try:
        numero = int(escolha)

        if numero < 1 or numero > len(pokedex):
            print("Número inválido.")

        else:
            pokemon_escolhido = pokedex[numero - 1]["nome"]

            if pokemon_escolhido in equipe_escolhida:
                print("Você já escolheu esse Pokémon.")

            else:
                equipe_escolhida.append(pokemon_escolhido)
                print(pokemon_escolhido, "adicionado à equipe!")

    except ValueError:
        print("Digite um número válido.")


enviar_json(cliente, {
    "treinador": treinador,
    "equipe": equipe_escolhida
})

print("\nEquipe enviada ao servidor!")
print("Aguardando o início da batalha...")


while True:

    dados = receber_json(cliente)

    if dados is None:
        print("Conexão encerrada pelo servidor.")
        break


    if dados["tipo"] == "erro":

        print("\nERRO:", dados["mensagem"])
        break


    elif dados["tipo"] == "sua_vez":

        equipe_jogador = dados["equipe_jogador"]
        equipe_cpu = dados["equipe_cpu"]

        indice_jogador = dados["indice_jogador"]
        indice_cpu = dados["indice_cpu"]

        pocoes_usadas = dados["pocoes_usadas"]

        pokemon_jogador = equipe_jogador[indice_jogador]
        pokemon_cpu = equipe_cpu[indice_cpu]


        print("\n")
        print("------------------------------------")
        print(f"           RODADA {dados["rodada"]}")
        print("------------------------------------")

        print(f"\nTREINADOR: {treinador}")

        print("\nSUA EQUIPE:")
        mostrar_equipe(equipe_jogador, indice_jogador)

        print("\nEQUIPE DO COMPUTADOR:")
        mostrar_equipe(equipe_cpu, indice_cpu)


        print("\n---------- BATALHA ----------")

        print(
            "\nSeu Pokémon: " +
            pokemon_jogador["nome"] +
            " | HP: " +
            str(pokemon_jogador["hp_atual"]) +
            "/" + str(pokemon_jogador["hp"])
        )

        print(
            "\nPokémon adversário: " +
            pokemon_cpu["nome"] +
            " | HP: " +
            str(pokemon_cpu["hp_atual"]) +
            "/" + str(pokemon_cpu["hp"])
        )


        print("\nATAQUES DISPONÍVEIS:")

        for i in range(len(pokemon_jogador["ataques"])):

            ataque = pokemon_jogador["ataques"][i]

            print(
                str(i + 1) + ". " +
                ataque["nome"] +
                " | Dano: " + str(ataque["dano"]) +
                " | Precisão: " + str(ataque["precisao"]) + "%"
            )


        print("\n5. Trocar Pokémon")

        if pocoes_usadas < 2:
            if pokemon_jogador["hp_atual"] < pokemon_jogador["hp"]:
                print("6. Usar poção (+35 HP)")
            else:
                print("6. Poção indisponível: HP máximo.")

        else:
            print("6. Poções esgotadas.")


        while True:

            escolha = input("\nEscolha sua ação: ")

            try:
                numero = int(escolha)

                if numero >= 1 and numero <= 4:

                    enviar_json(cliente, {
                        "acao": "atacar",
                        "ataque": numero - 1
                    })

                    break


                elif numero == 5:

                    print("\nEscolha um Pokémon para trocar:")

                    for i in range(len(equipe_jogador)):

                        pokemon = equipe_jogador[i]

                        if pokemon["hp_atual"] > 0:
                            if i != indice_jogador:

                                print(
                                    str(i + 1) + ". " +
                                    pokemon["nome"] +
                                    " | HP: " +
                                    str(pokemon["hp_atual"])
                                )


                    while True:

                        troca = input("Número do Pokémon: ")

                        try:
                            numero_troca = int(troca)

                            if numero_troca < 1 or numero_troca > 3:
                                print("Número inválido.")

                            else:
                                pokemon_troca = equipe_jogador[numero_troca - 1]

                                if pokemon_troca["hp_atual"] <= 0:
                                    print("Esse Pokémon está derrotado.")

                                elif numero_troca - 1 == indice_jogador:
                                    print("Esse Pokémon já está em batalha.")

                                else:
                                    enviar_json(cliente, {
                                        "acao": "trocar",
                                        "nome": pokemon_troca["nome"]
                                    })

                                    break

                        except ValueError:
                            print("Digite um número válido.")

                    break


                elif numero == 6:

                    if pocoes_usadas >= 2:
                        print("Você já utilizou suas duas poções.")

                    elif pokemon_jogador["hp_atual"] == pokemon_jogador["hp"]:
                        print("Seu Pokémon já está com HP máximo.")

                    else:
                        enviar_json(cliente, {
                            "acao": "pocao"
                        })

                        break


                else:
                    print("Escolha uma opção entre 1 e 6.")

            except ValueError:
                print("Digite um número válido.")


    elif dados["tipo"] == "resumo":

        print("\n---------- RESULTADO DA RODADA ----------")

        for mensagem in dados["log"]:
            print(mensagem)


        print("\nSUA EQUIPE:")
        mostrar_equipe(
            dados["equipe_jogador"],
            dados["indice_jogador"]
        )

        print("\nEQUIPE DO COMPUTADOR:")
        mostrar_equipe(
            dados["equipe_cpu"],
            dados["indice_cpu"]
        )


        print("\nPokémon vivos:")
        print(f"Jogador: {dados["vivos_jogador"]}")
        print(f"Computador: {dados["vivos_cpu"]}")

        print(
            "Poções utilizadas: " +
            str(dados["pocoes_usadas"]) + "/2"
        )


        if dados["fim"] == "VITORIA":

            print("\n------------------------------------")
            print("             [VITORIA]")
            print("--------------------------------------")
            print(f"Parabéns, {treinador}!")
            print("Você venceu a batalha!")

            break


        elif dados["fim"] == "DERROTA":

            print("\n====================================")
            print("             [DERROTA]")
            print("====================================")
            print("Sua equipe foi derrotada.")

            break


        if dados["troca_obrigatoria"]:

            print("\nSeu Pokémon foi derrotado!")
            print("Você precisa escolher outro Pokémon.")

            equipe_jogador = dados["equipe_jogador"]

            while True:

                print("\nPokémon disponíveis:")

                for i in range(len(equipe_jogador)):

                    pokemon = equipe_jogador[i]

                    if pokemon["hp_atual"] > 0:

                        print(
                            str(i + 1) + ". " +
                            pokemon["nome"] +
                            " | HP: " +
                            str(pokemon["hp_atual"])
                        )


                escolha = input("Escolha seu novo Pokémon: ")

                try:
                    numero = int(escolha)

                    if numero < 1 or numero > 3:
                        print("Número inválido.")

                    else:
                        pokemon_escolhido = equipe_jogador[numero - 1]

                        if pokemon_escolhido["hp_atual"] <= 0:
                            print("Esse Pokémon está derrotado.")

                        else:
                            enviar_json(cliente, {
                                "acao": "trocar_obrigatorio",
                                "nome": pokemon_escolhido["nome"]
                            })

                            break

                except ValueError:
                    print("Digite um número válido.")


        else:

            enviar_json(cliente, {
                "acao": "continuar"
            })


print("\nBatalha encerrada.")

cliente.close()