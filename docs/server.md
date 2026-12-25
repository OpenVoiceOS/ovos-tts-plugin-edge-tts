# HTTP server container
<!-- agent-hint
covers: the container image that runs the plugin with ovos-tts-server, its build argument, port and requests
source: Dockerfile, docker-compose.yml, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: voices.md
-->

This page tells you how to run the plugin as an HTTP service. The image holds the plugin and [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server). The container needs network access to reach the Microsoft service.

## Run the image

```bash
docker run -p 9666:9666 ghcr.io/openvoiceos/ovos-tts-plugin-edge-tts:dev
```

Then send a request.

```bash
curl "http://localhost:9666/synthesize/hello%20world?lang=en-US" --output hello.mp3
```

The `docker` workflow publishes the `dev` tag from the `dev` branch.

## Requests

| Path | Input |
| :--- | :--- |
| `/status` | none. It reports the plugin, the languages and the default voice. |
| `/synthesize/{text}` | URL-encoded text in the path. |
| `/v2/synthesize` | the `utterance` query parameter. |

Both synthesis paths accept the `lang`, `voice` and `rate` query parameters. They return the MP3 file of the plugin. Encode `+` in a rate as `%2B`.

```bash
curl "http://localhost:9666/v2/synthesize?utterance=hello%20world&voice=en-GB-SoniaNeural&rate=%2B25%25" --output hello.mp3
```

A `lang` parameter can replace the voice. See [how the plugin selects a voice](voices.md#how-the-plugin-selects-a-voice).

The server also has routes that are compatible with other vendors, such as ElevenLabs under `/elevenlabs`. The `ovos-tts-server` project documents them.

The image starts the server with `--cache`. The cache key holds the text, the voice and the language, but not the rate. A request with a different `rate` can return the earlier audio. To prevent this, set `enable_cache` to `false` in your own configuration file.

## Change the voice

The build argument `EDGE_VOICE` sets the voice of the image. Its default is `en-US-AriaNeural`. Run this command in a clone of this repository.

```bash
docker build --build-arg EDGE_VOICE=ar-SA-HamedNeural -t edge-tts .
```

The image reads its configuration from `/home/ovos/.config/mycroft/mycroft.conf`. You can mount your own file at that path.

## Docker Compose

[`docker-compose.yml`](../docker-compose.yml) starts the service on port `9666` with a health check on `/status`. The file names the `latest` tag. The `docker` workflow does not publish `latest` from the `dev` branch. Change the tag to `dev`, or replace the `image` line with `build: .`.

---
[← Prev](python.md) · [Home](index.md)
