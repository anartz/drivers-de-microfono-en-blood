# Micrófono en Blood: qué existe

Revisado el 29 de diciembre de 2026, para poder hablarle al asistente de
[Fleam](https://github.com/anartz/Blood-Ide). Aquí no hay código de otros: solo enlaces y lo que se vio en ellos.

## En Blood

- El paquete oficial `audio` procesa sonido y lee y escribe WAV, pero no abre ningún dispositivo.
- Está pedido en el [issue 610](https://github.com/anomalyco/blood/issues/610), abierto.
- Hay una serie de PR abiertos, sin fusionar, de un colaborador de Blood:

| PR | Qué añade | Versión vista |
| --- | --- | --- |
| [844](https://github.com/anomalyco/blood/pull/844) | El contrato `audio.io`, en Blood puro | `89345185` |
| [1188](https://github.com/anomalyco/blood/pull/1188) | La base nativa, en C | `1d0dcbca` |
| [1348](https://github.com/anomalyco/blood/pull/1348) | Linux, con ALSA | `8df8cd85` |
| [1559](https://github.com/anomalyco/blood/pull/1559) | Mac, con CoreAudio y AVFoundation | `b74c3686` |
| [1681](https://github.com/anomalyco/blood/pull/1681) | Windows, con WASAPI | `303a74e3` |

## En la comunidad

| Proyecto | Cómo oye el micrófono | Sistemas | Licencia | Versión vista |
| --- | --- | --- | --- | --- |
| [bloodtype](https://github.com/leyscore/bloodtype) | C propio: PulseAudio, waveIn, AudioToolbox | Linux, Windows, Mac | GPL v3 o posterior | `ddab70c0` |
| [blood-dictation](https://github.com/medellin17/blood-dictation) | ALSA, llamada desde Blood sin C | Linux | MIT | `653743ef` |
| [bloody_voice](https://github.com/aswin402/bloody_voice) | Arranca `parec`, `arecord` o `ffmpeg` | Según el programa | MIT | `00158ce2` |
| [BloodRec](https://github.com/LuizAugustoFH-77/BloodRec) | C propio | Windows | No se vio ninguna | `1bce78cc` |

De voz a texto, `bloodtype` lleva un motor escrito en Blood (`dictation/ears`) que funciona sin internet una vez descargado
el modelo. Palabras mal en español de cada 100, según su autor: 4,4 con TinyASR (30 a 40 MB), 3,2 con Parakeet v3 y 2,5 con
Parakeet Ultra (unos 485 MB).

## Avisos del issue 610

- **Linux:** `snd_pcm_hw_params` puede quedarse esperando para siempre con PipeWire si nada conecta el flujo.
- **Linux:** tras tres segundos sin leer, ALSA devolvió dos segundos de sonido y ningún error por el que se perdió.
- **Windows:** el aviso de WASAPI puede seguir puesto por un paquete ya leído.
- **Windows:** en un portátil, los primeros 500 ms fueron silencio.

## En Fleam

- No tiene nada de audio (visto en `b3361656`).
- Al asistente le manda texto (`Chat.speak`, en `ide/agent.blood`): basta con poner en su caja lo que se ha dicho.
- Llama a las funciones de cada sistema desde Blood, sin archivos C propios.
- En Mac haría falta el permiso de micrófono en `scripts/mac/Info.plist`.

## Comprobado y sin comprobar

- Compila en Linux el C de `bloodtype` y el del PR 1348.
- No se ha grabado con ningún micrófono, ni se ha probado ninguno de los proyectos en marcha.
