# Otro grabador, PortAudio, para comparar: otro.py ARCHIVO SEGUNDOS
import sounddevice as sd,wave,sys
r=48000; out=[]; lost=0
with sd.RawInputStream(samplerate=r,channels=1,dtype='int16',blocksize=480,latency='high') as s:
    for _ in range(int(float(sys.argv[2])*100)):
        d,over=s.read(480); out.append(bytes(d)); lost+=over
w=wave.open(sys.argv[1],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(r); w.writeframes(b''.join(out)); w.close()
if lost: print('el otro grabador ha perdido',lost)
