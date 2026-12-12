# Integração experimental com Fastfetch

`nmlb fetch` é uma prévia opcional da nova interface. Os comandos check,
scan, manual e assess permanecem inalterados.

Instale o Fastfetch de um pacote confiável da distribuição (Fedora:
`sudo dnf install fastfetch`). Na branch experimental, instale o NMLB
normalmente e execute `nmlb --lang pt-BR fetch`. Use `--no-color` para
ASCII sem cores. Terminais largos mostram a logo ao lado da avaliação;
terminais estreitos empilham as informações. Nenhum relatório persistente
é salvo.

O motor de hardware em C é o executável upstream do Fastfetch, não um fork
incorporado. Os campos JSON foram consultados na versão
[2.72.0](https://github.com/fastfetch-cli/fastfetch/tree/2.72.0).
A integração usa configuração fixa de módulos, não a configuração pessoal do
Fastfetch. Apenas campos selecionados são exibidos, sem JSON bruto, endereços
IP, números de série ou caminhos de montagem. O subprocesso tem limites de
tempo e saída e é desabilitado como root. O processo upstream pode ler
metadados adicionais internamente. Não ativamos módulos SMART ou benchmarks.

Os coletores Python e as regras existentes continuam sendo a base dos
veredictos. As observações adicionais são apenas visuais e não são gravadas
nos relatórios. Informações físicas de memória e placa-mãe podem não estar
disponíveis sem privilégios; não há elevação automática. Ausência do Fastfetch,
versões incompatíveis ou falhas retornam à visualização nativa.

Fastfetch é um projeto separado com licença MIT:
https://github.com/fastfetch-cli/fastfetch/blob/2.72.0/LICENSE.
Nenhum código C upstream foi copiado nesta prévia. Uma futura extensão nativa
ou incorporação de código precisa de revisão de licenças e portabilidade.

A ficha do sistema inclui tempo de atividade, contagem de pacotes, monitor, ambiente gráfico, gerenciador de janelas, shell e terminal quando disponíveis. Utiliza contexto local da sessão, mantendo configuração explícita e cache temporário. A logo é uma conversão ASCII da arte original do projeto. A avaliação permanece separada.

O comando interativo principal é `nmlb`: ficha, 14 perfis de triagem, opções Linux e menu. Os parâmetros de uso são heurísticas iniciais, não benchmarks ou requisitos oficiais de aplicações. O alias experimental `fetch` exibe a ficha sem menu. O menu salva a coleta nativa exibida, não os dados complementares do Fastfetch. O shell configurado é exibido sem afirmar uma versão detectada.
