"""Original ambient bed, synthesised per video: low drone, singing-bowl strikes on each scene change, room tail."""
import hashlib, wave
import numpy as np

SR = 44100
ROOTS = [55.0, 61.74, 65.41, 73.42]  # A1 B1 C2 D2


def _bowl(f, dur=7.0, gain=0.5):
    n = int(SR * dur)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for ratio, amp, dec in [(1, 1.0, 3.2), (2.71, 0.45, 2.2), (5.43, 0.22, 1.3), (8.9, 0.1, 0.8)]:
        det = 1 + 0.0009 * np.sin(2 * np.pi * 0.3 * t)  # slow shimmer
        out += amp * np.sin(2 * np.pi * f * ratio * det * t) * np.exp(-t / dec)
    out *= np.minimum(t / 0.012, 1.0)
    return gain * out / np.max(np.abs(out))


def _reverb(x, seconds=3.2, wet=0.38, seed=7):
    rng = np.random.default_rng(seed)
    n = int(SR * seconds)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * 0.7))
    ir = np.cumsum(ir)  # integrate = darker tail
    ir -= np.convolve(ir, np.ones(400) / 400, mode="same")
    ir /= np.max(np.abs(ir))
    L = len(x) + n
    N = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[: len(x)]
    y /= max(1e-9, np.max(np.abs(y)))
    return (1 - wet) * x + wet * y * np.max(np.abs(x))


def make(topic_id, duration, strikes, path):
    h = int(hashlib.sha256(topic_id.encode()).hexdigest(), 16)
    root = ROOTS[h % len(ROOTS)]
    n = int(SR * duration)
    t = np.arange(n) / SR
    rng = np.random.default_rng(h % 2**32)
    # drone: root, fifth, octave, minor-third colour; detuned pairs beat slowly
    drone = np.zeros(n)
    for ratio, amp, lfo in [(1, 0.55, 0.05), (1.5, 0.30, 0.07), (2, 0.28, 0.04), (2.4, 0.10, 0.09), (3, 0.08, 0.06)]:
        for det in (-0.35, 0.35):
            ph = rng.uniform(0, 6.28)
            drone += amp * np.sin(2 * np.pi * (root * ratio + det) * t + ph) * (0.65 + 0.35 * np.sin(2 * np.pi * lfo * t + ph))
    drone *= 0.22
    # air: slow-moving filtered noise
    nz = rng.standard_normal(n)
    k = 600
    air = np.convolve(nz, np.ones(k) / k, mode="same") * 18
    air *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t + 1.0)
    air *= 0.05
    bed = drone + air
    # singing-bowl strikes on scene changes
    hits = np.zeros(n)
    notes = [root * 4, root * 6, root * 4.8, root * 8, root * 6]
    for i, s in enumerate(strikes):
        b = _bowl(notes[i % len(notes)], gain=0.34 if i else 0.46)
        a = int(s * SR)
        seg = min(len(b), n - a)
        if seg > 0:
            hits[a : a + seg] += b[:seg]
    x = _reverb(bed * 0.9 + hits, wet=0.35)
    fi, fo = int(SR * 1.5), int(SR * 2.5)
    x[:fi] *= np.linspace(0, 1, fi) ** 2
    x[-fo:] *= np.linspace(1, 0, fo) ** 1.5
    x = x / np.max(np.abs(x)) * 0.62
    st = np.stack([x, np.roll(x, 37)], axis=1)  # tiny Haas offset for width
    pcm = (st * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
