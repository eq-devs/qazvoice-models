# stt-kk-tiny — Kazakh speech recognition, compact (optional)

| | |
|---|---|
| Files | `kk-ky.tzf`, `silero_vad.onnx` |
| Acoustic model | TinyASR `kk-ky` (INT4 Zipformer; Kazakh, Kyrgyz) by Telegram |
| Source | https://github.com/dkaraush/tinyasr (commit c2e03f2), https://huggingface.co/TelegramMessenger/TinyASR |
| License | Apache License 2.0, see `LICENSE` |
| Training data | Primarily YODAS v3 (https://huggingface.co/datasets/espnet/yodas3, ESPnet, CC BY 3.0) |
| Changes | None to the model; unpacked from gzip and compressed with zstd |
| Voice activity detector | Silero VAD — https://github.com/snakers4/silero-vad — MIT License, see `LICENSE-silero-vad` |

Writes punctuation, capitals and digits itself. Needs plugin 0.0.9 or newer.

Measured with the qazvoice engine: word error rate 7.9% on FLEURS Kazakh (856 recordings;
`stt-kk`: 7.0%) and 15.6% on Common Voice Kazakh (536; `stt-kk`: 11.4%).

Attribution:

> Speech recognition: TinyASR kk-ky by Telegram (Apache-2.0), trained primarily on YODAS v3 (ESPnet, CC BY 3.0). Voice activity detection: Silero VAD (MIT).
