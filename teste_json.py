import json

pokemon = {
    "nome": "Charizard",
    "tipo": "Fogo",
    "hp": 150,
    "ataque": "Lança-chamas",
    "dano": 40
}

pokemon_json = json.dumps(pokemon)

print(pokemon_json)

pokemon_recuperado = json.loads(pokemon_json)
print(pokemon_recuperado["nome"])