# Backend Python + FastAPI (padrão CDM)

Consolidado dos projetos `sentimento_cdm`, `dashboard_analitico_dp_v2` e `central_extracao_emissao_dp`.

## Stack

Python 3.11+, FastAPI, Uvicorn, `python-dotenv`. Conforme o caso: `psycopg[binary]` (Postgres: Questor, VPS), `pymysql` (CRM MySQL), SQLAlchemy 2 + Alembic (banco próprio com migrações), `httpx` (APIs externas), `reportlab` (PDF), `argon2-cffi` ou `bcrypt` (senhas), `apscheduler` (agendas), `paramiko` (túnel SSH), `pytest`. Requisitos com versão fixa (`==`) em projeto distribuído como `.exe`; `requirements-dev.txt` separado para testes.

## Estrutura

```
backend/
  app.py              instância FastAPI `app`, CORS, include_router; sem uvicorn.run no import
  config.py           ÚNICO lugar que lê o .env (e acha a pasta do app/.exe)
  db.py / db_crm.py   adaptadores de dados externos (somente leitura)
  store.py | models.py + database.py   banco próprio (SQLite local ou Postgres)
  routers/ ou routes/ uma rota por área; nenhuma regra de negócio aqui
  services/           regras e orquestração
  <dominio>/          cálculo puro (sem banco), ex.: pipeline/, modelos/<modelo>/
  tools/              utilitários de linha de comando (ex.: hash_password)
  tests/ + conftest.py
  .env.example        modelo SEM valores reais
```

**Três camadas em todo módulo:** cálculo puro (sem banco), adaptador de dados (Questor, CRM, SQLite, API) e tela/rota. Assim a ferramenta migra de `.exe` para web sem reescrever regras.

## Regras

1. **Segredos só no `.env`**, lido por `config.py`. `.env.example` com chaves e comentários, nunca valores reais (nem hash). `.env` fora do git. Nunca pedir, repetir ou registrar senha/token no chat; se aparecer, avisar para trocar.
2. **Fontes externas somente leitura:** Questor e CRM só com `SELECT` e usuário de leitura. Dados próprios da ferramenta (execuções, simulações, histórico) ficam em banco próprio, nunca no Questor.
3. **Conexão resiliente:** `connect_timeout` (10 s) e mensagem clara "Questor indisponível (VPN?)" devolvida como **503**; pool de conexões (`psycopg_pool`) em vez de uma conexão por consulta; nova tentativa automática só para falha passageira (503/502/504, rede, timeout) com espera crescente, e pausa quando a fonte cai de vez. Registrar no log a exceção original.
4. **Opcional sem quebrar:** integração sem variáveis no `.env` (ex.: `MYSQL_HOST` vazio) desliga a funcionalidade com aviso, sem derrubar o app.
5. **Health:** `GET /health` (e `GET /`) devolve `{"status": "ok", "app": "<nome>", "version": "<versão>"}`. O app usa isso para saber se a porta já é dele. `GET /status` informa a saúde das integrações (para o rodapé da sidebar).
6. **CORS** restrito às origens locais em uso (`ALLOWED_ORIGINS` no `.env`).
7. **Autenticação** (quando houver):
   - senha com hash argon2 ou bcrypt; o hash é gerado por `python -m tools.hash_password` (pede a senha no terminal) e só o hash vai para o `.env`;
   - comparação em tempo constante; mensagem genérica "Usuário ou senha inválidos.";
   - 5 tentativas erradas bloqueiam (5 a 15 min, por IP + usuário);
   - sessão em cookie `httpOnly`, `SameSite=Strict`, assinado (`SESSION_SECRET`/`SECRET_KEY` de 32+ bytes), expira por inatividade (30 min para admin);
   - escrita exige o cabeçalho `X-Requested-With`;
   - uma função única de permissão (`require_admin()`, `require_role(...)`) para trocar depois por usuários nomeados/SSO;
   - perfis com rótulo amigável na tela (ex.: admin = Administrador, manager = Gestor, agent = Colaborador); quem não pode recebe 403, e o dado protegido nem sai do servidor;
   - `/docs` e `/openapi.json` fechados em produção (`APP_ENV=production`).
8. **Auditoria:** registrar quem, quando e o quê em login (sucesso e falha), visualização de dado sensível, alteração de configuração e cada execução (parâmetros resolvidos, versão da regra, resultado por item). Logs técnicos guardam códigos, nunca dados pessoais.
9. **LGPD:** dados de clientes e colaboradores são pessoais. Testes com dados sintéticos; fixture real anonimizada. Relatório ao cliente sem dado individual quando for agregado (grupos < 3 viram "< 3"). Texto mascarado (senhas, certificados) antes de ir para IA.
10. **Regras em configuração:** limites, datas, percentuais e textos em JSON versionado (`_comentario`, `versao`, `fonte`, `aprovadoPor`), embutido no `.exe` e sobrescrevível por uma cópia ao lado dele.
11. **Trabalho longo** (lotes, coletas) em fila no servidor: estados por item, concorrência configurável, tentativas com espera crescente, idempotência (ex.: cliente + modelo + competência), pausar/retomar/cancelar/reprocessar, uma execução por vez (trava, ex.: `pg_try_advisory_lock`), estimativa de tempo e log ao vivo. Falha de um item nunca para o lote.
12. **Banco próprio:** SQLite em desenvolvimento e testes (modo WAL se API e agendador escrevem juntos); Postgres em produção com Alembic. Migrações reversíveis; registrar no `CLAUDE.md` quais já foram aplicadas no servidor.
13. **Datas:** guardar em UTC, mostrar em horário de Brasília; cuidado com limites diários que viram à meia-noite UTC (21h de Brasília).

## Testes

- `pytest` sem rede e sem banco externo (`conftest.py` força o modo local, ex.: `SSH_ENABLE=false`, SQLite temporário).
- Cálculo puro com testes próprios e "números de referência" conferidos a cada versão.
- Comando documentado: `backend\venv\Scripts\python.exe -m pytest -q` dentro de `backend\`.
- Definição de pronto de um número: bate com SQL independente em 3 clientes (pequeno, médio, grande).

## Template de PDF

[../assets/templates/backend/comum_pdf.py](../assets/templates/backend/comum_pdf.py) e [pdf-reports.md](pdf-reports.md).
