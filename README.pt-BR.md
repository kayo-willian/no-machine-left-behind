<div align="center">

<img src="assets/nmlb-banner.png" width="100%" alt="NMLB: computador antigo com Tux, símbolo de energia e ferramentas em amarelo, preto e vermelho">

# NO MACHINE LEFT BEHIND

**Not dead. Just forgotten.**

<a href="docs/pt-BR/usage.md"><img src="assets/badges/platform-pt.svg" alt="GNU/Linux"></a>
<a href="pyproject.toml"><img src="assets/badges/python.svg" alt="Python 3.11+"></a>
<a href="LICENSE"><img src="assets/badges/license-pt.svg" alt="GPL-3.0"></a>
<img src="assets/badges/runtime-pt.svg" alt="Execução offline">

<a href="https://github.com/kayo-willian/no-machine-left-behind/releases/tag/v0.1.0"><img src="assets/badges/release.svg" alt="Release v0.1.0"></a>
<a href="docs/verification.md"><img src="assets/badges/tested-pt.svg" alt="Testado em Fedora 45 e Debian 13"></a>

<a href="README.md"><img src="assets/badges/lang-en.svg" alt="English"></a>

</div>

## Sobre

No Machine Left Behind (NMLB) é uma ferramenta pessoal de código aberto para GNU/Linux, voltada à compreensão e ao reaproveitamento de computadores antigos. Identifica hardware, aponta limitações e sugere usos práticos, de desktops leves a servidores domésticos, redes e monitoramento.

O NMLB lê informações do hardware no Linux e compara os dados com requisitos documentados e estimativas de planejamento. Funciona offline como usuário comum, sem dependências externas de Python em execução. Não instala sistemas operacionais nem aplicativos automaticamente.

<div align="center">

<img src="assets/screenshots/nmlb-fedora-overview.png" width="100%" alt="NMLB em execução no Fedora Linux 45">

<sub>Visão geral do hardware local no Fedora 45.</sub>

</div>

<div align="center">

<img src="assets/screenshots/nmlb-reuse-menu.png" alt="Menu interativo e categorias de reaproveitamento do NMLB">

<sub>Menu interativo e opções de reaproveitamento.</sub>

</div>

### Testado em hardware real

<div align="center">

<img src="assets/screenshots/nmlb-debian-overview.jpg" width="34%" alt="Inventário e menu do NMLB no Debian 13"> <img src="assets/screenshots/nmlb-debian-laptop.png" width="60%" alt="Notebook Positivo antigo executando NMLB no Debian 13">

<sub>Notebook Positivo com Intel Atom x5-Z8350 e 2 GB de RAM, executando Debian 13.</sub>

</div>

## Início rápido

Abra um terminal no computador que deseja analisar. É necessário **Python 3.11 ou superior**. Escolha apenas os comandos da sua distribuição.

**Debian 12/13 ou Ubuntu 24.04 LTS e posteriores:**

```bash
sudo apt update
sudo apt install python3 python3-venv git pipx
```

**Fedora:**

```bash
sudo dnf install python3 git pipx
```

Confira a versão do Python:

```bash
python3 --version
```

Se for 3.11 ou superior, instale a [versão estável](https://github.com/kayo-willian/no-machine-left-behind/releases/tag/v0.1.0) como usuário comum:

```bash
pipx install "git+https://github.com/kayo-willian/no-machine-left-behind.git@v0.1.0"
pipx ensurepath
```

Feche e reabra o terminal e execute:

```bash
nmlb --lang pt-BR
```

O Fastfetch é opcional. A instalação precisa de Internet; a execução normal funciona offline. Se o Python for antigo, o pipx estiver indisponível ou você preferir executar sem instalar o NMLB, consulte o [guia completo de instalação](docs/pt-BR/usage.md).

## O que você pode fazer

- Consultar o hardware em 11 categorias e explorar possibilidades de reaproveitamento.
- Consultar melhorias de hardware e recomendações de sistemas operacionais.
- Salvar relatórios detalhados e depois reabri-los ou importá-los sem coletar dados do computador que recebe o arquivo.

| Comando | Finalidade |
| --- | --- |
| `nmlb` | Menu interativo |
| `nmlb info` | Inventário completo |
| `nmlb check` | Avaliação sem interação |
| `nmlb scan` | Salvar relatório JSON |
| `nmlb assess machine.json` | Avaliar relatório salvo |
| `nmlb --lang pt-BR` | Português do Brasil |

Testado em Fedora 45 e Debian 13 físicos, x86-64. As recomendações são estimativas, não garantias de compatibilidade; a coleta SMART ativa permanece desabilitada. Revise os relatórios antes de compartilhá-los.

## Documentação

[Instalação e uso](docs/pt-BR/usage.md) · [Catálogo de reaproveitamento](docs/pt-BR/reuse-catalog.md) · [Relatórios](docs/pt-BR/reports.md) · [Recuperação](docs/pt-BR/recovery.md) · [Verificação](docs/verification.md)

## Contribuições

[Guia de contribuição](docs/pt-BR/contributing.md) · [Abrir issue](https://github.com/kayo-willian/no-machine-left-behind/issues/new/choose) · [Política de segurança](SECURITY.md)

## Inspirações

Hardware antigo. Kanye West. *Kill Bill*. Fastfetch.

<div align="center"><sub>GNU/Linux · GPL-3.0 · Código aberto</sub></div>
