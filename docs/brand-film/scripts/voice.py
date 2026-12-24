"""Render a dry bilingual narration stem and synchronized WebVTT, entirely offline.

Place the three files listed in audio/voice-notes.md in .voice/ first.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".voice"
OUT = ROOT / "audio"
SR = 48000
MODEL = "kokoro-v1.1-zh.onnx"
VOICES = "voices-v1.1-zh.bin"
HASHES = {
    MODEL: "859f9ded9f53be16c24857cdab3254a45da53c3afd5ba6ef134c7de3f822e326",
    VOICES: "14cb6186c99e4f6016871405f62046c5df863ae27465cbdc4ee08be7dd703acd",
    "config.json": "bc333efa5ce4ceff433c8c8e5d027a1eca0166001e4e4a62bea2d26ff7a46890",
}
# Each entry is the first audible instant, its delivery rate, and the edit boundary.
CUES = (
    (0.80, .79, 6.0),
    (7.75, .75, 13.0),
    (13.12, .84, 16.25),
    (16.38, .85, 20.0),
    (21.64, .75, 28.0),
    (29.30, .79, 36.0),
    (38.06, .73, 44.0),
    (45.97, .72, 52.0),
    (52.60, .76, 55.65),
    (55.90, .73, 60.0),
)

# Manually scored in Kokoro 1.1's phoneme alphabet. Explicit tones disambiguate
# 生长 (zhǎng), 重新 (chóng), 好奇心 (hào), and the tone change in 下一页.
PHONES = (
    "我3/ㄒ阳1ㄒ阴4, ㄒ阳2ㄈㄚ3/ㄅㄨ2ㄅㄧ4/言2ㄓㄜ5/ㄐㄧ4ㄉ应4/ㄉㄜ5/ㄈㄤ1ㄒ阳4/ㄕㄥ1ㄓㄤ3.",
    "ㄊㄚ1/ㄎㄜ3ㄋㄥ2/ㄘㄤ2ㄗㄞ4/ㄧ4ㄅㄣ3/ㄕㄨ1/ㄉㄜ5/ㄅ言1元2,",
    "ㄧ4ㄓㄤ1/ㄙ为2ㄕㄡ3/ㄒㄝ3ㄒ压4/ㄉㄜ5/ㄓ十3ㄆ言4,",
    "ㄏ我4/ㄧ2ㄍㄜ5/ㄕㄤ4为4/ㄏ为2ㄉㄚ2/ㄉㄜ5/文4ㄊㄧ2/ㄌㄧ3.",
    "我3/ㄕㄡ1ㄐㄧ2/ㄌ应2ㄍㄢ3, ㄒㄝ3ㄒ压4/ㄋ言4ㄊㄡ5, ㄗㄞ4/ㄔ中2ㄒ阴1/ㄆㄞ2ㄌㄝ4.",
    "ㄖㄤ4/文2ㄗㄭ4/ㄊ中1ㄒ阳4/ㄊㄨ2ㄒ阳4, ㄖㄤ4/ㄏㄠ4ㄑㄧ2ㄒ阴1/ㄅ言4ㄔㄥ2/ㄔ王4ㄗㄠ4.",
    "ㄓㄜ4ㄌㄧ3/ㄇㄟ2又3/ㄅ要1ㄓ文3/ㄉㄚ2ㄢ4,",
    "ㄓ十2又3/ㄅㄨ2ㄉ万4/ㄉㄚ3ㄎㄞ1/ㄉㄜ5/ㄒ压4ㄧ2ㄝ4.",
    "ㄓㄜ4ㄌㄧ3/ㄕ十4 slˈæntᵻd bˈʊkʃˌɛlf.",
    "kˈip ɪksplˈɔɹɪŋ… kˈip ɹˈIɾɪŋ.",
)


def load_engine():
    for file, expected in HASHES.items():
        with (CACHE / file).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected release file: {file}")
    config = json.loads((CACHE / "config.json").read_text(encoding="utf-8"))
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 3
    engine = ort.InferenceSession(str(CACHE / MODEL), opts, providers=["CPUExecutionProvider"])
    return engine, config["vocab"]


def speak(engine, vocab, style, phones, speed):
    ids = [vocab[p] for p in phones]
    data = {
        engine.get_inputs()[0].name: np.array([[0, *ids, 0]], np.int64),
        "style": style[len(ids)].reshape(1, 256),
        "speed": np.array([speed], np.float32),
    }
    return engine.run(None, data)[0].reshape(-1)


def stamp(t):
    seconds, ms = divmod(round(1000 * t), 1000)
    return f"00:{seconds // 60:02d}:{seconds % 60:02d}.{ms:03d}"


def rms(a):
    return np.sqrt(np.mean(a * a))


def prepare(take):
    # Slightly lower the register (~35 cents) as the 24 kHz source is resampled.
    audio = signal.resample_poly(take.astype(float), 100, 49)
    hp = signal.butter(2, 68, btype="highpass", fs=SR, output="sos")
    audio = signal.sosfilt(hp, audio)
    active = np.flatnonzero(abs(audio) > 0.006)
    start, end = int(active[0]), int(active[-1])
    preroll = min(start, round(0.12 * SR))
    postroll = min(len(audio) - end, round(0.18 * SR))
    audio *= 10 ** (-19.0 / 20) / rms(audio[start:end])
    audio = audio[start - preroll:end + postroll]
    audio[:preroll] *= np.sin(np.linspace(0, np.pi / 2, preroll)) ** 2
    audio[-postroll:] *= np.cos(np.linspace(0, np.pi / 2, postroll)) ** 2
    return audio, preroll, (end - start) / SR


def main():
    engine, vocab = load_engine()
    with np.load(CACHE / VOICES, allow_pickle=False) as bank:
        style = .40 * bank["zf_094"] + .35 * bank["zf_027"] + .25 * bank["af_sol"]
    words = (ROOT / "voiceover.zh-CN.txt").read_text(encoding="utf-8").strip().split("\n\n")
    stem = np.zeros(60 * SR)
    subs = ["WEBVTT"]
    for text, phones, (start, speed, cut) in zip(words, PHONES, CUES, strict=True):
        take = speak(engine, vocab, style, phones, speed)
        clip, lead, length = prepare(take)
        stop = start + length
        if stop > cut:
            raise ValueError(f"Cue extends beyond scene at {stop:.3f}s")
        i = round(start * SR) - lead
        stem[i:i + len(clip)] += clip
        cue = f"{stamp(start - .07)} --> {stamp(min(stop + .25, cut - .03))}"
        print(cue, text, flush=True)
        subs.append(f"{cue}\n{text}")
    stem *= min(1., 10 ** (-3 / 20) / np.max(abs(stem)))
    print(f"RMS {20 * np.log10(rms(stem)):.2f} dBFS; peak {20 * np.log10(abs(stem).max()):.2f} dBFS")
    OUT.mkdir(exist_ok=True)
    wavfile.write(OUT / "voiceover.wav", SR, np.round(stem * 32767).astype("<i2"))
    (OUT / "zh-CN.vtt").write_text("\n\n".join(subs) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
