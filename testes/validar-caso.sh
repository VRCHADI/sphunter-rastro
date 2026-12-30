#!/usr/bin/env bash
# O gabarito só é lido depois das três execuções independentes.
set -euo pipefail
umask 077
raiz=$(dirname "$(dirname "$(realpath -- "$0")")")
caso=$(realpath -e -- "${1:-$raiz/qa/independente}")
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
a=(--prova "$caso/a.svg" "$caso/a.png")
b=(--prova "$caso/b.svg" "$caso/b.png")
rodar() {
    local pasta=$1 retorno=$2 rc=0
    shift 2
    bash "$raiz/rastro.sh" --lote "$caso/lote" --saida "$tmp/$pasta" "$@" || rc=$?
    [[ $rc == "$retorno" ]] || { echo "Retorno $rc em $pasta, esperado $retorno." >&2; exit 1; }
}
rodar a 4 "${a[@]}"
rodar b 4 "${b[@]}"
rodar juntas 0 "${a[@]}" "${b[@]}"
python3 - "$caso" "$tmp" <<'PY'
import base64, io, json, sys
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image

caso, tmp = map(Path, sys.argv[1:])
def exigir(ok, motivo):
    if not ok:
        raise SystemExit(motivo)
def pixels(arquivo):
    with Image.open(arquivo) as img:
        return img.size, img.convert('RGBA').tobytes()

nome = (caso/'esperado.txt').read_text().strip()
arquivos = sorted((caso/'lote').glob('*.png'))
exigir(len(arquivos)==3 and nome in [p.name for p in arquivos], 'Confira o lote e o gabarito.')
esperado = pixels(caso/'lote'/nome)
for pasta in ('a','b','juntas'):
    alvo = tmp/pasta
    laudo = json.loads((alvo/'relatorio.json').read_text())
    pos, = laudo['posicoes']
    if pasta != 'juntas':
        exigir(pos['estado']=='empate' and len(pos['possiveis'])==2, 'A prova isolada deve ter duas opções.')
        exigir(not any(alvo.glob('*.svg')), 'Saída indevida.')
    else:
        exigir(pos['estado']=='único' and laudo['publicado'], 'Faltou uma escolha única.')
        for svg in ['recuperado.svg','variante-02.svg']:
            img, = ET.parse(alvo/svg).findall('.//{*}image')
            uri = img.get('{http://www.w3.org/1999/xlink}href')
            exigir(pixels(io.BytesIO(base64.b64decode(uri.split(',')[1])))==esperado, 'Fonte errada.')
print('OK · duas alternativas por prova, uma solução conjunta e duas cópias conferidas.')
PY
