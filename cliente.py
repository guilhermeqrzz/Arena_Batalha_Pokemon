import socket
import json

cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

cliente.connect(('127.0.0.1', 5000))

dados_recebidos = b""

while True:
    parte = cliente.recv(1024)

    if not parte:
        break

    dados_recebidos += parte
    
    if dados_recebidos.find(b"\n") != -1:
        break

mensagem = dados_recebidos.decode('utf-8')
mensagem = mensagem.strip()
mensagem_final = json.loads(mensagem)

print(mensagem_final)

cliente.close()