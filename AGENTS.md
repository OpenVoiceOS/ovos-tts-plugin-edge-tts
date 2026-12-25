# ovos-tts-plugin-edge-tts

An OpenVoiceOS streaming TTS plugin. It wraps the `edge-tts` library, which uses the Microsoft Edge online voices with no API key.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_tts_plugin_edge_tts/__init__.py` | the whole plugin: `VOICES`, `EdgeTTSPlugin(StreamingTTS)`, `EdgeTTSNoAudioError` |
| `ovos_tts_plugin_edge_tts/version.py` | the version block, which the release workflows write |
| `pyproject.toml` | dependencies and the `opm.tts` entry point `ovos-tts-plugin-edge-tts` |
| `test/` | unit tests with a fake `edge_tts.Communicate` or a fake `stream_tts`, with no network |
| `test/end2end/` | TTS to STT intelligibility test, which needs the network |
| `Dockerfile`, `docker-compose.yml` | the plugin behind `ovos-tts-server` on port 9666 |
| `docs/` | user documentation and `docs/check_examples.py`, which compares it with the source |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test --ignore=test/end2end   # build-tests.yml
.venv/bin/pytest test/end2end/test_tts_intelligibility.py   # tts-intelligibility.yml
ruff check .   # lint.yml, report only
python3 docs/check_examples.py   # documentation against the source
```

`build-tests.yml` runs the unit tests against the built wheel.
`tts-intelligibility.yml` sets `TTS_MAX_WER` to `0.5`.

## Rules that the workflows and tests enforce

- `opm-check.yml` loads the plugin entry points on each pull request.
- `license_check.yml` excludes `edge-tts` from the license check. A new dependency must pass that check.
- `pip_audit.yml`, `repo-health.yml` and `release-preview.yml` run on pull requests to `dev`.

The unit tests require this behaviour.

- A refused request raises `EdgeTTSNoAudioError` and leaves no file (`test/test_no_audio.py`).
- A request `lang` replaces a configured voice of another language (`test/test_voice_resolution.py`).
- `get_tts` works inside a running event loop (`test/test_get_tts_loop_safe.py`).

## Releases

A merged pull request on `dev` publishes an alpha (`release_workflow.yml`). It publishes no alpha when it changes only documentation. It publishes no alpha when `allcontributors[bot]` or `pre-commit-ci[bot]` opened it. A Python file in `docs/` is not documentation for this rule. A push to `master` publishes a stable release (`publish_stable.yml`). Do not edit `version.py`.

## Docs

When you change `VOICES`, a configuration key, a method signature, the `Dockerfile` or `docker.yml`, run `python3 docs/check_examples.py`.
