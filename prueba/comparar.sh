# comparar.sh PYTHON EJEMPLO TOCAR... : ocho veces, los dos grabadores a la vez
py=$1; ej=$2; shift 2
"$@" & T=$!; sleep 4
for i in 1 2 3 4 5 6 7 8; do
  $py prueba/otro.py otro$i.wav 2.5 & O=$!
  $ej 2 mio$i.wav 2>/dev/null; wait $O
done
$py prueba/cortes.py mio?.wav otro?.wav
kill $T 2>/dev/null; true
