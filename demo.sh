#!/usr/bin/env bash
# Cinco passos da apresentação. Nenhuma edição no lote original.
set -euo pipefail
umask 077
cd -- "$(dirname "$(realpath -- "$0")")"
saida=${1:-demonstracao}
mkdir -- "$saida"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
for x in exemplo/lote/*.png; do
    if [[ $x != */item-17.png ]]; then cp -- "$x" "$tmp/"; fi
done
cartaz=(--prova exemplo/cartaz.svg exemplo/prova.png)
ingresso=(--prova exemplo/ingresso.svg exemplo/ingresso.png)
ensaio() {
    local nome=$1 esperado=$2 pasta=$3 rc=0
    shift 3
    echo "── $nome ──"
    bash rastro.sh --lote "$pasta" --saida "$saida/$nome" "$@" || rc=$?
    [[ $rc == "$esperado" ]] || { echo "Código inesperado ($rc)." >&2; exit 1; }
}
ensaio 01-cartaz 4 exemplo/lote "${cartaz[@]}"
ensaio 02-ingresso 4 exemplo/lote "${ingresso[@]}"
ensaio 03-cruzamento 0 exemplo/lote "${cartaz[@]}" "${ingresso[@]}"
ensaio 04-sem-original 4 "$tmp" "${cartaz[@]}" "${ingresso[@]}"
ensaio 05-resgate 0 "$tmp" "${cartaz[@]}" "${ingresso[@]}" --acervo exemplo/arquivo.pdf
