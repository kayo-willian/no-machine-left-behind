# Instalação e uso

[Voltar ao README](../../README.pt-BR.md) · [English](../../README.md)

Descubra se um computador Linux antigo pode servir como desktop leve ou servidor. O NMLB funciona offline como usuário comum. Ele lê informações do hardware e compara os dados com requisitos documentados de instalação. Nenhuma distribuição é instalada.

## Instale para seu usuário

Use Linux, Python 3.11 ou superior e o `pipx` da sua distribuição. Instale também o Git e execute sem sudo:

```sh
pipx install git+https://github.com/kayo-willian/no-machine-left-behind.git@main
```

Em uma cópia local confiável, use `pipx install .` na pasta de `pyproject.toml`.

O pipx cria um ambiente isolado. Se ele avisar que a pasta dos comandos está fora do PATH, execute `pipx ensurepath` e reabra o terminal. A instalação pode baixar ferramentas de compilação. O NMLB usa apenas a biblioteca padrão do Python em execução. Para experimentar sem instalar, use `python3 -B -m nmlb` na pasta do projeto.

### Alternativa com o venv do Python

Se o pipx estiver indisponível ou recusar a pasta de instalação, crie um ambiente privado novo na pasta do projeto. O comando fica disponível em qualquer pasta do terminal ativo. Em um novo terminal, repita a última linha a partir da pasta do projeto.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
. .venv/bin/activate
```

## Primeira verificação

Execute `nmlb` para ver o inventário local, o resumo compacto e o menu interativo. Com entrada ou saída redirecionada, exibe o resumo e encerra. Use `nmlb info` somente para o inventário e `nmlb check` para avaliação sem interação. O Fastfetch é opcional. IPs privados podem aparecer no terminal local. Redirecione a saída antes de compartilhar.

- **1** Explorar opções de reaproveitamento
- **2** Inventário detalhado de hardware
- **3** Melhorias de hardware
- **4** Recomendações de sistema operacional
- **5** Salvar relatório de hardware
- **6** Abrir relatório salvo
- **7** Contribuir com informações de hardware
- **8** Alterar idioma
- **0** Sair

Na opção 2, escolha 1 para exibir o inventário completo ou 2–12 para consultar um componente. Use `nmlb info --verbose` para ver fontes e `nmlb --no-color info > hardware.txt` para exportar texto revisável.

Os relatórios de hardware ficam na pasta Documentos configurada, em `NMLB/reports`. Se ela estiver indisponível, o destino será `~/NMLB/reports`. Revise os relatórios antes de compartilhar.

Para consultar as opções de um comando sem executá-lo, use `--help`. Por exemplo, `nmlb --lang pt-BR scan --help` mostra as opções de coleta em português.

Com saída redirecionada, `nmlb` exibe a ficha sem IP privado e sem cores. Para uma verificação direta sem salvar relatórios, use `nmlb check`.

```sh
nmlb --lang pt-BR check
nmlb check --verbose
nmlb --no-color check
nmlb scan -o machine.json
nmlb assess machine.json
nmlb check --format json
```

Use `--lang en` antes do comando para escolher inglês. Cada alerta tem uma identificação em texto. Defina `NO_COLOR` ou use `--no-color` para desativar as cores do terminal. Arquivos, saídas redirecionadas e JSON sempre saem sem cores.

[Coleta e gravação segura](scan.md) · [Avaliação, limites e detalhes técnicos](assess.md)
