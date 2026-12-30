#!/usr/bin/env bash
# Para reutilizar as saídas já incluídas, passe a pasta como primeiro argumento.
set -euo pipefail
umask 077
cd -- "$(dirname "$(realpath -- "$0")")"
export PYTHONDONTWRITEBYTECODE=1
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
if (( $# )); then
    cp -R -- "$1" "$tmp/provas"
else
    bash demo.sh "$tmp/provas" >"$tmp/execucoes" || { cat "$tmp/execucoes" >&2; exit 1; }
fi
for i in 3 5; do
    inkscape "$tmp/provas/0$i-"*/recuperado.svg -w 1200 -o "$tmp/provas/controle-$i.png" 2>"$tmp/avisos"
done
python3 testes/conferir.py "$tmp/provas"
mkdir "$tmp/meu lote"
for i in 04 08 11 17 23 29 33 34; do cp "exemplo/lote/item-$i.png" "$tmp/meu lote/"; done
base=(--prova exemplo/cartaz.svg exemplo/prova.png --lote "$tmp/meu lote")
rc=0
bash rastro.sh "${base[@]}" --indicio exemplo/ingresso.svg exemplo/miniatura.jpg --saida "$tmp/foto" >"$tmp/log" || rc=$?
[[ $rc == 4 && ! -f "$tmp/foto/recuperado.svg" ]]
python3 - "$tmp" <<'PY'
import json,sys,zipfile
from pathlib import Path
from PIL import Image
d=Path(sys.argv[1])
r=json.loads((d/'foto/relatorio.json').read_text())
assert r['posicoes'][0]['estado']=='empate' and r['referencias'][1]['tipo']=='indício'
print('06 · JPEG orientou a revisão e manteve o empate.')
p=Image.open('exemplo/prova.png').convert('RGBA')
p.putpixel((0,0),(1,2,3,255))
p.save(d/'desvio.png')
# Teste unitário do leitor de mídias. Estes contêineres mínimos não são slides para apresentação.
for suffix,inner in [('pptx','ppt/media/a.png'),('odp','Pictures/a.png')]:
    with zipfile.ZipFile(d/f'midia.{suffix}','w') as z:
        z.write('exemplo/lote/item-17.png',inner)
PY
rc=0
bash rastro.sh --lote "$tmp/meu lote" --prova exemplo/cartaz.svg "$tmp/desvio.png" --prova exemplo/ingresso.svg exemplo/ingresso.png --saida "$tmp/desvio" >"$tmp/log" || rc=$?
[[ $rc == 4 && ! -f "$tmp/desvio/recuperado.svg" ]]
grep -q '"fora_das_imagens": 1' "$tmp/desvio/relatorio.json"
echo '07 · Um pixel externo diferente bloqueou a publicação.'
mkdir "$tmp/vazio"
bash rastro.sh --lote "$tmp/vazio" --prova exemplo/ingresso.svg exemplo/ingresso.png --acervo "$tmp/midia.pptx" --acervo "$tmp/midia.odp" --saida "$tmp/midias" >"$tmp/log"
python3 - "$tmp/midias/relatorio.json" <<'PY'
import json,sys
x=json.load(open(sys.argv[1]))
assert x['candidatos']=={'C01':['PPTX 1','ODP 2']} and x['publicado']
print('08 · Dois contêineres de mídia, um único candidato por pixels.')
PY
rc=0
bash rastro.sh "${base[@]}" --saida "$tmp/midias" >"$tmp/log" 2>&1 || rc=$?
[[ $rc == 2 && -f "$tmp/midias/recuperado.svg" ]]
echo '09 · Pasta existente preservada.'

if [[ -d qa/independente ]]; then
    bash testes/validar-caso.sh
fi
