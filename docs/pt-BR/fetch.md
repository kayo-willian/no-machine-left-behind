# Visão local e inventário detalhado

Execute `nmlb` para ver o inventário local, o resumo compacto e o menu interativo. Com entrada ou saída redirecionada, exibe o resumo e encerra. Use `nmlb info` somente para o inventário e `nmlb check` para avaliação sem interação. O Fastfetch é opcional. IPs privados podem aparecer no terminal local. Redirecione a saída antes de compartilhar.

## Menu interativo

- **1** Explorar opções de reaproveitamento
- **2** Inventário detalhado de hardware
- **3** Melhorias de hardware
- **4** Recomendações de sistema operacional
- **5** Salvar relatório de hardware
- **6** Abrir relatório salvo
- **7** Contribuir com informações de hardware
- **8** Alterar idioma
- **0** Sair

A primeira tela contém somente hardware, áreas de uso leve e limitações breves. Selecione categoria, grupo e aplicação para avaliar um cenário. Melhorias e recomendações de SO ficam em ações separadas. A visão geral inicial é coletada uma vez por sessão interativa. A gravação pela opção 5 realiza uma nova coleta; as opções de reaproveitamento e melhorias também podem consultar observações atuais de recursos. O alias `nmlb menu` funciona como `nmlb`; `nmlb fetch` exibe a ficha e encerra. Nenhum dos aliases é necessário para uso normal. Use `--verbose` para evidências.

## Privacidade e fontes

Em terminal, a ficha e o inventário podem mostrar endereços IPv4 primários privados RFC1918 e IPv6 ULA associados a interfaces físicas do contexto de rede do processo Linux. Bridges virtuais são excluídas; endereços de VPNs e VLANs podem ficar de fora. A leitura não envia pacotes nem consulta serviços de IP. O programa pula essa leitura quando a saída está redirecionada ou identifica uma sessão SSH. Uma gravação do terminal, tela compartilhada ou sessão remota não reconhecida pode expor os valores. Prefira redirecionar a saída antes de compartilhar. Esses dados ficam fora dos relatórios.

A visão nativa combina o inventário Linux com atributos selecionados do sysfs sobre placa-mãe, fabricante e produto USB, frequência da CPU0 e estatísticas do sistema de arquivos. O leitor complementar não solicita números de série nem conteúdo dos dispositivos USB. Campos indisponíveis não aparecem na ficha; o inventário detalhado informa explicitamente quando o modelo da placa-mãe e os módulos de RAM não foram detectados; fatos desconhecidos permanecem nos relatórios versionados e nas evidências técnicas. Incertezas relevantes à segurança permanecem nos pontos de atenção. A identificação da fonte não está implementada, portanto não há campo vazio.

O [Fastfetch](https://github.com/fastfetch-cli/fastfetch) é um executável opcional separado, com [licença MIT](https://github.com/fastfetch-cli/fastfetch/blob/2.72.0/LICENSE). Nenhum código ou banco de IDs foi incorporado. O NMLB o executa como usuário comum, com configuração fixa e pasta pessoal temporária isolada. Os limites são oito segundos e 1 MiB de saída e erros combinados. Ele pode ler metadados adicionais internamente. Só valores selecionados aparecem. Na ausência do executável, em caso de falha ou execução privilegiada, permanece a coleta nativa. Observações selecionadas do Fastfetch podem entrar no inventário opcional salvo, sem alterar os fatos estruturados da avaliação nem os vereditos. Consultas SMART seguem desabilitadas.

A visão principal mantém dados de sistema, CPU, memória, firmware e drivers, com letras verticais a partir de 48 colunas. IDs USB brutos permanecem nos detalhes. O catálogo inicial de CPUs contém especificações Intel registradas independentemente, apenas para exibição, não como evidência de capacidade da máquina ou suporte de upgrade da placa-mãe. As avaliações ficam no catálogo de reaproveitamento.

O inglês é o padrão independentemente do idioma do sistema. Use `nmlb --lang pt-BR` ou configure explicitamente `NMLB_LANG=pt-BR`. Exemplos de aplicativos são opções para investigar, não compatibilidade comprovada; os orçamentos locais continuam heurísticos. Virtualização, backup/NAS e mídia exigem verificações adicionais. Consulte, por exemplo, os [requisitos oficiais do Pi-hole](https://docs.pi-hole.net/main/prerequisites/).

O catálogo de dispositivos identifica famílias de hardware por barramento e IDs exatos de fabricante/produto. Na ausência de registro, a ficha mostra os IDs observados. O nome não comprova velocidade de link nem compatibilidade de driver.

Abrir um relatório novo exibe o apelido, o horário da coleta e o menu do inventário por componentes. Relatórios antigos usam a ficha compacta. Nenhuma observação atual de Fastfetch, sistema de arquivos, endereços de rede ou hardware é misturada a um relatório importado.

## Inventário detalhado de hardware

Escolha **2** no menu e depois **1** para tudo ou um componente específico (2–12). `nmlb info` exibe todas as seções sem logotipo nem menu. Apenas `nmlb info --verbose` exibe fontes e referências do fabricante. O inventário separa recursos e caches da CPU, placa-mãe/firmware, memória, armazenamento, gráficos, rede, virtualização, bateria, sensores térmicos e dispositivos PCI/USB. Uso de RAM/swap, ocupação da raiz, versão do shell e tamanho físico do monitor aparecem quando disponíveis. O Fastfetch opcional fornece detalhes de módulos/slots, dimensões e memória gráfica; OpenGL/Vulkan são consultados apenas na visão detalhada. O `vainfo` opcional informa perfis VA-API anunciados, sem executar benchmark de codificação ou decodificação. Nenhuma ferramenta é instalada automaticamente.

Para compartilhar ou pedir uma avaliação a uma IA, execute `nmlb --no-color info > hardware.txt`. A saída redirecionada não inclui endereços IP privados. Nomes de usuário, hostname, números de série, MAC e UUID são intencionalmente omitidos; revise o arquivo antes de compartilhá-lo. Ao salvar um relatório novo, o inventário detalhado é registrado com limites e filtros de privacidade. Dados ausentes não são inventados. Especificações de CPU não são consumo medido; permissões do KVM não são teste de virtualização. Consultas SMART continuam desativadas até validação física, portanto saúde, horas de funcionamento e temperatura SMART podem estar indisponíveis. Não é solicitado sudo.
