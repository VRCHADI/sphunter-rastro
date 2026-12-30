"""Laudo local sem caminhos, nomes pessoais, textos ou miniaturas dos documentos."""
from html import escape

def report(out,data):
    head = 'Cópias verificadas' if data['publicado'] else 'Revisão necessária'
    text = ['RASTRO 2  /  '+head, f"{len(data['candidatos'])} candidatos distintos"]
    rows = []
    for item in data['posicoes']:
        i = item['posicao']
        options = item['possiveis']
        status=item['estado']
        label=', '.join(options) or '—'
        refs=[]
        for j in data['referencias']:
            if i not in j['posicoes']:
                continue
            scores=j['opcoes'][str(i)]
            entry=', '.join(scores) if j['tipo']=='prova' else ', '.join(f'{c} ({s:.2f})' for c,s in scores)
            refs.append(f"{j['pasta']} · {entry or 'sem opção'}")
        source=', '.join(data['candidatos'][options[0]]) if len(options)==1 else '—'
        text.append(f"{i:02} · {status} · {label} · origem {source}")
        rows.append(f'<tr><th>{i:02}</th><td>{"<br>".join(refs)}</td><td>{label}</td><td>{status}</td><td>{source}</td></tr>')
    for j in data['referencias']:
        s=f"{j['pasta']} · {j['tipo']} · {j['largura']} × {j['altura']}"
        if 'divergencias' in j:
            s+=f" · {j['divergencias']} pixels divergentes"
        elif j['fora_das_imagens']:
            s+=f" · {j['fora_das_imagens']} pixels diferentes fora das imagens"
        elif j['tipo']=='prova':
            s+=' · sem conferência final'
        else:
            s+=' · apenas orientação'
        text.append(s)
    note='A igualdade da página não garante a identidade integral das fontes. Confira partes ocultas antes de mudar os recortes.'
    text.append(note)
    (out/'relatorio.txt').write_text('\n'.join(text)+'\n',encoding='utf-8')
    cards=''.join(f'<p>{escape(x)}</p>' for x in text[len(rows)+2:-1])
    page=f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rastro • {head}</title><style>
body{{font:16px/1.55 system-ui;background:#f4f4ee;color:#15212c;margin:auto;max-width:920px;padding:5%}}
h1{{font-size:clamp(32px,6vw,56px);letter-spacing:-.05em;line-height:1.05;margin:24px 0}}
b{{color:#203cc3}}table{{border-collapse:collapse;width:100%;text-align:left;background:white}}
td,th{{padding:12px;border-bottom:1px solid #ddd;min-width:55px}}tr:first-child{{background:#232937;color:#fff}}
section{{overflow:auto}}aside{{margin:24px 0;padding:18px;background:#e2e7ff;border-left:4px solid #243ced}}p{{margin:8px 0}}
</style><b>SPHUNTER &nbsp; / &nbsp; RASTRO 2</b><h1>{head}</h1>
<p>{text[1]} · posições na ordem do primeiro SVG</p>
<section><table><tr><th>Posição</th><th>Por referência</th><th>Em comum</th><th>Resultado</th><th>Origem</th></tr>{''.join(rows)}</table></section>
<aside>{cards}</aside><p>{note}</p>
<p>As provas exatas precisam concordar. Em caso de empate, procure outro recorte. Em caso de conflito, confira os IDs e as versões do projeto ou procure um candidato que falta.</p>
<p>Os indícios listam até três sugestões pelo erro médio RGB em uma escala de 0 a 255. Menor é melhor. Eles nunca autorizam uma escolha.</p>
<p>A origem indica onde os mesmos pixels foram encontrados. Um documento pode conter imagens sem uso. O lote é numerado pela ordem dos nomes dos arquivos elegíveis.</p></html>'''
    (out/'relatorio.html').write_text(page,encoding='utf-8')
