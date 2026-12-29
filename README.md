# drivers-de-microfono-en-blood

El micrófono, para cualquier programa hecho en [Blood](https://blood-lang.org) 0.0.26. Todo en Blood: sin C, sin nada
que instalar y sin otros paquetes.

| Sistema | Con qué habla | Hace falta |
| --- | --- | --- |
| Linux | Con PulseAudio o PipeWire, por su socket | Que uno de los dos esté en marcha, como en casi todo escritorio |
| Windows | Con `winmm`, que viene en Windows | Nada |
| Mac | Con Audio Queues, que vienen en macOS | Nada |

Da muestras de 16 bits, un canal, a 16 000 por segundo si no se pide otra cosa: lo que esperan los programas que pasan
de voz a texto. El sistema convierte lo que haga falta.

## Usarlo

```sh
blood pkg add https://github.com/anartz/drivers-de-microfono-en-blood.git --branch main --name mic --allow-ffi --caps .Clock,.Env,.Fs,.Net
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
- Se oye el micrófono elegido en los ajustes del sistema. Si se desenchufa, `read` falla con `Lost`; en Mac, si queda
  otro micrófono, sigue con ese.

[`example`](example/main.blood) graba en un WAV: `blood run example.main -- 5 voz.wav`.

## Cuando algo va mal

| `mic.Error` | Qué pasa |
| --- | --- |
| `NoMicrophone` | No hay ningún micrófono |
| `NotAllowed` | El sistema, o la persona, no deja escuchar a este programa |
| `NoServer` | En Linux, no hay ni PipeWire ni PulseAudio |
| `Lost` | Se ha desenchufado, o el sistema de sonido ha parado: hay que cerrar y volver a abrir |
| `BadRate` | Se han pedido menos de 8000 muestras por segundo, o más de 48 000 |
| `Unsupported` | Un sistema sin micrófono, como WebAssembly |
| `System(n)` | Otra cosa, con el número que le da el sistema |

En Mac, la primera vez, el sistema pregunta a la persona. Si el programa es una aplicación con su carpeta `.app`, su
`Info.plist` necesita `NSMicrophoneUsageDescription`; si se arranca desde una terminal, el permiso es el de la terminal.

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

`mic.Fake.unplug()` lo desenchufa.

## Qué se ha probado

El 29 de diciembre de 2026, con un tono de 440 Hz por un micrófono virtual, y con lo grabado medido:

| Sistema | Dónde |
| --- | --- |
| Linux | Ubuntu 24.04, con PulseAudio 16.1 y con PipeWire 1.0.5 |
| Windows | Windows Server 2025, y Wine 9.0 |
| Mac | macOS 15, con Intel y con chip de Apple |

En los tres: grabar, no leer durante cuatro segundos sin perder nada, y abrir y cerrar 60 veces. Sin probar: una voz por
un micrófono físico, el aviso de permiso de macOS y un Mac que se queda sin ningún micrófono.

## Licencia

[MIT](LICENSE): cualquiera puede usarlo en su programa, también si es cerrado, conservando el aviso de la licencia.
