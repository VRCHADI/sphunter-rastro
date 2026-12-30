# QA independente

O Rastro identifica uma imagem cruzando dois recortes do mesmo projeto.

A equipe de validação trabalha na branch `qa/independente` e entrega somente a pasta `qa/independente/`. Crie um exemplo autoral, sem fotos pessoais. Use SVG simples sem texto, com uma imagem de id `arte` e um recorte diferente em cada página.

- `a.svg` e `b.svg` são os dois modelos. Use os mesmos arquivos para exportar as referências PNG pelo Inkscape e depois retire a imagem vinculada. Preserve o id e o recorte.
- `a.png` e `b.png` são as exportações da página inteira, sem redimensionar após a exportação.
- `lote/` contém três PNGs pequenos. Cada página aceita duas alternativas. Juntas aceitam uma só.
- `esperado.txt` contém somente o nome do PNG correto dentro de lote, em uma linha.

Envie o commit ou a pasta fechada em ZIP. Não faça merge.
