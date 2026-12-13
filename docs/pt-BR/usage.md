# Instalação e uso

[Voltar ao README](../../README.pt-BR.md) · [English](../en/usage.md)

## 1. Verifique o computador antigo

O NMLB precisa de GNU/Linux em execução e Python 3.11 ou superior. Não é um sistema inicializável nem uma ferramenta de reparo físico. Abra um terminal no equipamento que deseja analisar e execute:

```bash
cat /etc/os-release
uname -m
python3 --version
```

Se o Python estiver ausente, siga para a próxima etapa. A validação física atual cobre Fedora 45 e Debian 13 x86-64; outras distribuições e arquiteturas podem funcionar, mas ainda não têm comprovação física.

## 2. Instale os pré-requisitos

Escolha os comandos da sua distribuição, não os dois. A instalação de pacotes do sistema exige acesso administrativo. O NMLB não precisa de sudo.

Debian 12/13 e Ubuntu 24.04 LTS ou posteriores:

```bash
sudo apt update
sudo apt install python3 python3-venv git pipx
```

Fedora:

```bash
sudo dnf install python3 git pipx
```

Em outras distribuições, use o gerenciador de pacotes documentado para obter Python 3.11+, suporte a ambientes virtuais, Git e pipx. A disponibilidade varia conforme a versão.

Execute novamente `python3 --version`. Se o sistema oferecer somente Python 3.10 ou anterior, não substitua nem remova o Python do sistema. Considere uma distribuição leve mais recente e suportada, se apropriado, ou um interpretador Python 3.11+ confiável instalado separadamente e suportado pela distribuição. O NMLB não executa no Python 3.10 ou anterior. Se já houver um interpretador adequado, por exemplo `python3.11`, use `pipx install --python python3.11 "git+https://github.com/kayo-willian/no-machine-left-behind.git@v0.1.0"` e continue com `pipx ensurepath` na etapa 3.

## 3. Instale a versão estável

```bash
pipx install "git+https://github.com/kayo-willian/no-machine-left-behind.git@v0.1.0"
pipx ensurepath
```

Feche e reabra o terminal para incluir o diretório de executáveis do usuário no PATH. Confira e execute:

```bash
nmlb --version
nmlb --lang pt-BR
```

Não use sudo com pipx ou NMLB. O pipx isola o aplicativo; a instalação pode baixar ferramentas de compilação, embora o NMLB não tenha bibliotecas externas em execução. Após instalar, funciona offline.

## 4. Alternativas para sistemas limitados

### Executar a partir do código-fonte sem pipx e sem instalar o aplicativo

Com Python 3.11+ e Git:

```bash
git clone --branch v0.1.0 --depth 1 https://github.com/kayo-willian/no-machine-left-behind.git
cd no-machine-left-behind
python3 -B -m nmlb --lang pt-BR
```

Sem Git, baixe o ZIP ou tar.gz do código-fonte na [página da release](https://github.com/kayo-willian/no-machine-left-behind/releases/tag/v0.1.0), extraia na sua pasta pessoal e abra um terminal no diretório extraído que contém `pyproject.toml`. Execute `python3 -B -m nmlb --lang pt-BR`. Se o computador antigo não tiver Internet, baixe em outro equipamento e transfira o arquivo. É necessário um interpretador Python compatível no computador de destino. Este modo dispensa pipx, pip e a instalação do aplicativo.

### Instalar em ambiente virtual

No diretório extraído ou clonado, com suporte a venv e Internet para dependências de compilação:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/nmlb --lang pt-BR
```

Execute a partir da pasta do projeto ou ative o ambiente com `. .venv/bin/activate`. Não use sudo pip para instalar no Python do sistema.

## 5. Primeiro uso

| Menu | Ação |
| --- | --- |
| 1 | Explorar opções de reaproveitamento |
| 2 | Inventário detalhado de hardware |
| 3 | Melhorias de hardware |
| 4 | Recomendações de sistema operacional |
| 5 | Salvar relatório de hardware |
| 6 | Abrir ou importar relatório salvo |
| 7 | Contribuir com informações de hardware |
| 8 | Alterar idioma |
| 0 | Sair |

Na opção 2 ou ao abrir um relatório novo, escolha 1 para o inventário completo ou 2–12 para uma categoria. Os relatórios ficam em `NMLB/reports` na pasta Documentos configurada, ou em `~/NMLB/reports` se ela não estiver disponível. A abertura usa dados da coleta salva, não do computador que recebe o arquivo.

```bash
nmlb --lang pt-BR info
nmlb --lang pt-BR check
nmlb --lang pt-BR scan --label "PC de laboratório"
nmlb --lang pt-BR --help
```

Para compartilhar, use `nmlb --lang pt-BR --no-color info > hardware.txt`. A exibição local interativa pode incluir IPs privados; as saídas redirecionadas e os inventários salvos excluem esses endereços. Revise relatórios e apelidos antes de compartilhar. O NMLB não os envia.

## 6. Fastfetch opcional

O [Fastfetch](https://github.com/fastfetch-cli/fastfetch) complementa a coleta nativa do Linux com informações selecionadas do sistema, monitor e gráficos. Não é obrigatório. Instale apenas se disponível nos repositórios da distribuição, por exemplo `sudo dnf install fastfetch` no Fedora, ou consulte as [instruções oficiais](https://github.com/fastfetch-cli/fastfetch#installation). O NMLB usa a coleta nativa quando a ferramenta opcional está indisponível. Nenhuma ferramenta opcional é instalada automaticamente.

## 7. Atualizar ou desinstalar

Para mudar para uma versão estável mais recente, encontre a tag na [página de releases](https://github.com/kayo-willian/no-machine-left-behind/releases) e substitua v0.1.0 no comando de instalação. Remova primeiro a instalação do pipx:

```bash
pipx uninstall nmlb
```

Reinstale com a tag desejada usando a etapa 3. Para experimentar a versão de desenvolvimento, substitua a tag por `main`; ela pode mudar antes da próxima release. Remover o aplicativo do pipx não remove a biblioteca de relatórios. Faça backup antes de apagar relatórios.

## 8. Solução de problemas

- **nmlb: comando não encontrado:** execute `pipx list`, `pipx ensurepath` e reabra o terminal.
- **Python antigo:** use um interpretador suportado ou a alternativa de execução direta com Python 3.11+. Ela não elimina o requisito de versão.
- **pipx indisponível:** use a execução direta ou a alternativa com venv.
- **Menu não aparece:** use um terminal interativo ou sessão SSH com TTY. Entrada ou saída redirecionada exibe um resumo.
- **Dados de hardware ausentes:** firmware, drivers e permissões podem limitar os dados. A coleta SMART ativa está desabilitada. Dados ausentes não comprovam falha.

[Coleta de hardware](scan.md) · [Inventário e privacidade](fetch.md) · [Avaliação](assess.md) · [Relatórios](reports.md) · [Arquitetura](architecture.md) · [Verificação](../verification.md)
