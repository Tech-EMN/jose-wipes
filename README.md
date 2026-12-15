# José Wipes Web Video Studio

Plataforma web que transforma um briefing em texto num vídeo comercial da José Wipes. O planejamento do roteiro usa a OpenAI, as cenas saem da Higgsfield, a narração do ElevenLabs e a montagem final do FFmpeg.

Quem só vai gerar vídeos deve ler o [Manual de Operação](MANUAL_OPERACAO.md). Este README é para quem instala, mantém ou publica a plataforma.

## Como funciona

1. O usuário envia o briefing pela tela (ou pela linha de comando) com duração, resolução, orientação e nível de qualidade.
2. A moderação confere o texto antes de qualquer chamada paga.
3. O planejador divide o briefing em cenas de cerca de 5 segundos.
4. Cada cena é gerada na Higgsfield e as narrações no ElevenLabs.
5. O FFmpeg junta as cenas, aplica logo, textos e o card final.
6. O MP4 fica disponível para download e, quando configurado, vai para o Google Drive.

Um job passa por `queued`, `planning`, `generating`, `composing` e, quando há Drive, `uploading_drive`, e termina em `completed` ou `failed`. Um job que falha pode ser retomado a partir da etapa que não terminou.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `webapp/` | Servidor FastAPI, autenticação, limite de requisições e o worker em processo separado |
| `jose_wipes/` | Domínio: planejamento, renderização por etapas, composição, integrações, fila de jobs, moderação e retenção |
| `templates/`, `static/` | Tela do Studio |
| `scripts/` | Linha de comando, servidor local, diagnóstico e utilitários |
| `config/` | Brandbook, biblioteca de prompts, prompt do planejador e vozes |
| `assets/` | Logo e imagem de referência da embalagem |
| `tests/` | Testes automatizados |
| `output/web_jobs/<job_id>/` | Metadados, plano (`plano_web.json`), andamento das etapas (`etapas_render.json`) e o vídeo em `final/` |
| `credentials/` | Credenciais do Google para uso local. Fica fora do git e da imagem Docker |

## Rodar localmente

Requisitos: Python 3.12 e FFmpeg no PATH.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Crie um `.env` na raiz com as chaves dos provedores (lista em "Variáveis de ambiente") e suba o Studio:

```bash
python -m scripts.web_server start
```

O Studio abre em `http://127.0.0.1:8000`. Para conferir os provedores sem gastar crédito:

```bash
python scripts/health_check.py
```

Com Docker, `docker compose up --build` sobe dois serviços: o web, que só recebe os pedidos, e o worker, que processa a fila. Os dois compartilham `output/`.

## Linha de comando

A linha de comando usa o mesmo caminho da web (moderação, planejamento e renderização):

```bash
python scripts/pipeline.py "Vídeo de 30 segundos estilo grupo de apoio. Para Instagram Reels."
```

| Opção | Uso |
|---|---|
| `--duracao 10\|30\|60` | Duração do vídeo |
| `--modelo` | `seedance_1_5_pro` (Padrão), `kling_3_0` (Realista), `veo_3_1` (Profissional) |
| `--resolucao 720p\|1080p` | Resolução |
| `--orientacao vertical\|horizontal` | Orientação |
| `--pdf roteiro.pdf` | Roteiro em PDF, como o upload da web |
| `--arquivo briefing.txt` | Lê o briefing de um arquivo |
| `--plano <plano_web.json>` | Reusa um plano aprovado e pula o planejador |
| `--retomar <job_id>` | Retoma um job que falhou a partir da etapa em que parou |
| `--sem-logo` | Não aplica o logo |

As chaves de modelo são nomes históricos. O modelo de fato usado em cada nível está em `jose_wipes/model_registry.py`: Padrão é o Kling 3.0 Std (Kling 3.0 Pro em 1080p), Realista é o Kling 3.0 Pro e Profissional é o Wan 3.0 Prime.

## Variáveis de ambiente

Chaves dos provedores:

| Variável | Uso |
|---|---|
| `OPENAI_API_KEY` | Planejamento e moderação |
| `OPENAI_PLANNER_MODEL` | Modelo do planejador. Padrão `gpt-4.1-mini` |
| `HF_API_KEY`, `HF_API_SECRET` | Higgsfield |
| `ELEVENLABS_API_KEY` | Narração |
| `GOOGLE_SERVICE_ACCOUNT_FILE`, `GOOGLE_DRIVE_FOLDER_ID` | Envio ao Google Drive (opcional) |

Comportamento:

| Variável | Padrão | Uso |
|---|---|---|
| `JW_API_KEY` | vazio | Chave para clientes que chamam a API com o cabeçalho `X-API-Key` |
| `JW_AUTH_STRICT` | `true` | Com `true` e sem `JW_API_KEY`, a API recusa tudo |
| `JW_DRIVE_REQUIRED` | `false` | Com `true`, o job só termina se o envio ao Drive der certo |
| `JW_RATE_LIMIT_JOBS`, `JW_RATE_LIMIT_WINDOW_SECONDS` | `5`, `60` | Limite de pedidos por janela |
| `JW_MODERATION_ENABLED`, `JW_MODERATION_OPENAI`, `JW_MODERATION_STRICT` | `true`, `true`, `false` | Moderação do briefing |
| `JW_FFMPEG_TIMEOUT` | `300` | Tempo máximo de cada chamada ao FFmpeg, em segundos |
| `JW_HIGGSFIELD_POLL_TIMEOUT_SECONDS` | `360` | Espera máxima por cena |
| `JW_HIGGSFIELD_CREDIT_BLOCK_SECONDS` | `1800` | Bloqueio de novos envios depois de uma falha por falta de crédito |
| `JW_CLEANUP_JOB_DAYS`, `JW_CLEANUP_LOG_DAYS` | `30`, `14` | Retenção de jobs e de logs |
| `JW_JOB_STALE_SECONDS` | `300` | Tempo sem sinal do worker para um job ser considerado abandonado |
| `JW_SKIP_WORKER` | vazio | `true` no serviço web quando o worker roda em serviço separado |
| `HF_MODEL_PADRAO`, `HF_MODEL_PADRAO_1080P`, `HF_MODEL_KLING_3_0`, `HF_MODEL_PROFISSIONAL` | definidos no código | Troca o modelo de um nível sem novo deploy |
| `LOGO_PATH` | vazio | Caminho alternativo do logo |

## Autenticação

A tela do Studio não envia o cabeçalho `X-API-Key`. Por isso:

- com `JW_API_KEY` preenchida, as chamadas da tela são recusadas com 401;
- sem `JW_API_KEY` e com `JW_AUTH_STRICT=true`, são recusadas com 403.

Para a tela funcionar, o serviço precisa de `JW_API_KEY` vazia e `JW_AUTH_STRICT=false`, e o acesso tem de ser protegido na borda (BasicAuth ou SSO no EasyPanel). Sem a proteção de borda, essa configuração deixa a plataforma aberta. `JW_API_KEY` só serve a integrações que chamam a API diretamente.

## Credenciais

- `.env` e `credentials/*.json` estão no `.gitignore` e nunca devem ser commitados.
- O `.dockerignore` deixa `.env`, `.env.*` e `credentials/` fora da imagem.
- Em produção, as chaves ficam no ambiente do serviço no EasyPanel e a credencial do Google é montada como secret somente leitura.
- Para autorizar uma conta do Google no ambiente local, veja `scripts/google_drive_auth.py`.

## Testes

```bash
python -m pytest tests/ -m "not e2e"
```

Os testes marcados com `e2e` chamam os provedores de verdade e gastam crédito:

```bash
python -m pytest tests/test_e2e.py -v
```

## Deploy

O fluxo de produção é GitHub Actions seguido do gatilho de deploy do EasyPanel, descrito em [EASYPANEL_DEPLOY.md](EASYPANEL_DEPLOY.md). Pontos que não podem ser esquecidos:

- volume persistente em `/app/output`, senão cada deploy apaga jobs e vídeos;
- autenticação de borda ligada antes de publicar;
- nenhum job em andamento na hora do deploy: reiniciar o container pode interromper uma geração paga.

`HOSTINGER_DEPLOY.md`, `docker-compose.hostinger.yml` e `.env.hostinger.example` são a alternativa antiga e ficam só como referência.

## Documentos

| Documento | Para quem | Conteúdo |
|---|---|---|
| [MANUAL_OPERACAO.md](MANUAL_OPERACAO.md) | Quem gera os vídeos | Uso da tela, custo, erros, limitações e suporte |
| [docs/AMOSTRA_10_BRIEFINGS.md](docs/AMOSTRA_10_BRIEFINGS.md) | Equipe ATRIA | Os 10 briefings da amostra de aceite e a tabela de resultados |
| [EASYPANEL_DEPLOY.md](EASYPANEL_DEPLOY.md) | Equipe técnica | Deploy de produção |
| [HANDOFF.md](HANDOFF.md) | Equipe técnica | Correções de arquitetura de julho de 2026 |
| [TUTORIAL_PASSO_A_PASSO.md](TUTORIAL_PASSO_A_PASSO.md) | Equipe técnica | Teste de prompts e QA pela linha de comando |
