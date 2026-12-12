# Visão local e inventário detalhado

[English](../en/fetch.md) · [Avaliação](assess.md)

Execute `nmlb` ou `nmlb fetch` para ver a ficha local uma vez. O programa encerra sem esperar uma resposta nem salvar relatório. Terminais UTF-8 a partir de 60 colunas exibem letras verticais N/M/L/B preenchidas, ao lado dos quatro grupos de hardware. De 48 a 59 colunas ou sem UTF-8, usa-se ASCII compacto; terminais menores aproveitam toda a largura para o texto. O tamanho real do terminal tem prioridade sobre a variável COLUMNS. A saída redirecionada usa 80 colunas, sem cores nem IP. Para desativar as cores no terminal, use `NO_COLOR=1` ou `--no-color`.

- `nmlb info` mostra o inventário detalhado, as fontes e os 22 perfis locais de uso. `nmlb --verbose` acrescenta evidências técnicas, requisitos das imagens e referências.
- `nmlb menu` abre as ações interativas. Escolha 1 para analisar, 2 para escolher uma área de reaproveitamento com exemplos, referências locais de capacidade e próximos testes, 3 para nomear e salvar o inventário atual, 4 para abrir relatório salvo ou externo, 5 para o formulário público de contribuição de hardware, 6 para idioma ou 0 para sair. Enter sozinho não encerra o menu. Importar não inicia uma coleta local. O inventário local é obtido sob demanda e reutilizado até escolher 1. A ficha resume os 22 perfis em cinco áreas; a opção 2 expande apenas a área escolhida, sem repetir o inventário. A entrada manual permanece em `nmlb manual`; o [guia de recuperação](recovery.md) permanece na documentação. Evidências técnicas completas exigem `--verbose`.
- `nmlb check`, `scan`, `manual` e `assess` mantêm suas opções de saída. Consulte as [regras de gravação](scan.md).

## Como ler a ficha

Os exemplos agrupados por resultado usam [estimativas locais de recursos](../../nmlb/workloads.py). Servem como ponto de partida para testes. Uma limitação indica um recurso abaixo da estimativa. Verificar indica que faltam evidências. Um uso candidato ainda precisa ser testado com a carga real. Os usos em rede exigem driver associado e link ativo, inclusive por Wi-Fi. Isso não comprova acesso à internet. Um recurso de virtualização da CPU não confirma configuração do firmware ou do hipervisor. Jogos e APIs gráficas exigem verificação por aplicativo. Um alerta crítico de disco bloqueia sugestões de uso.

As imagens de Linux seguem critérios documentados próprios. A ficha prioriza o instalador Debian de 64 bits quando ele atende aos mesmos modos. As capacidades dos discos nunca são somadas. O espaço disponível na raiz para o processo pode pertencer a outro dispositivo.

## Privacidade e fontes

Em terminal, a ficha e o inventário podem mostrar endereços IPv4 primários privados RFC1918 e IPv6 ULA associados a interfaces físicas do contexto de rede do processo Linux. Bridges virtuais são excluídas; endereços de VPNs e VLANs podem ficar de fora. A leitura não envia pacotes nem consulta serviços de IP. O programa pula essa leitura quando a saída está redirecionada ou identifica uma sessão SSH. Uma gravação do terminal, tela compartilhada ou sessão remota não reconhecida pode expor os valores. Prefira redirecionar a saída antes de compartilhar. Esses dados ficam fora dos relatórios.

A visão nativa combina o inventário Linux com atributos selecionados do sysfs sobre placa-mãe, fabricante e produto USB, frequência da CPU0 e estatísticas do sistema de arquivos. O leitor complementar não solicita números de série nem conteúdo dos dispositivos USB. Campos indisponíveis não aparecem na ficha nem no inventário detalhado; fatos desconhecidos permanecem nos relatórios versionados e nas evidências técnicas. Incertezas relevantes à segurança permanecem nos pontos de atenção. A identificação da fonte não está implementada, portanto não há campo vazio.

O [Fastfetch](https://github.com/fastfetch-cli/fastfetch) é um executável opcional separado, com [licença MIT](https://github.com/fastfetch-cli/fastfetch/blob/2.72.0/LICENSE). Nenhum código ou banco de IDs foi incorporado. O NMLB o executa como usuário comum, com configuração fixa e pasta pessoal temporária isolada. Os limites são oito segundos e 1 MiB de saída e erros combinados. Ele pode ler metadados adicionais internamente. Só valores selecionados aparecem. Na ausência do executável, em caso de falha ou execução privilegiada, permanece a coleta nativa. As observações da ficha e do Fastfetch ficam fora do inventário versionado e dos vereditos. Consultas SMART seguem desabilitadas.

A visão principal mantém dados de sistema, CPU, memória, firmware e drivers, com letras verticais a partir de 48 colunas. IDs USB brutos permanecem nos detalhes. O catálogo inicial de CPUs contém especificações Intel registradas independentemente, apenas para exibição, não como evidência de capacidade da máquina ou suporte de upgrade da placa-mãe. Todos os perfis aparecem nos grupos de resultados.

O inglês é o padrão independentemente do idioma do sistema. Use `nmlb --lang pt-BR` ou configure explicitamente `NMLB_LANG=pt-BR`. O rodapé acompanha o sufixo experimental do pipx. Exemplos de aplicativos são opções para investigar, não compatibilidade comprovada; os orçamentos locais continuam heurísticos. Virtualização, backup/NAS e mídia exigem verificações adicionais. Consulte, por exemplo, os [requisitos oficiais do Pi-hole](https://docs.pi-hole.net/main/prerequisites/).

O catálogo de dispositivos identifica famílias de hardware por barramento e IDs exatos de fabricante/produto. Na ausência de registro, a ficha mostra os IDs observados. O nome não comprova velocidade de link nem compatibilidade de driver.

Abrir um relatório salvo pelo menu utiliza a mesma ficha agrupada e estimativas de uso, com o apelido e horário da coleta. Nenhuma observação atual de Fastfetch, sistema de arquivos, endereços de rede ou hardware é misturada a um relatório importado.
