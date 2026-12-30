# Rastro · Validação independente

O caso da branch `qa/independente` está integrado à `main`. Os oito arquivos em [qa/independente](qa/independente) foram preservados. A validação é feita em [testes/validar-caso.sh](testes/validar-caso.sh).

| Prova | Referência | Candidatas aceitas | Decisão |
|---|---|---|---|
| Esquerda | ![Metade esquerda](qa/independente/referencias/esquerda.png) | 01 e 02 | Empate, sem SVG |
| Direita | ![Metade direita](qa/independente/referencias/direita.png) | 02 e 03 | Empate, sem SVG |
| Ambas | ![Imagem completa](qa/independente/candidatas/candidata-02.png) | 02 | Dois SVGs gerados |

O programa identificou a mesma fonte de 192 × 96 para os dois recortes de 96 × 96. O validador lê o [gabarito](qa/independente/resultado-esperado.json) só depois das três execuções, compara os conjuntos de candidatas e confere os pixels de toda a imagem incorporada nos dois SVGs.

## Executar

Na raiz, use `bash testes/validar-caso.sh`. Para gerar uma pasta nova com a solução conjunta, execute

```bash
bash rastro.sh --lote qa/independente/candidatas --saida saida \
  --prova qa/independente/esquerda.svg qa/independente/referencias/esquerda.png \
  --prova qa/independente/direita.svg qa/independente/referencias/direita.png
```

[Laudo](resultados/independente/relatorio.json) · [SVG esquerdo](resultados/independente/recuperado.svg) · [SVG direito](resultados/independente/variante-02.svg)
