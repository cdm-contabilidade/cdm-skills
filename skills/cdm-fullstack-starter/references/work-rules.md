# Regras de trabalho e documentação CDM

Como os projetos da CDM são conduzidos com IA. Valem para qualquer ferramenta criada ou padronizada por esta skill.

## Conversa

- Português, direto, sem jargão. Instruções de interface com passo a passo e o texto exato do botão.
- Nunca pedir, repetir ou gravar senha, token ou chave no chat. Se aparecer, avisar para trocar.
- Não fazer commit nem `git init` sem pedido. Commits pequenos, um por item, quando pedidos.
- Não reabrir decisão registrada sem o usuário pedir.

## `CLAUDE.md` do projeto

Crie ou atualize na raiz com:
1. O produto em 2 ou 3 frases e onde estão o plano e o README.
2. **Decisões já tomadas (não reabrir sem o usuário pedir)**, cada uma com data e "pedido do usuário" quando for o caso: o que foi decidido, onde está no código, o que já foi aplicado no servidor e o que ainda não foi.
3. Estado atual e o que falta, em ordem.
4. Pontos em aberto (o que não foi confirmado com dado real).
5. Regras de trabalho do projeto (como rodar testes, portas, cuidados com `.bat`, guia para a equipe).
6. Origem dos dados e referências externas.

## Especificação de ferramenta nova (formato CDM)

Resumo · AS-IS e TO-BE (tabela) · Escopo e papéis (dentro/fora da v1, quem pode o quê) · Fluxo · Regras · Contrato (ex.: manifesto de modelo) · Motor (estados, tentativas, idempotência) · Integrações, auditoria e segurança (LGPD) · Indicadores, critérios de aceite e roadmap · Decisões em aberto (checkbox).

## Ordem de serviço / refinamentos

Cada item com **Objetivo** (firme), **Proposta** (pode ser trocada por algo melhor, registrando o que fez, por que é melhor e o que avaliou) e **Como conferir** / critérios de aceite. Antes de codar, localizar no código o comportamento atual e escrever em 2 ou 3 linhas o que vai mudar. Ao fim, tabela de entrega com o status de cada item.

Princípios ao executar:
1. **Um número, um cálculo:** tela, Excel, PDF e relatórios chamam a mesma função. Divergência entre telas é defeito.
2. **Padronize em vez de duplicar:** o mesmo problema em várias telas vira um componente ou função só.
3. **Sem lentidão:** cálculo pesado roda em segundo plano, com resultado salvo e a data do cálculo visível. Filtro de tela não consulta fonte externa ao vivo.
4. **Nada quebra:** testes de regressão continuam passando; item novo ganha teste próprio; execuções e arquivos antigos continuam abrindo.
5. **Configuração fora do código** (JSON versionado).
6. **Tecnologia:** usar o que já está no projeto; biblioteca nova só com ganho claro e motivo registrado.
7. **Nada é pulado em silêncio:** o que não foi feito vai para a tabela com o motivo. Bloqueado (falta dado ou decisão) é diferente de não feito.
8. Marcadores: `[DECISÃO]` depende de aprovação (não implementar antes), `[A VERIFICAR]`, `[TESTADO]`, `[URGENTE]`.

## Dados e linguagem

- **Nada inventado:** sem dado, "não disponível"; sem regra, "a definir"; estimativa sempre rotulada, com a premissa ao lado.
- **Base explícita:** todo percentual mostra a base ("26 de 27 colaboradores (96,3%)"); todo valor mostra período ou posição ("Posição em 06/11/2026").
- **Explicar antes de mostrar:** telas analíticas têm o bloco "Entenda Esta Página".
- **Dados não são o sentimento da empresa:** cruzamentos e alertas são "pontos identificados nos dados". Use "identificamos", "coincide", "pode indicar", "vale entender com a empresa". Nunca "causou", "a empresa deve", "o problema é".
- **Sem IA em tempo de execução** em relatório ao cliente, salvo decisão explícita: os mesmos dados geram sempre o mesmo resultado. Quando houver IA (ex.: classificação de conversas), a confiança é calculada por regra e validada com rótulos humanos, e a IA paga é usada só com faturamento ativo (LGPD).

## Entrega

Ao finalizar: arquivos criados ou alterados, comandos para rodar, verificações feitas (com resultado), o que ficou pendente e por quê, e decisões visuais inferidas. Se a equipe usa um guia (PDF gerado por script), atualizar o texto e gerar de novo quando mudar tela, regra ou acesso.
