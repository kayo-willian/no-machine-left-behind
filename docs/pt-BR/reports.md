# Biblioteca de relatórios

[English](../en/reports.md) · [Coleta](scan.md) · [Avaliação](assess.md)

Salve um relatório pela opção 5 do menu ou com `nmlb scan`. Use a opção 6 para reabri-lo. Relatórios antigos com dados declarados continuam legíveis; o cadastro manual foi removido.

## Encontrar e importar relatórios

No Linux, o destino padrão de `scan` é **Documentos/NMLB/reports**. O NMLB lê a entrada XDG_DOCUMENTS_DIR entre aspas no arquivo user-dirs.dirs em XDG_CONFIG_HOME ou ~/.config. Aceita caminhos absolutos e iniciados por $HOME/ sem executar comandos. Na ausência do arquivo, procura uma pasta Documents ou Documentos existente. Se Documentos estiver indisponível ou insegura, usa **~/NMLB/reports**. Gravar sem `-o` mostra a pasta exata da biblioteca (relativa a `~` quando possível) e o nome do arquivo, que é o mesmo destino reaberto pela opção **6**.

Só a gravação cria as subpastas do NMLB, com modo 0700 ou mais restrito. Uma biblioteca existente insegura é recusada. Nomes automáticos usam horário UTC e um sufixo numérico em caso de colisão. O apelido fica dentro do JSON. Destinos explícitos com `-o` seguem as verificações de segurança existentes. Use `--force` apenas para substituir intencionalmente um relatório de hardware válido em caminho explícito.

Escolha **6** para ver a pasta da biblioteca e os relatórios válidos nela. Cada item mostra o apelido separado do fabricante e do modelo (por exemplo, `PC do laboratório - Lenovo ThinkPad T480`), uma data UTC legível (`AAAA-MM-DD HH:MM UTC`) e a origem. Arquivos que não podem ser lidos ou validados são ignorados e contados, e apenas os itens válidos são numerados. Se a biblioteca estiver vazia, ela avisa, mostra a pasta e explica que é preciso salvar antes ou importar um arquivo. Enter ou `/q` volta ao menu. Pressione **I** para abrir um arquivo externo pelo caminho; a importação lê e valida o arquivo sem copiá-lo, um caminho inválido ou ausente avisa e pergunta de novo na própria tela, sem sair dela, Enter no pedido de caminho volta ao pedido de número, e `/q` ali sai da lista. Um relatório que muda após a listagem é tratado como inválido e a lista é refeita com nova numeração. Para manter um relatório importado na biblioteca, copie você mesmo o JSON revisado para a pasta da biblioteca. Abri-lo com I não adiciona uma entrada permanente. Transfira os arquivos por conta própria após revisar o conteúdo. O NMLB não solicita permissões nem transfere arquivos automaticamente.

```sh
nmlb scan --label Lab -o machine.json
nmlb assess machine.json --verbose
nmlb assess machine.json --format json
```

## Inventário detalhado salvo

Novos relatórios de `nmlb scan` e da opção 5 capturam o inventário por componentes da opção 2 no momento da gravação, respeitando limites e privacidade. A opção 6 abre esse inventário por categoria, inclusive a visão completa. Nenhuma coleta no hardware atual é feita ao abrir um relatório. Espaço livre, temperaturas e carga da bateria representam o momento da coleta. A extensão opcional `inventory_snapshot` (versão 1) guarda linhas de apresentação no idioma escolhido ao salvar; os fatos estruturados MachineReport 0.1 continuam sendo a entrada da avaliação. Relatórios antigos continuam legíveis com seu resumo original limitado; instalações antigas do NMLB podem rejeitar relatórios novos. A coleta de IPs privados é explicitamente desabilitada para gravação, saídas brutas não são persistidas e linhas suspeitas ou grandes demais são omitidas e contadas. Revise antes de compartilhar. Relatórios antigos não recuperam dados que nunca foram gravados.
