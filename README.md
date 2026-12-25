# ovos-tts-plugin-edge-tts
<!-- agent-hint
covers: what the plugin does, how to install and configure it, and one Python example
source: ovos_tts_plugin_edge_tts/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) text-to-speech (TTS) plugin speaks with Microsoft Edge neural voices, through the [edge-tts](https://github.com/rany2/edge-tts) library. It sends each sentence to a Microsoft online service, so it needs network access. It needs no API key.

## Install

The stable release requires an `ovos-plugin-manager` older than 2.0, so install the prerelease.

```bash
uv pip install --prerelease=allow ovos-tts-plugin-edge-tts
```

Run the command in the environment that runs OpenVoiceOS. Then restart OpenVoiceOS.

`ovos-audio` also needs an audio player to load this plugin. Install `ffplay`, `paplay` or `aplay`, or set the [`play_args` key](docs/python.md#keys-of-the-plugin-base-class).

## Configuration

Add this to `~/.config/mycroft/mycroft.conf`.

```json
{
  "tts": {
    "module": "ovos-tts-plugin-edge-tts",
    "ovos-tts-plugin-edge-tts": {
      "rate": "+0%"
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `voice` | `en-US-AriaNeural` | The Edge voice. The language of the request can replace it. |
| `rate` | `+0%` | The speech rate as a signed percentage. `+50%` is faster and `-20%` is slower. |

OpenVoiceOS sends a language with each sentence. When the plugin has voices for that language and `voice` is not one of them, the first of those voices speaks. This also applies to a voice that the plugin does not list, such as `en-US-EmmaMultilingualNeural`. [Voices](docs/voices.md) gives the rules.

When the service sends no audio, the plugin raises `EdgeTTSNoAudioError`. When synthesis raises an error, `ovos-audio` speaks with the engine in `tts.fallback_module`, if you set one.

## Example

This code needs network access.

```python
from ovos_tts_plugin_edge_tts import EdgeTTSPlugin

tts = EdgeTTSPlugin(config={"voice": "en-GB-SoniaNeural"})
path, phonemes = tts.get_tts("hello world", "hello.mp3")
print(path, phonemes)
```

```text
hello.mp3 None
```

The file holds MP3 audio. The plugin returns no phonemes.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voices](docs/voices.md) | how the plugin selects a voice, and the voices by language |
| [Python use](docs/python.md) | the methods, streaming and errors |
| [HTTP server container](docs/server.md) | the container image that serves the plugin over HTTP |
| [Technical manual: TTS plugins](https://openvoiceos.github.io/beta-technical-manual/tts-plugins/) | how TTS works in OpenVoiceOS and how to change the voice |

## Credits

The [edge-tts](https://github.com/rany2/edge-tts) project by rany2 supplies the client for the Microsoft service.

## License

The plugin has the [Apache License 2.0](LICENSE.txt). The `edge-tts` library has its own license.
