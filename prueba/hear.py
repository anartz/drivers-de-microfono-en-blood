# Frecuencia y volumen de lo grabado
import wave,struct,sys,math
w=wave.open(sys.argv[1]); n=w.getnframes(); x=struct.unpack('<%dh'%n,w.readframes(n)); r=w.getframerate()
m=x[n//4:]
z=sum(1 for a,b in zip(m,m[1:]) if a<0<=b)/(len(m)/r)
jump=max((abs(b-a) for a,b in zip(m,m[1:])),default=0)
print(f"{n} muestras a {r}, tono {z:.1f} Hz, pico {max(map(abs,m))}, salto mayor {jump}")
