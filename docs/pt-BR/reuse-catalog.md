# Avaliação de reaproveitamento por cenário

Abra `nmlb menu`, escolha 2, depois uma área, grupo e aplicação. Cada um dos 157 perfis existentes possui cenário leve explícito e orçamento local de planejamento de RAM utilizável total (inclui reserva do host), núcleos físicos e espaço livre na raiz atual. Alguns serviços de arquivos e mídia também possuem alvo de velocidade do link. Não são requisitos mínimos oficiais, benchmarks ou garantias. O orçamento vale para um cenário por vez; os perfis combinados são cenários explícitos, não somas automáticas. SO, dependências e versão do software continuam relevantes.

O resumo apresenta exemplos de serviços cujos recursos atendem aos orçamentos ou atendem condicionalmente, destaca gargalos e sugere sistemas com base nas regras offline existentes e suas fontes. Não é preciso trocar um SO funcional só porque o computador é antigo. Arch Linux e outras distribuições são avaliados independentemente do Penguin Scripts.

- Adequado: recursos medidos atendem ao cenário; confira integridade do disco e disponibilidade do software.
- Adequado com verificações: recursos atendem, mas capacidade adicional ou dependência precisa de validação.
- Limitado: algum recurso conhecido está abaixo do alvo local.
- Inconclusivo: falta uma medida necessária de capacidade.
- Alerta de armazenamento: alerta crítico existente tem prioridade.

Espaço livre da raiz não é capacidade total nem garante adequação do volume de dados. Não habilitamos SMART ativo, testes de vazão, API gráfica ou benchmarks. Link de 100 Mb/s tem teto teórico de 12,5 MB/s antes de overhead. GPU/codec, hipervisor, versão e dependências seguem condicionais. Relatórios salvos não usam dados ao vivo do host atual.

Referências oficiais são ações opcionais. Grupos podem apontar à documentação de um projeto representativo; alguns grupos não têm link. Penguin Scripts aparece somente se houver script correspondente e o alvo documentado for exatamente Debian 13, Ubuntu 26.04 LTS ou Fedora 45 em x86-64. Derivados e distribuições rolling não são inferidos por ID_LIKE. Em outros sistemas use a documentação upstream. O NMLB nunca baixa ou executa scripts.

Calculadoras de Prometheus, Zabbix, PostgreSQL, Jellyfin e VMs são auxiliares de cenários, não dimensionamento integral de produção. Referências oficiais estão no catálogo; documentação prioritária de Samba, Nginx, Prometheus, Zabbix, PostgreSQL e Jellyfin foi conferida. Demais links e orçamentos locais ainda precisam de revisão por versão. Os schemas JSON existentes não mudam.
