#!/usr/bin/env bash
# Rastro 2. Trabalha em diretório privado. Só publica cópias após a conferência.
set -euo pipefail
umask 077
export PYTHONDONTWRITEBYTECODE=1
root=$(dirname "$(realpath -- "$0")")
ajuda() {
    cat <<'FIM'
Uso: bash rastro.sh --lote pasta --saida pasta-nova --prova arte.svg prova.png
        [--prova variante.svg variante.png] [--acervo antigo.pdf|slides.pptx|slides.odp]
        [--indicio variante.svg miniatura.jpg]
A primeira prova define o projeto. Imagens comuns têm o mesmo id nos SVGs.
JPEG serve apenas para orientar a revisão. Código 4 indica pendência documentada.
FIM
}
falhar() { printf 'Rastro · %s\n' "$*" >&2; exit 2; }
(( $# )) || { ajuda; exit 2; }
lote='' saida='' provas=0
args=()
while (( $# )); do
    case $1 in
        --lote|--saida)
            (( $# >= 2 )) || falhar "Falta uma pasta."
            if [[ $1 == --lote ]]; then lote=$2; else saida=$2; fi
            shift 2 ;;
        --acervo)
            (( $# >= 2 )) || falhar 'Falta o documento.'
            doc=$(realpath -e -- "$2") || falhar "Documento indisponível."
            args+=("$1" "$doc"); shift 2 ;;
        --prova|--indicio)
            (( $# >= 3 )) || falhar 'Informe SVG e referência juntos.'
            if [[ $1 == --prova ]]; then provas=$((provas+1)); fi
            modelo=$(realpath -e -- "$2") || falhar "SVG indisponível."
            prova=$(realpath -e -- "$3") || falhar "Referência indisponível."
            args+=("$1" "$modelo" "$prova"); shift 3 ;;
        -h|--help) ajuda; exit 0 ;;
        *) falhar 'Opção inválida. Consulte --help.' ;;
    esac
done
[[ -d $lote && -n $saida && $provas -gt 0 ]] || falhar 'Informe --lote, --saida e pelo menos uma --prova.'
[[ ! -e $saida && ! -L $saida ]] || falhar 'A saída já existe. Escolha outro nome.'
for dep in python3 inkscape timeout; do command -v "$dep" >/dev/null || falhar "Instale $dep."; done
python3 -c 'import sys, PIL; assert sys.version_info >= (3,10)' 2>/dev/null || falhar 'Requer Python 3.10+ com Pillow.'
lote=$(realpath -e -- "$lote")
pai=$(realpath -e -- "$(dirname -- "$saida")")
saida="$pai/$(basename -- "$saida")"
work=$(mktemp -d -- "$pai/.rastro.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
cd -- "$work"
mkdir privado resultado
export INKSCAPE_PROFILE_DIR="$work/privado/perfil" XDG_CACHE_HOME="$work/privado/cache" XDG_DATA_HOME="$work/privado/dados"
motor() { python3 "$root/lib/motor.py" "$@"; }
renderizar() {
    local largura=$1
    shift
    timeout 240s inkscape --export-area-page --export-width="$largura" --export-type=png "$@" >tela 2>avisos ||
        falhar 'O Inkscape não concluiu a renderização. Confira a instalação e o SVG.'
}
motor preparar --lote "$lote" "${args[@]}"
while read -r id largura; do
    printf 'Analisando a referência %s…\n' "$id"
    renderizar "$largura" "$id"/{base,sonda-*,teste-*}.svg </dev/null
    motor medir "$id"
done < etapas
motor cruzar
if [[ -f pronto ]]; then
    while read -r id largura; do
        renderizar "$largura" "$id/final.svg" </dev/null
    done < conferir
fi
motor concluir
(cd privado && bash "$root/lib/sistema.sh" && mv relatorio.txt ../resultado/sistema.txt)
# -n evita sobrescrever se outro processo criar o destino durante a busca.
mv -nT -- resultado "$saida"
[[ ! -e resultado ]] || falhar 'A saída ficou ocupada durante a operação.'
cat "$saida/relatorio.txt"
[[ -f "$saida/recuperado.svg" ]] || exit 4
