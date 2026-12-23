# Python use
<!-- agent-hint
covers: the public methods of EdgeTTSPlugin, streaming, errors and the audio format
source: ovos_tts_plugin_edge_tts/__init__.py, test/test_voice_resolution.py, test/test_no_audio.py
generated: no
verify: python3 docs/check_examples.py
see: voices.md
-->

This page is for a program that calls the plugin directly. Each example needs network access.

## Streaming

`stream_tts()` is an asynchronous generator. It gives the MP3 audio in chunks as the service sends them.

```python
import asyncio

from ovos_tts_plugin_edge_tts import EdgeTTSPlugin


async def main():
    tts = EdgeTTSPlugin(config={})
    with open("marhaba.mp3", "wb") as f:
        async for chunk in tts.stream_tts("مرحبا", lang="ar-SA"):
            f.write(chunk)


asyncio.run(main())
```

The request has the language `ar-SA` and no voice, so the first `ar-SA` voice speaks.

## Methods

| Member | What it does |
| :--- | :--- |
| `EdgeTTSPlugin(config=...)` | Makes the engine. `config` holds the [configuration keys](../README.md#configuration). |
| `get_tts(sentence, wav_file, lang=None, voice=None, rate=None)` | Writes the audio to `wav_file` and returns `(wav_file, None)`. |
| `stream_tts(sentence, voice=None, rate=None, lang=None)` | Gives chunks of MP3 audio. |
| `available_languages` | The set of standardized language tags of the voice table. |

The file that `get_tts()` writes holds MP3 audio, whatever the name of the file. `get_tts()` collects the full audio before it writes the file.

You can call `get_tts()` while an event loop runs in the same thread. It then does the synthesis in a second thread. The call still blocks until the audio is complete.

## Errors

`EdgeTTSNoAudioError` is a subclass of `RuntimeError`. The plugin raises it in two cases.

- The stream of the service ends with no audio data.
- The `edge-tts` library raises its `NoAudioReceived` exception.

`get_tts()` writes no file in these cases.

```python
from ovos_tts_plugin_edge_tts import EdgeTTSNoAudioError, EdgeTTSPlugin

tts = EdgeTTSPlugin(config={})
try:
    tts.get_tts("hello world", "hello.mp3")
except EdgeTTSNoAudioError as err:
    print(err)
```

With `stream_tts()`, the error comes at the end of the stream. A file that you opened before the stream stays empty.

Other errors of `edge-tts` reach the caller without a change.

## Keys of the plugin base class

`ovos-plugin-manager` reads more keys from the same configuration block.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `enable_cache` | `true` | `synth()` uses the audio in the cache for a repeated sentence. |
| `enable_streaming` | not set | OpenVoiceOS playback plays the audio while it arrives. |
| `play_args` | not set | The player command for `enable_streaming`. |

With no `play_args`, the streaming player is the first of `ffplay`, `paplay` and `aplay` on the system. The player must decode MP3 from standard input.

The cache key holds the sentence, the voice and the language, but not the rate. A `synth()` call with a different `rate` can return the earlier audio. Set `enable_cache` to `false` to prevent this.

---
[← Prev](voices.md) · [Home](index.md) · [Next →](server.md)
