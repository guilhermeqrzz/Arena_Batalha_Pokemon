import socket
import json

pokemon = {
    "nome": "Charizard",
    "tipo": "Fogo",
    "hp": 150,
    "ataque": "Lança-chamas",
    "dano": 40
}


servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

servidor.bind(('127.0.0.1', 5000))

servidor.listen()

print("Servidor aguardando conexões...")

conexao, endereco = servidor.accept()

print(f"Cliente conectado: {endereco}")

mensagem = json.dumps(pokemon)
mensagem = mensagem + "\n"

mensagem_bytes = mensagem.encode('utf-8')

conexao.sendall(mensagem_bytes)

conexao.close()
servidor.close()