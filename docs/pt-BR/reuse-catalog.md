# Catálogo de reaproveitamento (prévia)

Abra `nmlb menu`, escolha 2, depois uma área, um grupo e uma aplicação. O catálogo tem dez áreas e 29 grupos. O resumo é uma triagem, não uma garantia de compatibilidade.

- Planejar: as verificações preliminares declaradas não revelam pendências; dimensione a carga e confirme a versão.
- Verificar: falta uma observação relevante, inclusive a definição e saúde do disco alvo.
- Limitado: uma observação está abaixo do alvo local, não necessariamente de um requisito oficial.
- Alerta de armazenamento: investigue um alerta crítico antes de usar.

Os alvos de 64 bits e dois adaptadores Ethernet são critérios locais. Driver gráfico não confirma API ou codec; flag de virtualização não confirma acesso ao hipervisor. Espaço livre na raiz não identifica o destino da instalação. Não são executados benchmarks ou SMART ativo.

Cada perfil contém fatores de dimensionamento em inglês e português. Algumas ferramentas próximas compartilham um perfil; requisitos individuais por versão não foram verificados. O cálculo do Prometheus estima dados compactados de amostras com a referência oficial de 1-2 bytes/amostra e exclui WAL, índice, bloco ativo e margem operacional. Links do Penguin Scripts servem para consulta e não instalam nada.

Configurações combinadas são roteiros de planejamento, não estimativas somadas. Os formatos JSON existentes não mudam. A avaliação detalhada legada continua disponível durante a migração.

Calculadoras adicionais estimam taxa de valores do Zabbix, alocação parcial de memória do PostgreSQL, banda de reprodução direta do Jellyfin e alocação de VMs idênticas. Entradas são cenários do usuário, não requisitos mínimos ou capacidade medida.
