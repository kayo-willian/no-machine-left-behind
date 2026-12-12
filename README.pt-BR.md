<div align="center">

<img src="assets/nmlb-banner.png" width="100%" alt="NMLB: computador antigo com Tux, símbolo de energia e ferramentas em amarelo, preto e vermelho">

# NO MACHINE LEFT BEHIND

**Not dead. Just forgotten.**

<a href="docs/pt-BR/scan.md"><img src="assets/badges/platform.svg" alt="GNU/Linux"></a>
<a href="pyproject.toml"><img src="assets/badges/python.svg" alt="Python 3.11+"></a>
<a href="LICENSE"><img src="assets/badges/license.svg" alt="GPL-3.0"></a>
<img src="assets/badges/runtime.svg" alt="Execução offline">

[![CI](https://github.com/kayo-willian/no-machine-left-behind/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kayo-willian/no-machine-left-behind/actions/workflows/ci.yml)

[English](README.md) · [Português do Brasil](README.pt-BR.md)

</div>

## Sobre

Uma ferramenta pessoal para GNU/Linux voltada à detecção de hardware, avaliação de sistemas e reaproveitamento de computadores antigos. O NMLB inspeciona o hardware, avalia possíveis usos e salva relatórios. Funciona offline, sem dependências externas em execução ou instalação automática do sistema.

## Início rápido

No GNU/Linux com Python 3.11+, Git e pipx instalados:

```bash
pipx install git+https://github.com/kayo-willian/no-machine-left-behind.git@main
nmlb
```

Para reinstalar a revisão de desenvolvimento mais recente:

```bash
pipx uninstall nmlb
pipx install git+https://github.com/kayo-willian/no-machine-left-behind.git@main
```

Para desenvolver, use `pipx install .` em uma cópia local confiável. A instalação pode exigir acesso à rede; a execução funciona offline.

Execute `nmlb` para ver o inventário local, o resumo compacto e o menu interativo. Com entrada ou saída redirecionada, exibe o resumo e encerra. Use `nmlb info` (ou opção 2) para o inventário técnico completo e `nmlb check` para avaliação sem interação. O Fastfetch é opcional. IPs privados podem aparecer no terminal local. Redirecione a saída antes de compartilhar.

[Visão geral e privacidade](docs/pt-BR/fetch.md) · [Registros de conhecimento](nmlb/knowledge/sources.json)

[Instalação e uso](docs/pt-BR/usage.md) · [Coleta de hardware](docs/pt-BR/scan.md) · [Avaliação](docs/pt-BR/assess.md) · [Entrada manual](docs/pt-BR/manual.md) · [Procedimentos de recuperação](docs/pt-BR/recovery.md) · [Verificação](docs/verification.md)

[Catálogo de reaproveitamento](docs/pt-BR/reuse-catalog.md)

## O que o NMLB oferece

- Ficha compacta e inventário técnico organizado por componente.
- 157 perfis de reaproveitamento em 10 áreas e 29 grupos, incluindo servidores, redes, monitoramento e virtualização.
- Estimativas de capacidade por cenário, melhorias de hardware e recomendações de sistemas operacionais.
- Entrada manual offline, relatórios versionados e biblioteca local.
- Referências oficiais e links opcionais do Penguin Scripts em sistemas suportados.

As estimativas orientam o planejamento, não são benchmarks ou garantias de compatibilidade. SMART ativo permanece desabilitado até validação física. O NMLB não instala programas nem sistemas operacionais.

## Comandos

| Comando | Finalidade |
| --- | --- |
| `nmlb` | Ficha e menu interativo |
| `nmlb info` | Inventário completo |
| `nmlb info --verbose` | Inventário com fontes |
| `nmlb check` | Avaliação sem interação |
| `nmlb scan` | Salvar JSON de máquina |
| `nmlb assess machine.json` | Avaliar máquina salva |
| `nmlb manual` | Informar hardware manualmente |
| `nmlb --help` | Ajuda dos comandos |

Use `nmlb --lang pt-BR` para português. Para compartilhar o inventário em texto, execute `nmlb --no-color info > hardware.txt` e revise o arquivo.

## Contribuições

Contribuições públicas são bem-vindas. Leia o [guia de contribuição em português](docs/pt-BR/contributing.md), a [arquitetura](docs/pt-BR/architecture.md), o [código de conduta](CODE_OF_CONDUCT.md) e a [política de segurança](SECURITY.md). Assistentes de programação devem seguir [AGENTS.md](AGENTS.md) e [CODEX.md](CODEX.md).

Relate erros, observações de hardware e propostas nas [issues do GitHub](https://github.com/kayo-willian/no-machine-left-behind/issues/new/choose). O desenvolvimento original ocorre na `main`. Consulte a [verificação](docs/verification.md) para testes e limitações reais.

## Inspirações

Hardware antigo. Kanye West. *Kill Bill*.

<div align="center"><sub>Em desenvolvimento · Exclusivo para GNU/Linux</sub></div>

