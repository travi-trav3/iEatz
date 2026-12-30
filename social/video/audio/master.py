# Bring a film's wav to -14 LUFS with peaks under -1.5 dBFS, and draw a spectrogram with the cues marked.
#   python master.py in.wav out.wav spectrum.png <fps> "8,21,34"      needs the ffmpeg that ships with Remotion
import json, re, struct, subprocess, sys, wave, zlib
import numpy as np

src, dst, png, fps, cues = sys.argv[1:6]


def ff(*a):
    return subprocess.run(['npx', 'remotion', 'ffmpeg', '-hide_banner', '-nostats', *a], capture_output=True, text=True).stderr


def loud(path):
    j = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', ff('-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'))[-1])
    return float(j['input_i']), float(j['input_tp'])


def read(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768.0, w.getframerate()


def write(p, x, sr):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


def limit(x, ceil, sr):
    """Look-ahead limiter: gain dips smoothly around anything over the ceiling."""
    pk = np.abs(x).max(1); need = np.minimum(1, ceil / np.maximum(pk, 1e-9)); k = int(0.004 * sr)
    pad = np.pad(need, k, mode='edge')
    low = np.lib.stride_tricks.sliding_window_view(pad, 2 * k + 1).min(1)
    win = np.hanning(2 * k + 1); win /= win.sum()
    return x * np.convolve(np.pad(low, k, mode='edge'), win, 'valid')[:, None]


if __name__ == '__main__':
    x, sr = read(src); g = 0.0
    for _ in range(4):                                       # limiting eats a little level, so go round again
        write(dst, limit(x * 10 ** (g / 20), 0.80, sr), sr)
        i, tp = loud(dst); g += -14.0 - i
        if abs(-14.0 - i) < 0.15:
            break
    print(f'loudness {i} LUFS, true peak {tp} dBFS')
    y, _ = read(dst); y = y.mean(1); n, hop = 4096, len(y) // 1300
    fr = np.stack([np.abs(np.fft.rfft(y[a:a + n] * np.hanning(n))) for a in range(0, len(y) - n, hop)], 1)
    f = np.geomspace(40, 12000, 360); rows = np.clip((f * n / sr).astype(int), 0, n // 2)
    db = 20 * np.log10(fr[rows] + 1e-6); im = np.clip((db - db.max() + 75) / 75, 0, 1)[::-1]
    rgb = np.stack([im ** 0.6, im, im ** 2], -1)
    for c in [int(v) for v in cues.split(',') if v]:
        k = int((c / float(fps) * sr - n / 2) / hop)
        if 0 <= k < rgb.shape[1]:
            rgb[:14, k] = (1, 0.2, 0.1); rgb[-14:, k] = (1, 0.2, 0.1)
    a = (rgb * 255).astype(np.uint8); h, w = a.shape[:2]
    raw = b''.join(b'\0' + r.tobytes() for r in a)
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(png, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))
