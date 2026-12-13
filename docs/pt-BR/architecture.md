# Arquitetura do NMLB

[English](../en/architecture.md)

Contrato atual de desenvolvimento da `main` (versão do pacote 0.1.0), não garantia de compatibilidade.

## Produto e interface

O NMLB funciona offline no GNU/Linux para inventário, avaliação e reaproveitamento. `nmlb` apresenta ficha compacta e possíveis usos e abre o menu quando stdin e stdout são interativos. Com redirecionamento encerra sem perguntas. O menu separa reaproveitamento, inventário, melhorias, sistemas operacionais, relatórios, contribuição e idioma. O inventário permite consultar componentes separadamente ou tudo pela primeira opção. `nmlb info` exibe todas as seções sem logotipo; verbose inclui fontes. Preserve identidade amarela, largura do terminal, NO_COLOR e paridade EN/PT-BR. `menu` e `fetch` são aliases de compatibilidade.

## Componentes

| Camada | Local | Responsabilidade |
| --- | --- | --- |
| CLI e tradução | `cli.py`, `i18n/` | Comandos, menus, traduções e códigos de saída |
| Coleta versionada | `scan.py`, `collectors/`, `model.py` | Fatos Linux somente leitura e estados desconhecidos |
| Inventário ao vivo | `live.py`, `fetch.py`, `inventory.py` | Dados complementares, Fastfetch/vainfo opcionais e exibição |
| Conhecimento | `knowledge/`, `rules/`, `catalog.py` | Registros com fontes, distribuições e cenários |
| Avaliação | `assess.py`, `assessment.py`, `findings.py` | Avaliação determinística e evidências |
| Reaproveitamento | `reuse.py`, `reuse_capacity.py` | Cenários, recursos, gargalos e referências opcionais |
| Relatórios e renderização | `reports.py`, `io.py`, `summary.py`, `render.py`, `report_text.py` | Validação, publicação segura e apresentação |
| Contratos e testes | `schemas/`, schemas empacotados, `tests/` | Validação, cenários sintéticos e regressões |

Os caminhos dos módulos são relativos a `nmlb/`, exceto os diretórios de schemas e testes da raiz.

## Evidências e segurança

Os relatórios versionados de máquina e avaliação são separados do inventário ao vivo. Um relatório de máquina pode incluir `inventory_snapshot` com linhas de apresentação limitadas no idioma da coleta; os fatos estruturados continuam sendo a entrada da avaliação. Relatórios importados nunca recebem fatos do computador atual. A exibição de IP local é restrita a sessões elegíveis; relatórios salvos e saída redirecionada omitem esses endereços. Não grave seriais, MACs, hostname ou segredos. Subprocessos opcionais têm limites e devem falhar de modo seguro. O runtime usa a biblioteca padrão do Python, sem alterar configurações, instalar software, elevar privilégios ou enviar dados. SMART ativo permanece desabilitado até validação física.

Registros distinguem especificações de fabricante, requisitos documentados, observações e heurísticas. Preserve fontes, datas, unidades e termos de redistribuição. Os 157 perfis em dez áreas e 29 grupos usam orçamentos locais de planejamento, não requisitos oficiais nem desempenho medido. Algumas cargas têm calculadoras. Recomendações de distribuições dependem de requisitos registrados e evidências. Links do Penguin Scripts são opcionais e restritos aos alvos exatos suportados; o NMLB não os executa.

## Validação e desenvolvimento

O desenvolvimento original ocorre na `main`. Consulte o [guia de contribuição](contributing.md). Valide com Ruff, Pytest e instalação isolada do wheel; veja [verificação](../verification.md). Preserve leitura de relatórios antigos, schemas, privacidade e segurança. A cobertura física ainda é incompleta, incluindo SMART, DIMMs, APIs gráficas e hardware antigo. Dados ausentes não são confirmados por inferência.

Use documentação oficial de distribuições, fabricantes, identificadores PCI/USB e kernel Linux como referências de pesquisa. Revise licenças antes de incorporar dados de terceiros. Não envie sondagens de hardware automaticamente.
