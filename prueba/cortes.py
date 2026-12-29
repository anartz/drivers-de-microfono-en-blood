# Donde se corta un tono de 440 Hz: un seno cumple x[n+1] = 2cos(w)x[n] - x[n-1], y donde no, falta o sobra sonido
import wave,struct,sys,math
for f in sys.argv[1:]:
    w=wave.open(f); n=w.getnframes(); r=w.getframerate(); x=struct.unpack('<%dh'%n,w.readframes(n)); c=2*math.cos(2*math.pi*440/r)
    cut=[]
    for i in range(1,n-1):
        if abs(x[i+1]-c*x[i]+x[i-1])>300 and (not cut or i-cut[-1][1]>r//200): cut.append([i,i])
        elif cut and abs(x[i+1]-c*x[i]+x[i-1])>300: cut[-1][1]=i
    ms=[round(a*1000/r) for a,_ in cut]; quiet=sum(1 for v in x if abs(v)<3)*1000//r
    print(f"{f}: {n*1000//r} ms, {len(cut)} cortes, a los {ms[:12]} ms; en silencio {quiet} ms")
