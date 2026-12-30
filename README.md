# SPHUNTER · Missão 02 — Rastro 2

O Rastro cruza exportações aprovadas de um projeto e procura as imagens que reproduzem todos os recortes. Para ver os resultados, abra **demonstracao.html** no navegador. A página reproduz cinco execuções salvas e funciona offline.

## Executar no Linux

São necessários Bash, GNU coreutils, awk, Inkscape 1.4, Python 3.10+ com Pillow e as fontes DejaVu Sans e DejaVu Sans Mono. Para o PDF, instale também poppler-utils. No Debian 13, os pacotes principais são inkscape, python3-pil, fonts-dejavu-core e poppler-utils.

Após clonar o repositório ou extrair o ZIP, execute na raiz do projeto

```bash
bash demo.sh
bash testar.sh demonstracao
```

O primeiro comando cria a pasta demonstracao com cinco ensaios. Para repetir, use outro destino, por exemplo `bash demo.sh rodada2`. O segundo verifica os resultados e testa os casos adicionais. Para refazer a bateria completa em uma pasta temporária, use `bash testar.sh`.

## Testar em ambiente isolado

Com Docker, execute a partir da raiz do repositório. A construção baixa os pacotes do Debian. O teste roda sem rede, com usuário sem privilégios e arquivos temporários.

```bash
docker build -t sphunter-rastro:e2e .
docker run --rm --network none sphunter-rastro:e2e
```

## Validação independente

O [caso independente](VALIDACAO.md) fica em `qa/independente/`. O validador exige duas alternativas em cada prova e uma única imagem correta nas duas saídas. A suíte sempre executa esse caso como teste 10. Para validar uma pasta recebida antes do merge, use `bash testes/validar-caso.sh /caminho/para/o/caso`.

## Fazer uma recuperação

```bash
bash rastro.sh --lote exemplo/lote --saida minha-copia \
  --prova exemplo/cartaz.svg exemplo/prova.png \
  --prova exemplo/ingresso.svg exemplo/ingresso.png
```

A primeira prova define a arte principal. Cada prova exige seu SVG e uma exportação PNG feita na mesma geometria. Identifique cada imagem com um id único no SVG. A mesma fonte precisa do mesmo id nas outras peças. No exemplo, foto0 aparece nas duas. Opções adicionais e restrições estão em [USO.md](USO.md).

## Resultado real no Debian 13

**10 testes aprovados** com Bash 5.2.37, Inkscape 1.4 e Python 3.12 com Pillow 13. O cartaz admitiu 17 e 33. O ingresso admitiu 17 e 34. Juntos selecionaram 17. Sem a 17, o conflito impediu a gravação. O PDF do ingresso restituiu a imagem integral de 840 × 840. As seis fontes decodificadas coincidiram com o gabarito. A exportação de controle teve zero pixels divergentes em 1.200 × 900. O gabarito só entra na verificação.

Veja [o registro](testes/resultado.txt), [o laudo do resgate](resultados/05-resgate/relatorio.html) e [o cartaz editável](resultados/05-resgate/recuperado.svg). Cada ensaio inclui sistema.txt com versão do Linux, memória e disco raiz, sem usuário, hostname ou endereços de rede.

A suíte base passou em um clone limpo e em [Debian 13 isolado sem rede](testes/docker.txt). O caso independente confirmou a candidata 02 nas duas metades, com zero pixels divergentes. [Laudo do cruzamento](resultados/independente/relatorio.json).
