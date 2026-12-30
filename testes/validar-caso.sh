#!/usr/bin/env bash
# O gabarito só é lido depois das três execuções independentes.
set -euo pipefail
umask 077
raiz=$(dirname "$(dirname "$(realpath -- "$0")")")
caso=$(realpath -e -- "${1:-$raiz/qa/independente}")
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
if [[ -f "$caso/esquerda.svg" ]]; then
    lote="$caso/candidatas"
    a=(--prova "$caso/esquerda.svg" "$caso/referencias/esquerda.png")
    b=(--prova "$caso/direita.svg" "$caso/referencias/direita.png")
else
    lote="$caso/lote"
    a=(--prova "$caso/a.svg" "$caso/a.png")
    b=(--prova "$caso/b.svg" "$caso/b.png")
fi
rodar() {
    local pasta=$1 retorno=$2 rc=0
    shift 2
    bash "$raiz/rastro.sh" --lote "$lote" --saida "$tmp/$pasta" "$@" || rc=$?
    [[ $rc == "$retorno" ]] || { echo "Retorno $rc em $pasta, esperado $retorno." >&2; exit 1; }
}
rodar a 4 "${a[@]}"
rodar b 4 "${b[@]}"
rodar juntas 0 "${a[@]}" "${b[@]}"
python3 - "$caso" "$tmp" "$lote" <<'PY'
import base64, io, json, sys
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image

caso, tmp, lote = map(Path, sys.argv[1:])
def exigir(ok, motivo):
    if not ok:
        raise SystemExit(motivo)
def pixels(arquivo):
    with Image.open(arquivo) as img:
        return img.size, img.convert('RGBA').tobytes()

arquivos = sorted(lote.glob('*.png'))
exigir(len(arquivos)==3, 'Esperadas três candidatas.')
nomes = {f'C{i:02}': p.relative_to(caso).as_posix() for i,p in enumerate(arquivos,1)}
gabarito = None
if lote.name == 'candidatas':
    gabarito = json.loads((caso/'resultado-esperado.json').read_text())
    nome, = gabarito['intersecao']
else:
    nome = 'lote/' + (caso/'esperado.txt').read_text().strip()
exigir(nome in nomes.values(), 'Confira o lote e o gabarito.')
esperado = pixels(caso/nome)
for pasta in ('a','b','juntas'):
    alvo = tmp/pasta
    laudo = json.loads((alvo/'relatorio.json').read_text())
    pos, = laudo['posicoes']
    refs = laudo['referencias']
    if gabarito:
        provas = gabarito['provas']
        indices = {'a':[0], 'b':[1], 'juntas':[0,1]}[pasta]
        for ref, idx in zip(refs, indices, strict=True):
            obtidas = sorted(nomes[c] for c in ref['opcoes']['1'])
            exigir(obtidas == sorted(provas[idx]['compativeis']), 'Candidatas diferentes das esperadas.')
            exigir(ref['fora_das_imagens']==0, 'Divergência externa à imagem.')
    if pasta != 'juntas':
        exigir(pos['estado']=='empate' and len(pos['possiveis'])==2, 'A prova isolada deve ter duas opções.')
        exigir(not any(alvo.glob('*.svg')), 'Saída indevida.')
    else:
        exigir(pos['estado']=='único' and laudo['publicado'], 'Faltou uma escolha única.')
        exigir([nomes[c] for c in pos['possiveis']]==[nome], 'Interseção incorreta.')
        exigir(all(r['divergencias']==0 for r in refs), 'Divergência de pixels na saída.')
        for svg in ['recuperado.svg','variante-02.svg']:
            img, = ET.parse(alvo/svg).findall('.//{*}image')
            if gabarito:
                exigir(img.get('id')==gabarito['id_imagem'], 'Identificador da fonte alterado.')
            uri = img.get('{http://www.w3.org/1999/xlink}href')
            exigir(pixels(io.BytesIO(base64.b64decode(uri.split(',')[1])))==esperado, 'Fonte errada.')
print(f'10 · Duas opções por prova. Interseção {nome}. Ambas as fontes conferidas integralmente.')
PY
