# qazvoice-models

Model files for the [`qazvoice`](https://github.com/eq-devs/qazvoice) Flutter plugin
(on-device Kazakh text-to-speech and speech recognition). The plugin downloads them on
demand; nothing here needs to be fetched by hand.

Each model is one GitHub Release. Every release contains the model files, its
`LICENSE` and an `ATTRIBUTION.md`. The `catalog` release holds `catalog.json`, the
list the plugin reads (sizes and SHA-256 of every file), and `catalog.json.sig`, its
Ed25519 signature. The plugin ignores a catalog whose signature does not match the key
built into it, and a downloaded catalog can only add newer model versions.

| id | release | size | contents | license |
|---|---|---|---|---|
| `tts-kk` | [`tts-kk-v2`](https://github.com/eq-devs/qazvoice-models/releases/tag/tts-kk-v2) | 128 MB (119 MB as .zst) | Piper `kk_KZ-issai-high` voice, 6 speakers, 22 050 Hz, as two files (text encoder + vocoder) so speech can start before a sentence is finished (plugin 0.0.5+). Older plugins use [`tts-kk-v1`](https://github.com/eq-devs/qazvoice-models/releases/tag/tts-kk-v1), the same voice in one file | CC BY 4.0 (ISSAI) |
| `stt-kk` | [`stt-kk-v1`](https://github.com/eq-devs/qazvoice-models/releases/tag/stt-kk-v1) | 196 MB (153 MB as .zst) | NVIDIA FastConformer kk-ru transducer (int8 ONNX) + Silero VAD | CC BY 4.0 + MIT |
| `stt-kk-giga` | [`stt-kk-giga-v1`](https://github.com/eq-devs/qazvoice-models/releases/tag/stt-kk-giga-v1) | 322 MB (253 MB as .zst) | GigaAM Multilingual CTC (int8) + Silero VAD, high accuracy (optional, plugin 0.0.4+) | MIT |
| `stt-kk-tiny` | [`stt-kk-tiny-v1`](https://github.com/eq-devs/qazvoice-models/releases/tag/stt-kk-tiny-v1) | 44 MB (39 MB as .zst) | TinyASR kk-ky (INT4 Zipformer) + Silero VAD, compact, punctuation included (optional, plugin 0.0.9+) | Apache-2.0, MIT |
| `punct-kk` | [`punct-kk-v1`](https://github.com/eq-devs/qazvoice-models/releases/tag/punct-kk-v1) | 114 MB (75 MB as .zst) | XLM-R punctuation + true-casing, pruned (optional) | Apache-2.0 |

Attribution texts for your app's licenses screen are in [`attribution/`](attribution)
and are also returned by `QazVoice.attributions` in the plugin.

## catalog.json

```json
{
  "schema": 1,
  "models": {
    "tts-kk": {
      "version": 2, "kind": "tts", "release": "tts-kk-v2",
      "license": "CC-BY-4.0", "attribution": "…", "minPlugin": "0.0.5",
      "files": [{"name": "voice.encoder.onnx", "size": 69465808, "sha256": "…"}],
      "mirrors": ["https://github.com/eq-devs/qazvoice-models/releases/download/{release}/{file}"]
    }
  }
}
```

Large files also have a zstd copy (`<name>.zst`, `zstd -19`) described by a `zst`
entry (`size`, `sha256`). Plugin 0.0.3+ downloads that copy, verifies it, unpacks it in
the background and verifies the result against the original `sha256`. Older plugins
ignore the field and download the original files, which stay in every release.

Mirror URLs are templates with `{id}`, `{version}`, `{release}` and `{file}`. Apps can
add their own mirrors (for example a company server) with `QazVoice.init(mirrors: …)`.

## Publishing a new model version

1. Put the files in a directory (plus `zstd -19 <file>` copies of the large ones), bump
   `version` and `release` for that model in `catalog.json`, fill in `size` / `sha256`
   (and the `zst` entries).
2. `tool/release.sh <id> <dir>` creates the release with the files, `LICENSE` and
   `ATTRIBUTION.md`.
3. `tool/release.sh catalog` re-uploads `catalog.json`.

Old releases are never deleted, so apps with an older plugin keep working. A plugin
skips a catalog entry whose `minPlugin` is newer than itself and stays with the
version in its own built-in catalog.

The two files of `tts-kk` v2 are made from the Piper voice with
`tool/split_voice.py <voice.onnx> <out-dir>` (needs `onnx` and `onnxruntime` 1.22, the
oldest runtime the plugin ships). The script checks that the two halves, and the
vocoder run in chunks, reproduce the original voice.

The files in this repository (catalog, scripts, docs) are Apache-2.0. The model files
carry their own licenses, listed above.
