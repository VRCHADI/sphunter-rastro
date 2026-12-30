# Entradas e limites do Rastro 2

## O que fornecer

- `--lote PASTA` examina PNGs e JPEGs da própria pasta, sem subpastas nem links simbólicos. Pode estar vazia se houver imagens nos documentos. A numeração do lote segue a ordem crescente dos nomes elegíveis em cada execução.
- `--saida NOVA_PASTA` exige um destino inexistente em uma pasta acessível. O programa não modifica as entradas. Um empate, um conflito ou um desvio na página produz laudos e retorna código 4. Uma recuperação completa retorna 0. Outros códigos indicam erro de execução ou entrada.
- `--prova MODELO.svg EXPORTACAO.png` pode ser repetida. A referência deve ser uma exportação direta da página inteira, de preferência feita no mesmo Inkscape com as mesmas fontes. O programa usa o id de cada elemento image para associar as posições. Os SVGs adicionais podem usar um subconjunto das imagens do primeiro e mudar ordem, recortes ou transformações. Um id repetido entre páginas sempre deve representar a mesma fonte.
- `--indicio MODELO.svg FOTO.jpg` classifica as três melhores alternativas por erro médio dos canais RGB sobre branco, em escala de 0 a 255. Aceita também PNG. Exige a mesma composição e enquadramento. O indício não elimina opções, não resolve empates e não gera uma cópia adicional.
- `--acervo ARQUIVO` acrescenta candidatos de PDFs ou mídias PNG e JPEG de PPTX e ODP. Pode ser repetido. A extração depende dos objetos preservados. PDF achatado, imagem reamostrada, recorte destrutivo ou máscara incompatível podem impedir o resgate. Mídias da apresentação podem incluir arquivos sem uso. Esses documentos fornecem candidatos, sem votar na escolha.

## Como ler os resultados

O Bash coordena as renderizações em lote. Python e Pillow operam sobre o XML e os pixels. Uma página com imagens pretas e sondas brancas identifica as regiões visíveis. Cada candidato ocupa todas as posições por vez. Para cada id, o programa mantém apenas as opções exatas comuns às provas em que ele aparece. Cópias com dimensões e pixels RGBA iguais contam uma vez. Os códigos C01, C02 e seguintes são locais a uma execução e podem mudar quando se remove um arquivo.

Se existir exatamente uma opção por posição e o restante da arte não divergir, as composições montadas são renderizadas novamente. Todos os pixels RGBA de cada prova precisam coincidir para publicar recuperado.svg e as variantes. Os PNGs inteiros ficam incorporados nas cópias. O processamento não depende dos antigos caminhos de imagem. Uma posição ausente de uma prova secundária continua dependendo das demais.

O laudo HTML mostra os candidatos por referência, o JSON preserva o resultado detalhado, o TXT resume as escolhas e sistema.txt registra o ambiente. Os resultados 01 e 02 da demonstração são empates. O 03 recupera pelo cruzamento. O 04 retira o item 17 de uma pasta temporária e detecta conflito. No 05 o PDF fornece o candidato C34 daquela rodada, que corresponde ao item 17 da pasta completa. A demonstração usa as numerações originais para acompanhar a mesma imagem nos cinco ensaios.

## Cuidados e limitações

- Restrito a artes SVG simples e confiáveis. Mantenha largura e altura explícitas nas imagens. A versão aceita até 32 posições por SVG, 128 candidatos distintos, dez referências e dez documentos. Uma imagem tem limite de 16 megapixels. Há um limite adicional de memória para as máscaras de cada página. Evite filtros, clones, CSS externo, regiões de imagens sobrepostas e objetos sem área visível.
- Não há alinhamento automático de fotos, impressão digital de autoria nem promessa de recuperação integral a partir de miniaturas. Mesmo várias provas podem ocultar diferenças. A validação completa das fontes só foi possível no exemplo porque os originais eram conhecidos.
- A execução é local, sem envio de arquivos, sem sudo e sem instalação automática. Use apenas documentos confiáveis. O script não é uma sandbox. Os textos e imagens incorporadas, inclusive partes fora do recorte, continuam na cópia SVG. Revise a cópia antes de compartilhá-la.
- O teste do PDF usa um documento renderizado pelo Inkscape. O teste dos leitores PPTX e ODP usa contêineres mínimos de mídia, sem validar apresentações completas de aplicativos externos.
