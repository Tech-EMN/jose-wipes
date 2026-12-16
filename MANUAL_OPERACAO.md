# Manual de Operação — José Wipes Web Video Studio

> Rascunho de 23/11/2026 para a plataforma web. Antes de enviar ao cliente, a ATRIA precisa fechar os três pontos marcados com **[CONFIRMAR]**: endereço e credencial de acesso, custo por vídeo nos modelos atuais e quem recarrega os provedores.

Este manual é para quem gera os vídeos. Não exige conhecimento técnico. A parte de instalação, deploy e linha de comando está no `README.md`.

## O que a plataforma faz

Você descreve o anúncio em texto, e a plataforma devolve um vídeo pronto da José Wipes: ela monta o roteiro, gera as cenas, grava a narração, aplica o logo e fecha com o card final da marca. O resultado é um arquivo MP4 que você baixa na própria tela.

## Como entrar

1. Abra o endereço da plataforma no navegador. **[CONFIRMAR: endereço do servidor de homologação]**
2. Informe o usuário e a senha que a ATRIA entregou para você. **[CONFIRMAR: credencial própria do cliente]**

Sem usuário e senha a plataforma não abre. Não compartilhe a credencial fora da equipe.

## Como gerar um vídeo

1. **Confira o quadro "Conectividade Externa".** Ele mostra se os serviços de que a plataforma depende estão prontos. Enquanto algum estiver com problema, o botão de envio fica bloqueado. Se o bloqueio durar mais que alguns minutos, peça suporte.
2. **Envie as referências visuais** (opcional, mas melhora o resultado):
   - **Embalagem do produto:** PNG sem fundo. Deixe marcada a opção de enviar a embalagem como referência para a IA de vídeo.
   - **Logo da marca:** deixe marcada a opção de aplicar o logo como marca d'água.
   - **Cores da marca:** uma imagem com a paleta, usada como contexto.
   - Cada arquivo precisa ser uma imagem de até 10 MB.
3. **Escolha resolução, orientação e duração.** Resolução 720p ou 1080p, orientação vertical ou horizontal, duração de 10, 30 ou 60 segundos. Para Reels, TikTok e Shorts use vertical em 1080p.
4. **Escreva o prompt do anúncio.** Veja as dicas na seção seguinte.
5. **Anexe um roteiro em PDF**, se já tiver um (até 10 MB). A plataforma segue o roteiro enviado.
6. **Escolha a qualidade da IA de vídeo.** São três níveis, explicados mais abaixo.
7. **Clique em "Gerar vídeo".** O quadro "Status do Job" mostra o andamento: planejamento, geração das cenas e das narrações, composição e, quando configurado, envio ao Google Drive. Pode deixar a aba aberta e fazer outra coisa.
8. **Baixe o vídeo.** Quando terminar, aparecem a prévia e o botão "Baixar vídeo final". Se o Google Drive estiver ligado, aparece também "Abrir no Google Drive".

Os pedidos entram em fila e são feitos um de cada vez.

## Como escrever um bom briefing

| Informação | Por que ajuda | Exemplo |
|---|---|---|
| Formato | Define o estilo visual | "estilo grupo de apoio" |
| Plataforma | Ajusta o ritmo | "para Instagram Reels" |
| Cenário | Detalha o ambiente | "no banheiro de um estádio" |
| Ação | Diz o que acontece | "João confessa, o grupo reage" |
| Tom | Ajusta o humor | "paródia séria, sem pastelão" |

Exemplo pronto para copiar:

> Vídeo estilo grupo de apoio. João confessa que usou papel, o grupo reage chocado e o líder revela José Wipes. Para Instagram Reels.

### O que não precisa dizer

A plataforma já conhece o brandbook da marca:

- paleta preto e branco da identidade;
- tom de humor seco e inteligente;
- card final com logo e slogan;
- descrição correta do produto e da embalagem;
- nomes e perfis dos personagens do grupo de apoio;
- a regra de nunca mostrar o uso real do produto.

## Níveis de qualidade

| Nível na tela | Modelo de vídeo | Quando usar |
|---|---|---|
| Kling 3.0 Std — Padrão | Kling 3.0 Std. Em 1080p, o nível usa o Kling 3.0 Pro | Testes e vídeos do dia a dia |
| Kling 3.0 — Realista | Kling 3.0 Pro | Cenas com pessoas, quando o realismo importa |
| Wan 3.0 Prime — Profissional | Wan 3.0 Prime, 1080p nativo | Peças principais de campanha |

Se o modelo do nível Padrão ou do Profissional estiver fora do ar, a plataforma usa o Kling 3.0 Pro no lugar. A narração é sempre gerada à parte e sincronizada com as cenas.

## Quanto custa um vídeo

Tabela de valores enviada pela ATRIA em 16/06/2026:

| Duração | Padrão | Profissional | Realista |
|---|---|---|---|
| 10 segundos | R$ 12,90 | R$ 15,90 | R$ 35,90 |
| 30 segundos | R$ 36,90 | R$ 47,90 | R$ 109,90 |
| 60 segundos | R$ 74,90 | R$ 95,90 | R$ 219,90 |

**[CONFIRMAR]** Essa tabela foi calculada com os modelos de junho. Os três níveis foram trocados para os modelos atuais em setembro, e o custo por vídeo ainda não foi medido de novo. Os valores serão atualizados depois da amostra de 10 vídeos.

O custo é cobrado dos provedores de IA a cada geração. Uma nova tentativa depois de falha não cobra de novo as cenas e narrações que já ficaram prontas.

**[CONFIRMAR]** Quem faz a recarga do saldo dos provedores quando ele acaba.

O painel de saúde mostra o saldo de caracteres da ElevenLabs. Abaixo de 10.000 caracteres aparece o aviso de saldo baixo, e abaixo de 1.000 o envio de novos pedidos fica bloqueado até a recarga. Os dois limites mudam nas variáveis `JW_ELEVENLABS_LOW_CHARACTERS` e `JW_ELEVENLABS_MIN_CHARACTERS`. A Higgsfield e a OpenAI não informam saldo pela API: a falta de créditos na Higgsfield só é detectada quando um pedido falha por isso, e o envio fica bloqueado por 30 minutos depois dessa falha.

## Quanto tempo leva

A meta é entregar cada vídeo em até 20 minutos a partir do envio. Vídeos de 60 segundos têm mais cenas e ficam mais perto desse limite. Se um pedido passar de 20 minutos sem mudar de etapa, peça suporte informando o identificador do job.

## Quando aparece um erro

Quando a geração falha, a tela mostra o motivo, a etapa em que parou e o botão **"Tentar de novo"**. A nova tentativa continua de onde parou: o roteiro é reaproveitado e o que já foi gerado não é refeito.

| O que aparece | O que significa | O que fazer |
|---|---|---|
| "O envio está bloqueado porque OpenAI, Higgsfield, ElevenLabs ou FFmpeg não estão prontos" | Um dos serviços está fora do ar ou sem credencial | Aguarde alguns minutos e recarregue a página. Se continuar, peça suporte |
| "A geração não pode prosseguir sem saldo" ou "A conta OpenAI está sem créditos" | Acabou o saldo de um provedor | Peça suporte. Depois da recarga, use "Tentar de novo". A plataforma espera 30 minutos antes de aceitar novo envio ao provedor de vídeo depois de uma falha por saldo |
| "limitou temporariamente as requisições" ou "está instável no momento" | O provedor está sobrecarregado | Aguarde alguns minutos e clique em "Tentar de novo" |
| "A Higgsfield bloqueou a geração neste modelo" | O provedor recusou o conteúdo ou o modelo | Reescreva o trecho do briefing que pode ter sido recusado ou troque o nível de qualidade |
| "Prompt bloqueado" ou "Conteúdo bloqueado pela moderação automática" | O briefing tem conteúdo que a plataforma não aceita | Reescreva o briefing. O bloqueio acontece antes de gastar crédito de vídeo |
| "Tente novamente em N segundos" | Muitos envios em sequência. O limite é de 5 pedidos por minuto | Aguarde o tempo indicado |
| "O arquivo precisa ser uma imagem" | A referência enviada não é imagem | Envie PNG ou JPG de até 10 MB |
| "Falha inesperada durante ..." | Erro que a plataforma não soube classificar | Clique em "Tentar de novo" uma vez. Se repetir, peça suporte |

Um vídeo só é entregue quando está completo. Se uma cena falhar, a plataforma não publica vídeo pela metade.

## Limitações conhecidas

- As durações são fixas: 10, 30 ou 60 segundos.
- Um pedido é processado por vez. Os demais esperam na fila.
- A aparência dos personagens pode variar entre cenas do mesmo vídeo.
- No nível Padrão, a escolha de 1080p muda o modelo usado (Kling 3.0 Pro no lugar do Kling 3.0 Std).
- A plataforma não mostra o uso real do produto, conteúdo escatológico explícito nem nudez. Briefings que peçam isso são ajustados ou recusados.
- Os vídeos ficam guardados na plataforma por 30 dias. Baixe o que quiser manter.
- O envio ao Google Drive é opcional. Se ele falhar, o vídeo continua disponível para download na tela.
- Uma atualização da plataforma feita durante uma geração pode interromper o pedido. Nesse caso, use "Tentar de novo".

## Como pedir suporte

Escreva no grupo de WhatsApp do projeto com a ATRIA e informe:

1. o identificador do job, que aparece no quadro "Status do Job";
2. o horário do pedido;
3. a mensagem de erro, de preferência com um print da tela;
4. o briefing usado.

Com esses quatro dados a equipe encontra o pedido nos registros sem precisar perguntar de novo.
