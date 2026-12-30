"""Verificação independente das decisões e de todos os pixels das fontes."""
import base64
import io
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image

results = Path(sys.argv[1])
truth = [17, 4, 29, 11, 23, 8]


def check(value):
    if not value:
        sys.exit('Falha de verificação. Confira os relatórios.')


def image(path):
    with Image.open(path) as im:
        return (im.size, im.convert('RGBA').tobytes())


for step, status in enumerate(['empate', 'empate', 'único', 'conflito', 'único'], 1):
    folder, = results.glob(f'{step:02}-*')
    data = json.loads((folder/'relatorio.json').read_text())
    first=data['posicoes'][0]
    check(first['estado']==status)
    check(data['publicado']==(step in [3,5]))
    check((folder/'sistema.txt').is_file() and (folder/'relatorio.html').is_file())
    check('RASTRO' in (folder/'relatorio.txt').read_text())
    if step==1:
        check(first['possiveis']==['C17','C33'])
    if step==2:
        check(first['possiveis']==['C17','C34'])
    if step==5:
        check(data['candidatos'][first['possiveis'][0]]==['PDF 1'])
    if data['publicado']:
        for name, expected in [('recuperado',truth),('variante-02',[17])]:
            doc = ET.parse(folder/(name+'.svg'))
            images = doc.findall('.//{*}image')
            check(len(images)==len(expected) and doc.findall('.//{*}text'))
            for slot, original in zip(images,expected):
                uri=slot.get('{http://www.w3.org/1999/xlink}href')
                check(uri.startswith('data:image/png;base64,'))
                stream=io.BytesIO(base64.b64decode(uri.split(',',1)[1]))
                check(image(stream)==image(f'exemplo/lote/item-{original:02}.png'))
        check(all(r['divergencias']==0 for r in data['referencias']))
        check(image(results/f'controle-{step}.png')==image('testes/controle.png'))
        print(f'{step:02} · 6/6 fontes com pixels integrais iguais. Controle em 1200 × 900 sem diferenças.')
    else:
        check(not list(folder.glob('*.svg')))
        print(f'{step:02} · {status} sem publicar SVG.')
