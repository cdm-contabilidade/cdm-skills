# Padrão de relatórios PDF CDM

Origem: relatórios validados da Central de Extração (24/11/2026) e Raio-X do DP. Código de referência: [../assets/templates/backend/comum_pdf.py](../assets/templates/backend/comum_pdf.py) (ReportLab; adapte o import de `LOGO_PDF` ao `config.py` do projeto).

## Página

- **A4 paisagem**, margens laterais 15 mm.
- **Cabeçalho:** faixa navy `#0B2A4A` de 26 mm em toda a largura, logo branca à esquerda, título (Helvetica-Bold 14) e subtítulo (Helvetica 9) em branco.
- **Seções:** título com barra vertical navy de 1,6 mm à esquerda, Helvetica-Bold 11, descrição em minúsculas ao lado com contagem ("(12 colaboradores)", plural correto). Seção vazia continua aparecendo com "Nenhum colaborador nesta situação.". Seção que continua na página seguinte ganha "(continuação)".
- **Tabela:** cabeçalho repete em cada página (`repeatRows=1`), linhas `#CCCCCC`, zebra suave `#F7F9FC` por bloco, texto `#111111`, secundário `#666666`, fundo suave `#EEF2F7`. Coluna de nome à esquerda; datas, números e status **centralizados** (inclusive linhas auxiliares como "faltam 17 dias").
- **Blocos:** registros de uma mesma pessoa agrupados pela **chave do contrato** (não pelo nome: existem homônimos), nome mesclado (`SPAN`, `VALIGN TOP`) e **bloco que não quebra entre páginas** (`NOSPLIT`).
- **Destaque:** vermelho `#C62828` só para prazo (ex.: menos de 60 dias para o limite, "vencido há N dias"). Selos com tons âmbar, azul ou cinza para marcações.
- **Nomes:** capitalizados com preposições minúsculas (`cap`); se não couber, abrevia os nomes do meio mantendo o primeiro e o último (`nome_cabe`).
- **Rodapé:** paginação "página X de Y" (gerar em duas passadas), legendas, data de emissão, e uma linha de referência com CNPJ, competência e código do cliente.
- **Metadados:** `title`, `author` ("CDM Contabilidade - <ferramenta>"), `subject`/`keywords` com CNPJ, competência e código.
- Cabeçalhos de coluna e títulos de seção em Title Case; texto ao cliente em frase normal ("Prezado cliente, …").

## Integridade

- Monte a estrutura de dados **antes** de desenhar e confira no fim que o número de linhas desenhadas é igual ao de linhas esperadas (`conferir_integridade`); divergência é erro, não PDF.
- Cliente sem dado para o relatório não gera PDF: fica como "Ignorado" com o motivo (ou PDF com aviso, se o modelo disser).
- Nome do arquivo previsível, sem dado pessoal além do necessário, ex.: `{CNPJ14}_{codigoCRM}_{aaaa-mm}_{codigoQuestor}.pdf`, com `_v2`, `_v3` na reemissão. Manifesto do lote (`.csv`/`.json`) com arquivo, CNPJ, sha256 e status.

## Relatório que imprime a tela

Para relatório gerado no navegador (Raio-X): `@media print` com `@page { size: A4 landscape; margin: 0 }`, só a área do relatório visível, `print-color-adjust: exact`, cada seção em página nova e sem cortar gráfico, KPI ou legenda. Relatório ao cliente sem nome, CPF ou salário individual; grupos com menos de 3 pessoas aparecem como "< 3"; todo percentual mostra a base ("26 de 27 colaboradores (96,3%)").
