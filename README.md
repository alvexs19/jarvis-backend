# Jarvis Backend

Uma base pequena e extensível para um assistente pessoal: API HTTP com FastAPI,
memória persistida em SQLite e integração opcional com a API da Groq. O projeto
não executa programas nem comandos do sistema; ações como abrir um aplicativo
são retornadas como intenções para uma futura camada de execução controlada.

## Requisitos

- Python 3.10 ou superior
- Uma chave da Groq somente para respostas de IA; o modo local não precisa de
  conta nem de serviço externo

## Instalação no Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

Inicie o servidor local:

```powershell
$env:JARVIS_DATABASE_PATH = ".\data\memoria.db"
uvicorn main:app --reload --host 127.0.0.1
```

Para habilitar respostas da Groq, configure a chave no ambiente antes de iniciar:

```powershell
$env:GROQ_API_KEY = "sua-chave"
```

Opcionalmente, `GROQ_MODEL` altera o modelo (o padrão é
`llama-3.3-70b-versatile`). Mantenha chaves fora do código e não exponha o
servidor publicamente sem autenticação e controles adicionais.

## API

- `GET /health`: estado do serviço e modo ativo.
- `POST /jarvis` (compatibilidade) ou `POST /api/v1/jarvis`:
  `{"command":"abra o vscode"}`.
- `GET /api/v1/memories`: lista memórias.
- `POST /api/v1/memories`: salva ou atualiza uma memória com
  `{"key":"projeto","value":"Jarvis"}`.
- `DELETE /api/v1/memories/{key}`: remove uma memória.
- `GET /docs`: documentação interativa gerada pelo FastAPI.

No modo local, comandos como `abra o vscode`, `abra o navegador` e
`salve que meu projeto fica em C:/projetos/jarvis` funcionam sem IA. Para
outros comandos, configure `GROQ_API_KEY`. As respostas de comando mantêm o
formato original `{"acao":"...","alvo":"..."}`.

## Testes

Com o ambiente virtual ativado:

```powershell
python -m unittest discover -s tests -v
```

## Estrutura

- `main.py`: criação da aplicação e rotas HTTP.
- `jarvis/config.py`: configuração por variáveis de ambiente.
- `jarvis/assistant.py`: interpretação local e integração com Groq.
- `jarvis/memory.py`: persistência SQLite.
- `jarvis/schemas.py`: contratos e validação da API.
- `tests/`: testes de integração da API.
