<div align="center">

<img src="assets/nmlb-banner.png" width="100%" alt="NMLB: computador antigo com Tux, símbolo de energia e ferramentas em amarelo, preto e vermelho">

# NO MACHINE LEFT BEHIND

**Not dead. Just forgotten.**

<a href="docs/pt-BR/scan.md"><img src="assets/badges/platform.svg" alt="GNU/Linux"></a>
<a href="pyproject.toml"><img src="assets/badges/python.svg" alt="Python 3.11+"></a>
<a href="LICENSE"><img src="assets/badges/license.svg" alt="GPL-3.0"></a>
<img src="assets/badges/runtime.svg" alt="Execução offline">

[![CI](https://github.com/kayo-willian/no-machine-left-behind/actions/workflows/ci.yml/badge.svg?branch=experimental%2Ffastfetch-core)](https://github.com/kayo-willian/no-machine-left-behind/actions/workflows/ci.yml)

[English](README.md) · [Português do Brasil](README.pt-BR.md)

</div>

## Sobre

Uma ferramenta pessoal para GNU/Linux voltada à detecção de hardware, avaliação de sistemas e reaproveitamento de computadores antigos. O NMLB inspeciona o hardware, avalia possíveis usos e salva relatórios. Funciona offline, sem dependências externas em execução ou instalação automática do sistema.

## Início rápido

Em uma cópia confiável do repositório, com Python 3.11 ou superior e pipx:

```bash
pipx install .
nmlb
```

Execute `nmlb` para ver o inventário local, o resumo compacto e o menu interativo. Com entrada ou saída redirecionada, exibe o resumo e encerra. Use `nmlb info` (ou opção 2) para o inventário técnico completo e `nmlb check` para avaliação sem interação. O Fastfetch é opcional. IPs privados podem aparecer no terminal local. Redirecione a saída antes de compartilhar.

[Visão geral e privacidade](docs/pt-BR/fetch.md) · [Registros de conhecimento](nmlb/knowledge/sources.json)

[Instalação e uso](docs/pt-BR/usage.md) · [Coleta de hardware](docs/pt-BR/scan.md) · [Avaliação](docs/pt-BR/assess.md) · [Entrada manual](docs/pt-BR/manual.md) · [Procedimentos de recuperação](docs/pt-BR/recovery.md) · [Verificação](docs/verification.md)

## Inspirações

Hardware antigo. Kanye West. *Kill Bill*.

<div align="center"><sub>Em desenvolvimento · Exclusivo para GNU/Linux</sub></div>

[Catálogo de reaproveitamento (prévia)](docs/pt-BR/reuse-catalog.md)
