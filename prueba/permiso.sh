# Hace como que la persona aun no ha contestado al abrir: a la primera lectura ya ha dicho que si, y tiene que abrirse otra vez
python3 - <<'P'
p='src/mic.blood'; t=open(p).read(); a='return Line { pulse: [], queue: [mac_open(options.rate)?] }'; assert t.count(a)==1
open(p,'w').write(t.replace(a,'let q = mac_open(options.rate)?; q.answered = false; return Line { pulse: [], queue: [q] }'))
P
