# drivers-de-microfono-en-blood

El micrófono, para cualquier programa hecho en [Blood](https://blood-lang.org) 0.0.29; también vale con la 0.0.26, la
0.0.27 y la 0.0.28. Todo en Blood: sin C, sin nada que instalar y sin otros paquetes. En Linux añade unos 8 KB al
programa.

| Sistema | Con qué habla | Hace falta |
| --- | --- | --- |
| Linux | Con PulseAudio o PipeWire, por su socket | Que uno de los dos esté en marcha, como en casi todo escritorio |
| Windows | Con `winmm`, que viene en Windows | Nada |
| Mac | Con Audio Queues, que vienen en macOS | Nada |

Da muestras de 16 bits, un canal, a 16 000 por segundo si no se pide otra cosa: lo que esperan los programas que pasan
de voz a texto. El sistema convierte lo que haga falta.

En la carpeta [`speech`](speech) hay otro paquete, aparte: [lo que se dice, en texto](#de-voz-a-texto), también en Blood
y sin salir del ordenador. Quien solo quiera el micrófono no se lo lleva.

## Usarlo

```sh
blood pkg add https://github.com/anartz/drivers-de-microfono-en-blood.git --branch main --name mic --allow-ffi --caps .Clock,.Env
```

`package.lock` apunta la versión exacta, y no cambia hasta que se pida con `blood pkg update mic`.

```blood
pub fn main() {
    provide { std.sys.Host, mic.System } {
        listen() catch { e => std.sys.Stdio.eprintln("$e") }
    }
}

fn listen() needs { mic.Mic } fails { mic.Error } {
    let m = mic.Mic.open(mic.Options {})?
    defer mic.Mic.close(move m)
    let heard = Vec.filled<i16>(1600, 0)
    loop {
        // Espera 100 ms como mucho, y dice cuántas muestras hay.
        let n = mic.Mic.read(mut m, mut heard, 100)?
        // heard[..n] es lo que se ha oído.
    }
}
```

- Con `0` en vez de `100`, `read` no espera nunca: sirve para mirar en cada fotograma de una ventana.
- Hay que leer a menudo: lo que se oye se guarda cinco segundos y, a partir de ahí, se pierde.
- Nunca se queda esperando más de lo que se le pide. Si el sistema de sonido se cuelga y no llega nada en cinco segundos,
  `read` falla con `Lost`.
- Se oye el micrófono elegido en los ajustes del sistema. Si se desenchufa, `read` falla con `Lost`; en Mac, si queda
  otro micrófono, sigue con ese.

[`example`](example/main.blood) graba en un WAV: `blood run example.main -- 5 voz.wav`.

## Cuando algo va mal

| `mic.Error` | Qué pasa |
| --- | --- |
| `NoMicrophone` | No hay ningún micrófono |
| `NotAllowed` | El sistema, o la persona, no deja escuchar a este programa |
| `NoServer` | En Linux, no hay ni PipeWire ni PulseAudio |
| `Lost` | Se ha desenchufado, o el sistema de sonido ha parado o se ha colgado: hay que cerrar y volver a abrir |
| `BadRate` | Se han pedido menos de 8000 muestras por segundo, o más de 48 000 |
| `Unsupported` | Un sistema sin micrófono, como WebAssembly |
| `System(n)` | Otra cosa, con el número que le da el sistema |

En Mac, la primera vez, el sistema pregunta a la persona. Hasta que contesta, `mic.Mic.asking(m)` es verdad y solo llega
silencio: lo que se lea mientras tanto no cuenta como oído. Si dice que no, `read` falla con `NotAllowed`. Si el programa
es una aplicación con su carpeta `.app`, su `Info.plist` necesita `NSMicrophoneUsageDescription`; si se arranca desde una
terminal, el permiso es el de la terminal.

## Probar un programa sin micrófono

`mic.Fake` oye lo que le diga la prueba:

```blood
test "se oye lo que se dice" {
    provide { mic.Fake } {
        mic.Fake.hear([100, -100])
        // aquí, lo que usa el micrófono
    }
}
```

`mic.Fake.unplug()` lo desenchufa. `mic.Fake.ask()` hace como que el sistema pide permiso, y `mic.Fake.answer(false)`, como
que la persona dice que no.

## De voz a texto

`speech` escribe lo que se va diciendo con [Whisper](https://github.com/openai/whisper), el modelo abierto de OpenAI, que
sabe español y otros 98 idiomas. No sale nada a internet, y no lleva dentro ni C ni otros paquetes. No necesita `mic`:
le vale cualquier sonido de 16 000 muestras por segundo.

```sh
blood pkg add https://github.com/anartz/drivers-de-microfono-en-blood.git --branch main --path speech --name speech --caps .Fs,.Scheduler
```

```blood
let model = speech.Model.open("ggml-small-q8_0.bin")?
defer speech.Model.close(move model)

// Un sonido entero:
let heard = model.hear(sound, speech.Options { language: .Some("es") })
// heard.text

// O lo que se está diciendo ahora mismo:
let d = speech.Dictation.new(speech.Options { language: .Some("es") })
d.listen(heard[..n])
if d.next() is .Some(p) { d.wrote(p, model.hear(p.sound, p.options)) }
// d.text() crece mientras se habla, y se corrige sola hasta que la frase acaba
```

[`dictate`](dictate/main.blood) es un dictado entero, con el micrófono: escucha y escribe a la vez, sin perder lo que se
dice mientras piensa. Se prueba con `blood run dictate.main --release -- ggml-small-q8_0.bin es`.

El modelo es un archivo aparte, que hay que bajar: los de whisper.cpp que saben varios idiomas, enteros (`f16`) o
comprimidos a un byte (`q8_0`), de <https://huggingface.co/ggerganov/whisper.cpp>.

| Modelo | Ocupa | Una frase de 4 s | Palabras mal, de 210 |
| --- | --- | --- | --- |
| `ggml-base-q8_0.bin` | 82 MB | 0,6 s | 27 |
| `ggml-small-q8_0.bin` | 264 MB | 1,9 s | 25 |

Medido en un procesador de cuatro núcleos a 2,6 GHz con 16 frases en español sobre programación, leídas por dos voces
de ordenador. Son voces difíciles, así que sirve para comparar y no dice cuánto falla con una persona. Con unas palabras
de las que se suelen decir en `Options.before` bajan los fallos: a 19 y 18 en esa misma prueba.

- Con ruido y sin nadie hablando, Whisper se inventa frases: `Dictation` las reconoce y no las escribe.
- El archivo se usa donde está, sin copiarlo: el sistema trae cada trozo cuando hace falta.
- Va en cualquier procesador de 64 bits, y más deprisa con AVX2.

## Qué se ha probado

El 29 de diciembre de 2026, con un tono de 440 Hz por un micrófono virtual, y con lo grabado medido:

| Sistema | Dónde |
| --- | --- |
| Linux | Ubuntu 24.04, con PulseAudio 16.1 y con PipeWire 1.0.5 |
| Windows | Windows Server 2025, y Wine 9.0 |
| Mac | macOS 15, con Intel y con chip de Apple |

En los tres: grabar, no leer durante cuatro segundos sin perder nada, abrir y cerrar 60 veces, y dos a la vez. En Linux,
además, sin micrófono, sin servidor de sonido, con el micrófono quitado a mitad y con el servidor colgado; en Windows,
con el micrófono prohibido en los ajustes de privacidad. Sin probar: una voz por un micrófono físico, el aviso de
permiso de macOS (solo se ha imitado que la persona dice que sí) y un Mac que se queda sin ningún micrófono.

`speech`, en Linux: con frases en español por un micrófono virtual, y con ruido, teclas y un zumbido. Los modelos eran los
mismos pesos, convertidos aquí a ese formato: falta probar el archivo tal como se baja.

## Licencia

[MIT](LICENSE): cualquiera puede usarlo en su programa, también si es cerrado, conservando el aviso de la licencia.
