#!/usr/bin/env python3
"""Cuts a Piper VITS voice (one ONNX graph) into the two files of `tts-kk` v2:

  voice.encoder.onnx   input, input_lengths, scales, sid -> z [1, C, frames], g [1, G, 1]
  voice.decoder.onnx   z, g -> output (audio, 256 samples per frame)

    tool/split_voice.py <voice.onnx> <out-dir>

The cut is at the vocoder's input, so both halves together compute exactly what
the original does. The vocoder (HiFi-GAN) is convolutional: run on a piece of
`z` with 16 frames of context on each side it gives the same samples as inside
the whole utterance, which lets the plugin play the start of a sentence while
the rest is still being computed.

Both files are saved with ONNX Runtime's graph optimizations up to
ORT_ENABLE_EXTENDED already applied (these are the same on every CPU), which
shortens loading on the phone. Run this with the OLDEST onnxruntime the plugin
ships (1.22, the Android AAR / iOS pod): a newer optimizer may write operators
an older runtime does not have.

Needs: onnx, onnxruntime, numpy. Checks its own output before it finishes.
"""
import json
import os
import shutil
import sys
import tempfile

import numpy as np
import onnx
import onnxruntime as ort
from onnx.utils import extract_model

HOP, CONTEXT = 256, 16


def cut_points(graph):
    """Names of the tensors entering the vocoder: (z, g)."""
    dec = [n for n in graph.node if n.name.startswith("/dec/")]
    made = {o for n in dec for o in n.output}
    inits = {i.name for i in graph.initializer}
    by_consumer = {}
    for n in dec:
        for i in n.input:
            if i and i not in made and i not in inits:
                by_consumer[n.name] = i
    try:
        return by_consumer["/dec/conv_pre/Conv"], by_consumer["/dec/cond/Conv"]
    except KeyError:
        sys.exit(f"not a multi-speaker Piper VITS export: vocoder inputs are {by_consumer}")


def rename(path, names):
    m = onnx.load(path)
    for n in m.graph.node:
        for i, x in enumerate(n.input):
            if x in names:
                n.input[i] = names[x]
        for i, x in enumerate(n.output):
            if x in names:
                n.output[i] = names[x]
    for v in list(m.graph.input) + list(m.graph.output) + list(m.graph.value_info):
        if v.name in names:
            v.name = names[v.name]
    onnx.save(m, path)


def optimize(src, dst):
    so = ort.SessionOptions()
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_EXTENDED
    so.optimized_model_filepath = dst
    ort.InferenceSession(src, so, providers=["CPUExecutionProvider"])


def session(path):
    so = ort.SessionOptions()
    so.intra_op_num_threads = 2
    return ort.InferenceSession(path, so, providers=["CPUExecutionProvider"])


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    z, g = cut_points(onnx.load(src, load_external_data=False).graph)
    enc, dec = os.path.join(out, "voice.encoder.onnx"), os.path.join(out, "voice.decoder.onnx")
    with tempfile.TemporaryDirectory() as tmp:
        e, d = os.path.join(tmp, "e.onnx"), os.path.join(tmp, "d.onnx")
        extract_model(src, e, ["input", "input_lengths", "scales", "sid"], [z, g], check_model=False)
        extract_model(src, d, [z, g], ["output"], check_model=False)
        rename(e, {z: "z", g: "g"})
        rename(d, {z: "z", g: "g"})
        optimize(e, enc)
        optimize(d, dec)
    shutil.copyfile(src + ".json", os.path.join(out, "voice.onnx.json"))

    # Check: without noise the network is deterministic, so the halves must
    # reproduce the original, and chunks with context must reproduce the whole.
    cfg = json.load(open(src + ".json"))
    ids = [1, 0]
    for p in list(cfg["phoneme_id_map"])[5:65]:
        ids += [cfg["phoneme_id_map"][p][0], 0]
    ids.append(2)
    whole, e, d = session(src), session(enc), session(dec)
    worst = 0.0
    for sid in range(max(1, cfg.get("num_speakers", 1))):
        feed = {
            "input": np.array([ids], np.int64),
            "input_lengths": np.array([len(ids)], np.int64),
            "scales": np.array([0, 1, 0], np.float32),
            "sid": np.array([sid], np.int64),
        }
        ref = whole.run(None, feed)[0].reshape(-1)
        zz, gg = e.run(None, feed)
        full = d.run(None, {"z": zz, "g": gg})[0].reshape(-1)
        frames = zz.shape[2]
        parts = []
        for a in range(0, frames, 40):
            b = min(frames, a + 40)
            lo, hi = max(0, a - CONTEXT), min(frames, b + CONTEXT)
            y = d.run(None, {"z": zz[:, :, lo:hi], "g": gg})[0].reshape(-1)
            parts.append(y[(a - lo) * HOP:(b - lo) * HOP])
        chunked = np.concatenate(parts)
        assert len(ref) == len(full) == len(chunked) == frames * HOP, (len(ref), len(full), len(chunked), frames)
        worst = max(worst, float(np.abs(ref - full).max()), float(np.abs(ref - chunked).max()))
    print(f"onnxruntime {ort.__version__}; largest difference from the original over all speakers: {worst:.2e}")
    if worst > 1e-3:
        sys.exit("the split voice does not reproduce the original")
    for f in (enc, dec):
        print(f"{f}: {os.path.getsize(f)} bytes")


if __name__ == "__main__":
    main()
