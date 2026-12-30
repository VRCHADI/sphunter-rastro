"""Operações de pixels e SVG. Os nomes dos arquivos ficam fora dos relatórios."""
import argparse
import base64
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, ImageChops, ImageOps, ImageStat

SVG = '{http://www.w3.org/2000/svg}'
XLINK = '{http://www.w3.org/1999/xlink}'
ET.register_namespace('', SVG[1:-1])
ET.register_namespace('xlink', XLINK[1:-1])
ALLOWED = {SVG + t for t in ('svg g defs clipPath rect circle ellipse line path text tspan title desc '
                             'image polygon polyline linearGradient radialGradient stop').split()}
OUT = Path('resultado')
MAX_CANDIDATES = 128
MAX_PIXELS = 16_000_000


def check(condition, message):
    if not condition:
        raise SystemExit('Rastro · ' + message)


def dump(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def raster(file, png_only=False):
    with Image.open(file, formats=['PNG'] if png_only else ['PNG', 'JPEG']) as im:
        check(im.width * im.height <= MAX_PIXELS and not getattr(im, 'is_animated', False),
              'Use imagens estáticas de até 16 megapixels.')
        pixels = ImageOps.exif_transpose(im).convert('RGBA')
        pixels.info.clear()
        return pixels


def archive(file, index):
    suffix = file.suffix.lower()
    if suffix == '.pdf':
        check(shutil.which('pdfimages'), 'Para usar PDF, instale poppler-utils.')
        folder = Path(f'doc-{index}')
        folder.mkdir()
        listing = subprocess.run(['pdfimages', '-list', str(file)], capture_output=True, timeout=45)
        check(listing.returncode == 0, 'PDF indisponível ou protegido.')
        lines = listing.stdout.decode(errors='replace').splitlines()[2:]
        kinds = [v.split()[2] for v in lines if len(v.split()) >= 5]
        check(len(kinds) <= 128, 'Máximo de 128 objetos raster por PDF.')
        # Não transformar máscaras independentes em falsos originais.
        proc = subprocess.run(['pdfimages', '-png', str(file), str(folder/'p')],
                              capture_output=True, timeout=90)
        check(proc.returncode == 0, 'Erro de extração do PDF.')
        for j, kind in enumerate(kinds):
            path = folder/f'p-{j:03}.png'
            if kind == 'image' and path.exists():
                im = raster(path)
                if j+1 < len(kinds) and kinds[j+1] in ('smask','mask'):
                    alpha = raster(folder/f'p-{j+1:03}.png').convert('L')
                    if alpha.size != im.size or kinds[j+1] == 'mask':
                        continue
                    im.putalpha(alpha)
                yield im
    else:
        check(suffix in ('.pptx', '.odp'), 'Acervo aceito em PDF, PPTX ou ODP.')
        prefix = 'ppt/media/' if suffix == '.pptx' else 'Pictures/'
        with zipfile.ZipFile(file) as z:
            media = [e for e in z.infolist() if e.filename.startswith(prefix)
                     and e.filename.lower().endswith(('.jpg','.jpeg','.png'))]
            check(len(media) <= 128, 'São permitidas até 128 mídias por apresentação.')
            for member in media:
                check(member.file_size <= 64*1024*1024, 'Uma mídia excede 64 MiB.')
                with z.open(member) as stream:
                    yield raster(io.BytesIO(stream.read()))


def parse_svg(file):
    raw = file.read_text(encoding='utf-8')
    check('<!DOCTYPE' not in raw and '<?xml-stylesheet' not in raw, 'Use um SVG simples.')
    root = ET.fromstring(raw)
    check(root.tag == SVG+'svg', 'Formato de projeto inválido.')
    for node in list(root):
        if node.tag == SVG+'metadata' or node.tag.endswith('}namedview'):
            root.remove(node)
    slots = []
    for node in root.iter():
        check(node.tag in ALLOWED, 'Exporte como SVG simples, sem scripts, filtros, CSS externo ou clones.')
        for attr, value in list(node.attrib.items()):
            field = attr.split('}')[-1].lower()
            if field in ('href','absref'):
                check(node.tag == SVG+'image', 'Vínculo em objeto incompatível.')
                del node.attrib[attr]
            else:
                clean = re.sub(r'url\(#[\w.-]+\)', '', value)
                check('url' not in clean.lower() and not field.startswith('on') and field!='base',
                      'O SVG contém referências não suportadas.')
        if node.tag == SVG+'image':
            slots.append(node.get('id'))
    check(1 <= len(slots) <= 32 and all(slots) and len(set(slots)) == len(slots),
          'Use de 1 a 32 imagens com id preenchido e único no SVG.')
    return root, slots


def emit(root, values, path, probe=False):
    slots = list(root.iter(SVG+'image'))
    for node, val in zip(slots, values, strict=True):
        node.set(XLINK+'href', val)
        if probe:
            node.set('preserveAspectRatio', 'none')
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)


def prepare(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument('--lote',type=Path,required=True)
    parser.add_argument('--prova',type=Path,action='append',nargs=2,required=True)
    parser.add_argument('--indicio',type=Path,action='append',nargs=2,default=[])
    parser.add_argument('--acervo',type=Path,action='append',default=[])
    args = parser.parse_args(argv)
    pairs = args.prova + args.indicio
    check(len(pairs)<=10 and len(args.acervo)<=10, 'Máximo de dez referências e dez documentos.')
    bank = {}
    records = {}
    def register(im, source):
        # A chave apenas agrupa cópias com as mesmas dimensões e pixels decodificados.
        key = (im.size, hashlib.sha256(im.tobytes()).digest())
        if key not in bank:
            num = len(bank)+1
            check(num <= MAX_CANDIDATES, 'Limite de 128 candidatos distintos.')
            code = f'C{num:02}'
            bank[key] = code
            im.save(code+'.png')
            records[code] = []
        origins = records[bank[key]]
        if source not in origins:
            origins.append(source)

    inputs = [p for p in sorted(args.lote.iterdir()) if p.is_file() and not p.is_symlink()
              and p.suffix.lower() in ('.png','.jpg','.jpeg') and not any(p.samefile(f) for _,f in pairs)]
    for i,file in enumerate(inputs,1):
        register(raster(file), f'lote {i:02}')
    docs = []
    for i,file in enumerate(args.acervo,1):
        origin = f'{file.suffix.upper()[1:]} {i}'
        docs.append(origin)
        for im in archive(file, i):
            register(im, origin)
    check(records, 'Nenhum candidato PNG/JPEG encontrado.')
    for color in ('white','black'):
        Image.new('RGB',(20,20),color).save(color+'.png')
    jobs = []
    for i,(src,ref) in enumerate(pairs):
        path = Path(f'R{i+1:02}')
        path.mkdir()
        root, slots = parse_svg(src)
        if not i:
            main_ids = slots
        check(set(slots).issubset(main_ids), 'Toda imagem adicional precisa do mesmo id na primeira composição.')
        exact = i < len(args.prova)
        proof = raster(ref, png_only=exact)
        check(proof.width * proof.height * len(slots) <= 100_000_000, 'Reduza a resolução da prova.')
        proof.save(path/'ref.png')
        ET.ElementTree(root).write(path/'modelo.xml',encoding='utf-8')
        jobs.append(dict(pasta=str(path),tipo='prova' if exact else 'indício',
                         posicoes=[main_ids.index(s)+1 for s in slots], largura=proof.width, altura=proof.height))
        for code in records:
            emit(root, ['../'+code+'.png']*len(slots), path/f'teste-{code}.svg')
        base = ['../black.png']*len(slots)
        emit(root, base, path/'base.svg', True)
        for k in range(len(slots)):
            probe = base.copy()
            probe[k] = '../white.png'
            emit(root, probe, path/f'sonda-{k}.svg', True)
    dump('plano.json',dict(candidatos=records,documentos=docs,referencias=jobs))
    Path('etapas').write_text(''.join(f"{j['pasta']} {j['largura']}\n" for j in jobs))
    print(f'Candidatos distintos: {len(records)} · Provas: {len(args.prova)} · Indícios: {len(args.indicio)}')


def diff(a,b):
    check(a.size==b.size,'A proporção da referência não corresponde à página do SVG.')
    channels = ImageChops.difference(a,b).split()
    out = channels[0]
    for c in channels[1:]:
        out = ImageChops.lighter(out,c)
    return out.point([0]+[255]*255)


def flatten(im):
    page = Image.new('RGB',im.size,'white')
    page.paste(im,mask=im.getchannel('A'))
    return page


def measure(name):
    folder = Path(name)
    plan = read('plano.json')
    job = next(j for j in plan['referencias'] if j['pasta']==name)
    exact = job['tipo']=='prova'
    reference = raster(folder/'ref.png')
    base = raster(folder/'base.png')
    masks = {}
    area = Image.new('L',base.size)
    for i,pos in enumerate(job['posicoes']):
        mask = diff(base, raster(folder/f'sonda-{i}.png'))
        check(mask.getbbox(), f'{name} tem uma posição sem área visível.')
        check(not ImageChops.darker(area,mask).getbbox(), 'Há regiões sobrepostas na mesma página.')
        masks[pos] = mask
        area = ImageChops.lighter(area,mask)
    scores = {p:[] for p in masks}
    background = ImageChops.subtract(diff(reference,base),area).histogram()[255]
    if not exact:
        reference = flatten(reference)
    for code in plan['candidatos']:
        current = raster(folder/f'teste-{code}.png')
        if exact:
            errors = diff(reference,current)
        else:
            errors = ImageChops.difference(reference,flatten(current))
        for pos,mask in masks.items():
            if exact:
                if not ImageChops.darker(errors,mask).getbbox():
                    scores[pos].append(code)
            else:
                avg = sum(ImageStat.Stat(errors,mask).mean)/3
                scores[pos].append([code,round(avg,3)])
    if not exact:
        scores = {p:sorted(rows,key=lambda pair:pair[1])[:3] for p,rows in scores.items()}
    dump(folder/'analise.json',dict(opcoes=scores,fora_das_imagens=background if exact else None))


def cross():
    plan = read('plano.json')
    refs = plan['referencias']
    for job in refs:
        job.update(read(Path(job['pasta'])/'analise.json'))
    plan['posicoes'] = []
    for idx in refs[0]['posicoes']:
        available = [j['opcoes'][str(idx)] for j in refs if j['tipo']=='prova' and idx in j['posicoes']]
        choices = sorted(set.intersection(*(set(x) for x in available)))
        if len(choices)==1:
            status = 'único'
        elif choices:
            status = 'empate'
        elif all(available):
            status = 'conflito'
        else:
            status = 'sem correspondência'
        plan['posicoes'].append(dict(posicao=idx,estado=status,possiveis=choices,provas=len(available)))
    good = all(p['estado']=='único' for p in plan['posicoes'])
    if good and not any(j['fora_das_imagens'] for j in refs):
        steps = []
        for j in refs:
            if j['tipo']!='prova':
                continue
            folder=Path(j['pasta'])
            root=ET.parse(folder/'modelo.xml').getroot()
            uris=[]
            for pos in j['posicoes']:
                code=plan['posicoes'][pos-1]['possiveis'][0]
                uris.append('data:image/png;base64,'+base64.b64encode(Path(code+'.png').read_bytes()).decode('ascii'))
            emit(root,uris,folder/'final.svg')
            steps.append(f"{folder} {j['largura']}\n")
        Path('conferir').write_text(''.join(steps))
        Path('pronto').touch()
    dump('cruzamento.json',plan)


def conclude():
    from laudo import report
    data = read('cruzamento.json')
    validated = Path('pronto').is_file()
    proofs = [r for r in data['referencias'] if r['tipo']=='prova']
    if validated:
        for job in proofs:
            folder=Path(job['pasta'])
            job['divergencias']=diff(raster(folder/'ref.png'),raster(folder/'final.png')).histogram()[255]
        validated = not any(r['divergencias'] for r in proofs)
    if validated:
        for i,j in enumerate(proofs):
            file='recuperado.svg' if i==0 else f'variante-{i+1:02}.svg'
            shutil.copyfile(Path(j['pasta'])/'final.svg', OUT/file)
    data['publicado']=validated
    dump(OUT/'relatorio.json',data)
    report(OUT,data)


if __name__=='__main__':
    try:
        action = sys.argv[1]
        if action == 'preparar':
            prepare(sys.argv[2:])
        elif action == 'medir':
            measure(sys.argv[2])
        elif action == 'cruzar':
            cross()
        elif action == 'concluir':
            conclude()
        else:
            sys.exit(2)
    except (OSError, ET.ParseError, ValueError, zipfile.BadZipFile, RuntimeError,
            subprocess.TimeoutExpired, Image.DecompressionBombError) as err:
        sys.exit(f'Rastro · Entrada inválida, indisponível ou não suportada ({type(err).__name__}).')
