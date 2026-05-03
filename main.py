from fastapi import FastAPI
import requests
import sqlite3
import os
import json

app = FastAPI()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

conn = sqlite3.connect("memoria.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS memoria (
    id INTEGER PRIMARY KEY,
    chave TEXT,
    valor TEXT
)
""")
conn.commit()


def salvar_memoria(chave, valor):
    cursor.execute("INSERT INTO memoria (chave, valor) VALUES (?, ?)", (chave, valor))
    conn.commit()


def buscar_memorias():
    cursor.execute("SELECT chave, valor FROM memoria")
    return cursor.fetchall()


def perguntar_ia(comando, memorias):
    contexto = "\n".join([f"{k}: {v}" for k, v in memorias])

    prompt = f"""
Responda SOMENTE em JSON no formato:
{{"acao":"...","alvo":"..."}}

Memórias:
{contexto}

Exemplos:
- abra o navegador → {{"acao":"abrir","alvo":"firefox"}}
- abra vscode → {{"acao":"abrir","alvo":"code"}}
- abra youtube → {{"acao":"abrir","alvo":"youtube"}}
- salve que meu projeto fica em /home/alex → {{"acao":"salvar","alvo":"projeto:/home/alex"}}

Comando:
{comando}
"""

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    body = {
        "model": "llama3-70b-8192",
        "messages": [{"role": "user", "content": prompt}]
    }

    r = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers=headers,
        json=body
    )

    return r.json()["choices"][0]["message"]["content"]


@app.post("/jarvis")
async def jarvis(data: dict):
    comando = data.get("command")

    memorias = buscar_memorias()
    resposta = perguntar_ia(comando, memorias)

    try:
        resposta_json = json.loads(resposta)
    except:
        resposta_json = {"acao": "responder", "alvo": resposta}

    if resposta_json["acao"] == "salvar":
        chave, valor = resposta_json["alvo"].split(":")
        salvar_memoria(chave, valor)

    return resposta_json