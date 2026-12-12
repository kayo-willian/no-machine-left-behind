# Contribuindo com o NMLB

[English](../../CONTRIBUTING.md)

O NMLB é um projeto pessoal e de código aberto para GNU/Linux, voltado à compreensão e ao reaproveitamento de computadores. Contribuições são bem-vindas, principalmente testes em hardware antigo, relatos reais de reaproveitamento e melhorias da base de conhecimento offline.

## Como contribuir

- Relate erros reproduzíveis na coleta, avaliação, interface ou manipulação de relatórios.
- Envie especificações com modelo exato e documentação do fabricante.
- Teste distribuições, arquiteturas e computadores diferentes; documente os resultados reais.
- Corrija cenários de aplicações, requisitos de distribuições e referências oficiais.
- Proponha pequenas melhorias de código, testes, acessibilidade, traduções e documentação.

Abra uma issue antes de grandes mudanças, novas dependências, coleta privilegiada ou alterações de schema. Não envie bancos de dados em massa sem revisão de licença nem afirmações especulativas de compatibilidade.

## Fluxo de desenvolvimento

1. Confira [issues](https://github.com/kayo-willian/no-machine-left-behind/issues) e [pull requests](https://github.com/kayo-willian/no-machine-left-behind/pulls).
2. Faça um fork e crie uma branch específica a partir da `main` atual em seu fork. A branch de desenvolvimento do projeto original é a `main`.
3. Em uma cópia confiável, no GNU/Linux com Python 3.11 ou superior, execute:

   ```sh
   python3 -m venv .venv
   .venv/bin/python -m pip install '.[dev]'
   .venv/bin/ruff check .
   .venv/bin/ruff format --check nmlb tests
   .venv/bin/python -m pytest -q
   .venv/bin/python -B -m nmlb --help
   ```

4. Inclua testes de regressão e atualize inglês e português quando alterar textos ou documentação. Código, identificadores e mensagens de commit ficam em inglês.
5. Abra um PR para a `main` do projeto original, explicando alteração, motivação, testes executados e limitações. Evite mudanças não relacionadas.

O GitHub Actions executa Ruff, Pytest e instalação isolada do wheel em Python 3.11–3.15, além de verificar a mensagem de runtime não suportado no Python 3.10. CI aprovada não comprova compatibilidade física. Não desative testes para obter aprovação.

## Evidências e segurança

Consulte a [arquitetura](architecture.md) e o [catálogo](reuse-catalog.md). Diferencie especificações de fabricante, requisitos documentados, observações físicas e heurísticas locais. Para registros de conhecimento informe fonte, produto/versão/imagem, data, unidades e base de redistribuição, seguindo o schema aplicável. Não invente fatos nem IDs. Em testes físicos, registre distribuição, kernel, dispositivo, carga e resultado; declare o que não foi testado.

O runtime deve permanecer offline, baseado na biblioteca padrão e sem modificar configurações do sistema. Fastfetch e vainfo são opcionais. Não instale pacotes, eleve privilégios, envie relatórios, habilite SMART ativo ou execute Penguin Scripts automaticamente. Preserve schemas, validação de entrada e gravação segura. Dados desconhecidos não equivalem a falso ou a compatibilidade comprovada.

Revise a saída antes de compartilhar. `nmlb --no-color info > hardware.txt` gera texto sem exibição de IP local; remova números de série, MAC, credenciais, hostname, caminhos e dados identificáveis de qualquer anexo. Use o formulário de hardware para evidências sanitizadas e [SECURITY.md](../../SECURITY.md) para vulnerabilidades.

## Revisão e licença

O mantenedor revisa as contribuições e decide o que entra na `main` original. Assistência de IA é permitida com revisão humana; informe uso substancial e nunca apresente testes gerados como executados. Consulte [AGENTS.md](../../AGENTS.md) e [CODEX.md](../../CODEX.md).

Envie apenas material que possa contribuir sob a [licença GPL-3.0](../../LICENSE). Respeite licenças e atribuições das fontes e o [código de conduta](../../CODE_OF_CONDUCT.md). As contribuições são voluntárias, sem prazo garantido de resposta ou aceitação.
