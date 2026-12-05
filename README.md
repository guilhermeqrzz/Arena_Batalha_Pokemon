# Arena de Batalha Pokémon 3v3

## 1. Descrição do projeto

O projeto Arena de Batalha Pokémon 3v3 consiste em um sistema de batalha desenvolvido em Python, utilizando comunicação em rede por meio de sockets TCP e troca de informações no formato JSON.

O sistema permite que um jogador escolha três Pokémon de uma Pokédex com dez opções disponíveis e enfrente uma equipe controlada pelo computador. O servidor é responsável por controlar a partida, processar as ações dos jogadores, calcular os danos e verificar as condições de vitória ou derrota.

## 2. Tecnologias utilizadas

- **Python:** linguagem utilizada no desenvolvimento do sistema.
- **Sockets TCP:** responsáveis pela comunicação entre cliente e servidor.
- **JSON:** formato utilizado para armazenar e transmitir os dados dos Pokémon e das partidas.

## 3. Estrutura dos arquivos

O projeto possui a seguinte organização:

- `servidor.py`: responsável por controlar a batalha, receber as ações do jogador, calcular os danos e gerenciar a partida.
- `cliente.py`: responsável pela interação com o jogador, apresentação da Pokédex e envio das ações ao servidor.
- `pokedex.json`: arquivo que armazena os dados dos dez Pokémon disponíveis, incluindo nome, tipo, HP e ataques.
- `hall_da_fama.json`: arquivo utilizado para registrar os resultados das partidas concluídas.

## 4. Como executar o projeto

Para executar o sistema, é necessário ter o Python instalado no computador.

**Passo 1:** Abra a pasta do projeto no Visual Studio Code.

**Passo 2:** Abra um terminal e execute o servidor:

```bash
python servidor.py
```

**Passo 3:** Informe o endereço IP e a porta que serão utilizados pelo servidor.

**Passo 4:** Abra outro terminal e execute o cliente:

```bash
python cliente.py
```

**Passo 5:** Informe o IP do servidor, a porta e o nome do treinador.

**Passo 6:** Escolha três Pokémon diferentes na Pokédex para formar sua equipe e iniciar a batalha.

Quando cliente e servidor estiverem no mesmo computador, pode ser utilizado o endereço `127.0.0.1` e a porta `5000` em ambos.

## 5. Comunicação entre cliente e servidor

A comunicação acontece por meio do protocolo TCP, utilizando uma conexão entre um cliente e um servidor.

As informações são transmitidas em formato JSON, permitindo que os dados sejam organizados e interpretados pelos dois programas.

O servidor envia a Pokédex ao cliente, que apresenta os Pokémon disponíveis para seleção. Após a escolha da equipe, o cliente envia os nomes dos três Pokémon ao servidor.

Durante a batalha, o cliente envia as ações escolhidas pelo jogador, como atacar, trocar de Pokémon ou utilizar uma poção. O servidor processa essas ações e retorna um resumo da rodada, contendo os acontecimentos da batalha e as informações atualizadas das equipes.

As mensagens JSON são transmitidas como texto codificado em UTF-8, utilizando uma quebra de linha (`\n`) para indicar o final de cada mensagem.

## 6. Regras da batalha

- Cada jogador possui uma equipe formada por três Pokémon diferentes.
- O computador recebe três Pokémon sorteados aleatoriamente entre os disponíveis.
- Cada Pokémon possui HP próprio e quatro ataques com diferentes valores de dano e precisão.
- Os ataques podem acertar ou errar, de acordo com seu percentual de precisão.
- O servidor calcula o dano causado pelos ataques.
- O jogador pode trocar seu Pokémon ativo durante a batalha, consumindo seu turno.
- Quando um Pokémon é derrotado, outro Pokémon vivo deve assumir seu lugar.
- Quando um Pokémon do computador é derrotado, o próximo Pokémon da equipe assume automaticamente, sem realizar um ataque naquele turno.
- A partida termina quando todos os Pokémon de uma das equipes são derrotados.

## 7. Funcionalidades adicionais

Além das funcionalidades principais, o projeto também possui recursos adicionais:

- **Vantagem elemental:** os tipos Fogo, Planta e Água possuem vantagens e desvantagens entre si, alterando o dano causado.
- **Poções de cura:** o jogador pode utilizar até duas poções durante a partida, recuperando até 35 pontos de HP por utilização, sem ultrapassar o HP máximo do Pokémon.
- **Hall da Fama:** os resultados das partidas são armazenados no arquivo `hall_da_fama.json`.

## 8. Integrantes

- [Alysson Luan Almeida Machado]
- [Guilherme Queiroz Carvalho]

