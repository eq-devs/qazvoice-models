# tts-kk — Kazakh text-to-speech voice

| | |
|---|---|
| Files | `voice.encoder.onnx`, `voice.decoder.onnx`, `voice.onnx.json` (v1: `voice.onnx`, `voice.onnx.json`) |
| Model | Piper voice `kk_KZ-issai-high` (VITS, ONNX export), 6 speakers, 22050 Hz |
| Training data | KazakhTTS / KazakhTTS2 corpus by ISSAI — Institute of Smart Systems and Artificial Intelligence, Nazarbayev University |
| Source | https://huggingface.co/rhasspy/piper-voices (kk/kk_KZ/issai/high; the repository is MIT, the voice's model card lists its data as CC BY 4.0) |
| License | Creative Commons Attribution 4.0 International (CC BY 4.0), see `LICENSE` |
| Changes | v2: the ONNX graph is cut into two files at the vocoder's input (text encoder, vocoder) and saved with ONNX Runtime's graph optimizations applied (`tool/split_voice.py`); the weights are unchanged and the two files together compute the same audio. v1: files renamed to `voice.onnx` / `voice.onnx.json`; content unchanged |

Required attribution (show it in your app, e.g. on an "About" or licenses screen). ISSAI
asks for the paper title, the authors and the organization:

> Kazakh voice: Piper `kk_KZ-issai-high`, trained on data from Mussakhojayeva, S., Janaliyeva, A., Mirzakhmetov, A., Khassanov, Y., Varol, H.A. (2021) "KazakhTTS: An Open-Source Kazakh Text-to-Speech Synthesis Dataset", Proc. Interspeech 2021, The Institute of Smart Systems and Artificial Intelligence (ISSAI), Nazarbayev University, Kazakhstan. CC BY 4.0. The ONNX file is split into two (text encoder and vocoder); the weights are unchanged.
