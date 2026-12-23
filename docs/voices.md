# Voices
<!-- agent-hint
covers: how the plugin selects a voice for a request, and the voices of the leader languages
source: ovos_tts_plugin_edge_tts/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: python.md, server.md
-->

This page tells you which voice speaks a sentence. It also lists the voices that the plugin knows.

## How the plugin selects a voice

The `VOICES` table in [`__init__.py`](../ovos_tts_plugin_edge_tts/__init__.py) maps a language tag to a list of Edge voices.

```mermaid
flowchart TD
    A[request] --> B{language in VOICES?}
    B -- no --> C[voice of the request, else the configured voice]
    B -- yes --> D{request voice in that list?}
    D -- yes --> E[request voice]
    D -- no --> F[first voice of the list]
```

*Diagram:* A language with no list keeps the voice. A language with a list keeps a voice only when the list holds it. If not, the first voice of the list speaks.

The source of the request voice depends on the caller.

| Caller | Request language | Request voice |
| :--- | :--- | :--- |
| OpenVoiceOS playback | the language of the session | the configured `voice` |
| `synth()` of the plugin base class | the `lang` argument, if present | the `voice` argument, else the configured `voice` |
| `get_tts()` or `stream_tts()` | the `lang` argument, if present | the `voice` argument only |

With `get_tts(..., lang="pt-PT")` and no `voice` argument, the first pt-PT voice speaks. This occurs even when the configured voice is a pt-PT voice.

The plugin standardizes the language tag and then looks for that tag in the table. It does not look for a close dialect. A tag with no region, such as `pt`, is not in the table, so it does not change the voice.

The plugin does not check a voice name against the table. A voice that is not in the table, such as `en-US-EmmaMultilingualNeural`, goes to the service when the request has no listed language.

A voice and a text in different languages can give no audio. The plugin then raises [`EdgeTTSNoAudioError`](python.md#errors).

## Voices by language

The first voice of a row is the voice that speaks when the plugin selects by language.

| Language | First voice | Other voices |
| :--- | :--- | :--- |
| pt-PT | `pt-PT-DuarteNeural` | `pt-PT-RaquelNeural` |
| pt-BR | `pt-BR-AntonioNeural` | `pt-BR-FranciscaNeural` |
| es-CO | `es-CO-GonzaloNeural` | `es-CO-SalomeNeural` |
| fr-FR | `fr-FR-DeniseNeural` | `fr-FR-EloiseNeural`, `fr-FR-HenriNeural` |
| it-IT | `it-IT-DiegoNeural` | `it-IT-ElsaNeural`, `it-IT-IsabellaNeural` |
| de-DE | `de-DE-AmalaNeural` | `de-DE-ConradNeural`, `de-DE-KatjaNeural`, `de-DE-KillianNeural` |
| nl-NL | `nl-NL-ColetteNeural` | `nl-NL-FennaNeural`, `nl-NL-MaartenNeural` |
| da-DK | `da-DK-ChristelNeural` | `da-DK-JeppeNeural` |
| kab | not supported | |
| hi-IN | `hi-IN-MadhurNeural` | `hi-IN-SwaraNeural` |
| bn-IN | `bn-IN-BashkarNeural` | `bn-IN-TanishaaNeural` |
| mwr | not supported | |

This command prints every language tag with its voices. Run it in the environment that has the plugin.

```bash
python -c 'from ovos_tts_plugin_edge_tts import VOICES
for lang, voices in VOICES.items(): print(lang, *voices)'
```

The `edge-tts` library has a command that lists the voices of the service.

```bash
edge-tts --list-voices
```

---
[Home](index.md) · [Next →](python.md)
