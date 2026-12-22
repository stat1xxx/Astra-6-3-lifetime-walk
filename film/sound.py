import numpy as np, wave
SR = 48000; T = 22.0; N = int(SR * T); t = np.arange(N) / SR; rng = np.random.default_rng(4)
out = np.zeros(N)
def lp(x, k): ker = np.ones(k) / k; return np.convolve(np.convolve(x, ker, 'same'), ker, 'same')
def add(sig, st, g=1.0):
    i = int(st * SR); j = min(N, i + len(sig)); out[i:j] += sig[:j - i] * g
pad = sum(np.sin(2 * np.pi * f * t + p) for f, p in ((55, 0), (82.4, 1), (110, 2), (164.8, 0.5))) * 0.04
out += pad * (0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * t)) * np.clip(t / 2, 0, 1) * np.clip((T - t) / 1.2, 0, 1)
out += lp(rng.standard_normal(N), 80) * 0.04
# footsteps during the walk (3-9.6 s): accelerating soft thumps
x = np.arange(int(SR * 0.09)) / SR; step = np.sin(2 * np.pi * 70 * x) * np.exp(-x / 0.025) + (rng.standard_normal(len(x)) - lp(rng.standard_normal(len(x)), 4)) * 0.15 * np.exp(-x / 0.01)
tt = 3.0
while tt < 9.6:
    add(step, tt, 0.35); tt += 0.5 * (1 - 0.85 * (tt - 3.0) / 6.6)
# whoosh for the pull-back
x = np.arange(int(SR * 3.0)) / SR; n = lp(rng.standard_normal(len(x)), 3)
add(n * np.sin(np.linspace(0, np.pi, len(x))) ** 2 * 0.6, 10.0, 0.25)
# rising tone while the line grows (13-16 s)
x = np.arange(int(SR * 3.0)) / SR; f = 220 * 2 ** (x / 3.0 * 0.8)
add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, len(x))) * 0.5, 13.0, 0.12)
# stop ping and result chord
x = np.arange(int(SR * 2.5)) / SR
add(np.sin(2 * np.pi * 880 * x) * np.exp(-x / 0.4), 16.0, 0.10)
add(np.sin(2 * np.pi * (55 * np.exp(-x * 1.4) + 28) * x) * np.exp(-x / 1.0), 16.8, 0.5)
add(sum(np.sin(2 * np.pi * f * x) for f in (196, 246.9, 293.7, 392)) * np.exp(-x / 1.6) * np.clip(x / 0.05, 0, 1), 16.8, 0.05)
out = np.tanh(out * 1.3); out = out / np.abs(out).max() * 0.89
with wave.open('sound.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([out, out], 1) * 32767).astype('<i2').tobytes())
