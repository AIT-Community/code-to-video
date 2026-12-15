"""用振荡器和滤波噪声合成 BOP! 的 16 小节原配乐与音效。"""

import argparse
import wave
from pathlib import Path

import numpy as np
from numpy import exp, pi, tanh, sin, cos
from scipy import signal as sig
from scipy.ndimage import maximum_filter1d

R = 48_000
beat = 60 / 128
N = 30 * R


def compose():
    """返回两份 48 kHz 立体声波形，先是纯音乐，再是带音效的混音。"""
    rng = np.random.default_rng(12848)

    def time(s):
        return np.arange(round(s * R)) / R

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def filt(x, f, mode="lowpass", order=2):
        return sig.sosfilt(sig.butter(order, f, btype=mode, fs=R, output="sos"), x, axis=0)

    def noise(t, lo=0, hi=19000):
        a = rng.standard_normal(len(t))
        if lo:
            a = filt(a, lo, "highpass")
        a = filt(a, hi)
        return a / (np.std(a) + 0.00001)

    def gate(t, at=0.001, tail=0.01):
        return np.minimum(1, t / at) * np.minimum(1, (t[-1] - t) / tail)

    def layer():
        return np.zeros((N, 2))

    def add(dst, b, x, a=1, p=0, ms=0):
        """按绝对拍数放置声音。a 是增益，p 是声像，ms 是毫秒偏移。"""
        i = round(R * (b * beat + ms / 1000))
        j = min(N, i + len(x))
        if i >= N or j <= 0:
            return
        v = x[max(0, -i) : j - i]
        if v.ndim == 1:
            v = v[:, None]
        dst[max(0, i) : j] += v * a * np.sqrt([1 - p, 1 + p])

    def swing(b):
        return b + 0.019 if round(b * 4) % 2 else b

    def phase(f):
        return np.cumsum(f) * (2 * pi / R)

    def delay(x, b, g, flip=True):
        k = round(b * beat * R)
        return np.pad((x[:-k, ::-1] if flip else x[:-k]) * g, ((k, 0), (0, 0)))

    def verb(x, s, g, lo=400):
        u = time(s)
        result = layer()
        for ch in (0, 1):
            ir = noise(u, lo, 9000) * np.exp(-6 * u / s) * np.minimum(1, u / 0.027)
            ir = ir / np.linalg.norm(ir)
            result[:, ch] = sig.fftconvolve(x[:, ch], ir)[:N]
        return result * g

    dr = layer()
    perc = layer()
    low = layer()
    keys = layer()
    riffs = layer()
    lead = layer()
    air = layer()
    fx = layer()

    # 底鼓由快速下滑的正弦波、敲击声和短噪声组成。跳过第 31 拍。
    t = time(0.445)
    kick = tanh(
        1.75
        * sin(2 * pi * (49 * t + 1.12 * (1 - exp(-t / 0.024)) + 0.66 * (1 - exp(-t / 0.0023))))
    ) * exp(-t * 8.8)
    kick += 0.21 * noise(t, 1100, 8300) * exp(-t * 630) + 0.19 * sin(t * 2 * pi * 127) * exp(
        -t * 40
    )
    kick *= gate(t, 0.00028, 0.045)
    K = list(range(23)) + [24, 25, 26, 27, 28, 29, 30] + list(range(32, 55)) + [56, 57, 58, 60]
    for b in K:
        add(dr, b, kick, 0.86 if b >= 32 else 0.78 if b < 24 else 0.65)

    def clap(b, g=1, p=0):
        t = time(0.265)
        n = noise(t, 850, 10000)
        s = sum((t >= d) * exp(-np.maximum(0, t - d) * 300) for d in (0, 0.010, 0.017, 0.027))
        y = n * (0.24 * s + 0.125 * exp(-t * 21)) + 0.21 * sin(
            2 * pi * (175 * t + 0.45 * (1 - exp(-t * 96)))
        ) * exp(-t * 35)
        add(perc, b, tanh(y * 1.7) * gate(t, 0.00025), 0.56 * g, p, -14)
        for i in [-1, 1]:
            add(
                perc,
                b,
                noise(t, 1300, 7200) * exp(-t * 27) * gate(t, 0.003),
                0.14 * g,
                i * 0.86,
                4 + i * 4,
            )

    for b in range(1, 60, 2):
        if b not in [23, 29, 31, 55, 59]:
            clap(b, 1 if b > 5 else 0.72)

    def hat(b, o, g, p):
        t = time(0.245 if o else 0.076)
        n = noise(t, 6700)
        m = sum(np.sign(sin(2 * pi * t * f)) for f in (3311, 5654, 7385, 9100)) / 4
        y = (
            filt(0.7 * n + 0.65 * m, 5700, "highpass")
            * exp(-t * (18 if o else 69))
            * gate(t, 0.00045, 0.015)
        )
        add(perc, swing(b), y, g, p)

    for i in range(4, 240):
        b = i / 4
        if 23 <= b < 24 or 30.75 <= b < 32 or 55 <= b < 56 or 58.75 <= b:
            continue
        if i % 4 == 2:
            hat(b, 1, 0.146 if b >= 8 else 0.092, -0.32)
        elif b >= 8 and (i % 4 == 3 or (i % 8 == 1 and b >= 16)):
            hat(b, 0, rng.uniform(0.039, 0.081), 0.45)
        if b >= 8 and b < 56:
            t = time(0.089)
            y = noise(t, 5100) * np.exp(-(((t - 0.017) / 0.016) ** 2))
            add(perc, swing(b), y, [0.013, 0.03, 0.019, 0.039][i % 4], 0.64, -11)
    for b in [3.5, 7.5, 15.5, 23, 27.5, 39.5, 47.5, 55, 58]:
        for i in range(3):
            t = time(0.159)
            y = sin(2 * pi * ((140 - 21 * i) * t + 0.52 * (1 - exp(-t * 140)))) * exp(
                -t * 22
            ) + noise(t, 280, 5900) * 0.33 * exp(-t * 49)
            add(
                perc,
                b + i * (0.25 if b % 1 == 0 else 0.166667),
                y * gate(t),
                0.35 - 0.045 * i,
                0.6 - i * 0.5,
            )
    for i in range(20):
        b = 24 + i * 0.5 if i < 8 else 28 + (i - 8) * 0.25
        t = time(0.155)
        y = sin(2 * pi * t * (171 + i * 4)) * exp(-t * 29) + noise(t, 700, 8200) * 0.49 * exp(
            -t * 27
        )
        add(perc, b, y * gate(t), 0.091 + 0.013 * i, 0.48 * sin(i * 2.1))

    # 八度切换的贝斯。四小节循环为 F#m9、Amaj9、Dmaj9、C#7(b9)。
    roots = [30, 33, 38, 37]
    chords = [[57, 61, 64, 68], [56, 59, 61, 64], [54, 57, 61, 64], [53, 56, 59, 62]]

    def bass(b, m, d, g=1, bend=0):
        t = time(d * beat + 0.03)
        w = phase(hz(m) * 2 ** ((0.94 * exp(-t * 119) + bend * exp(-t * 23)) / 12))
        y = (
            sin(w)
            + 0.43 * sin(2 * w + 0.05)
            + 0.25 * sin(3 * w + 0.3)
            + 0.17 * sin(w * 4) * exp(-t * 9)
        )
        y += sum(0.21 * sin(w * i) * exp(-t * 19) / (i * 0.13) for i in range(5, 14))
        y = tanh(1.65 * y) * (0.65 + 0.35 * exp(-t * 10)) * gate(t, 0.003, 0.047)
        add(low, swing(b), y, 0.395 * g)

    bass(0, 30, 0.72)
    bass(2.5, 42, 0.2, 0.65)
    bass(3, 30, 0.36)
    bass(4, 33, 0.85)
    bass(5.5, 45, 0.31)
    bass(6.5, 40, 0.23)
    bass(7, 33, 0.22)
    for bar in range(2, 15):
        b = bar * 4
        r = roots[bar % 4]
        if bar == 6:
            bass(24, r, 1.45)
            bass(26, r, 0.95)
            continue
        if bar == 7:
            bass(28, 37, 1.3)
            bass(29.5, 49, 0.37)
            bass(30, 49, 0.55, 0.87, -12)
            continue
        seq = (
            [(0, 0, 1.4, 1), (6, 12, 1.5, 0.85), (8, 0, 2, 1)]
            if bar == 14
            else [
                (0, 0, 1.65, 1),
                (2, 0, 1.38, 0.93),
                (5, 12, 0.85, 0.78),
                (6, 0, 1.32, 0.94),
                (8, 7, 1.5, 0.92),
                (10, 12, 1.52, 0.78),
                (13, 0, 0.87, 0.82),
                (14, 7, 1.7, 0.91),
            ]
        )
        if bar % 2 == 1:
            seq = [
                (0, 0, 2.32, 1),
                (3, 0, 0.86, 0.8),
                (5, 7, 1, 0.74),
                (6, 12, 1.46, 0.92),
                (8, 0, 1.35, 1),
                (10, 0, 1.37, 0.98),
                (12, 7, 0.9, 0.86),
                (14, 12, 1, 0.81),
                (15, 11, 0.8, 0.71),
            ]
        for step, n, d, g in seq:
            if bar in [5, 13] and step >= 12:
                continue
            if bar == 14 and step == 0:
                d = 4.5
            bass(b + step / 4, r + n, d / 4, g, -4 if step == 6 else 0)
    bass(60, 30, 1.64, 1)

    # 短促的电钢琴和弦、弦乐铺底和切分的击弦古钢琴。
    def stab(b, ch, d, g, pad=False):
        t = time(d * beat + (0.17 if pad else 0.065))
        for i, m in enumerate(ch):
            q = 2 * pi * hz(m) * t
            if pad:
                y = (
                    sum(
                        sig.sawtooth(q * detune + sin(t * 28) * 0.075)
                        for detune in (0.995, 1.005)
                    )
                    * 0.45
                )
                y = filt(y, 4400)
                env = gate(t, 0.07, 0.185)
            else:
                y = (
                    sin(q + 1.13 * exp(-t * 14) * sin(2 * q))
                    + 0.4 * sin(q * 2 + 0.14)
                    + 0.16 * sig.sawtooth(q * 1.007)
                )
                y += 0.29 * sin(3 * q) * exp(-t * 10)
                env = gate(t, 0.003, 0.062) * exp(-t * 3)
            add(keys, swing(b), y * env, g, (i - 1.5) * 0.45, 3 * i)

    def chop(b, ch, g):
        t = time(0.129)
        for i, m in enumerate(ch):
            q = 2 * pi * hz(m + 12) * t
            y = sum(
                (1 - 0.75 * cos(h * 2.37))
                * sin(q * h + 0.04 * i)
                * exp(-t * (13 + 7 * h))
                / h**0.72
                for h in range(1, 10)
            )
            add(
                riffs,
                swing(b),
                filt(y, 540, "highpass") * gate(t, 0.0016, 0.035),
                g,
                -0.61 + 0.16 * i,
                i * 3,
            )

    for bar in range(15):
        b = bar * 4
        ch = chords[bar % 4]
        if bar == 0:
            stab(0, ch, 0.68, 0.083)
            stab(2.5, ch, 0.23, 0.068)
            continue
        if bar in [6, 7]:
            stab(b, ch, 3.53 if bar == 6 else 2.45, 0.092, True)
            for i in range(8 if bar == 6 else 6):
                stab(b + 0.5 * i, [ch[i % 4] + 12], 0.29, 0.12)
            continue
        if bar >= 8 and bar < 14:
            stab(b, ch, 2.7, 0.077, True)
        for k, d in [(0, 0.46), (1.5, 0.22), (2.5, 0.41), (3.25, 0.185)]:
            if (bar in [5, 13] and k > 2.5) or (bar == 14 and k > 2.5):
                continue
            stab(b + k, ch, d, 0.088 if bar > 1 else 0.067)
        for k in [0.75, 1, 2.25, 2.75, 3.5] if bar % 2 else [0.5, 1.25, 1.75, 2.5, 3.75]:
            if bar in [5, 13, 14] and k >= 2.75:
                continue
            chop(b + k, ch, 0.069 if k % 1 == 0.5 else 0.047)
    stab(60, chords[0], 1.99, 0.11, True)
    stab(60, chords[0], 1, 0.111)

    # 合成铜管用滑音起奏，高潮处加上低八度回应。
    def hook(b, m, d, g, slide=0, solo=False):
        t = time(d * beat + 0.07)
        w = phase(
            hz(m)
            * 2 ** ((slide * exp(-t * 33) + 0.15 * sin(t * 34) * np.minimum(t / 0.16, 1)) / 12)
        )
        for det, p in [(1.0, 0), (0.994, -0.79), (1.006, 0.79)]:
            v = w * det + 0.44
            y = sin(v) + 0.67 * sin(v * 2 - 0.34) + 0.37 * sin(v * 3 + 0.1) * exp(-t * 7)
            y += sum(
                0.28 * (7 / i) * sin(v * i + 0.14 * i) * exp(-t * 16)
                for i in range(4, 13)
                if hz(m) * i < 15500
            )
            y = filt(tanh(y), 4200 if solo else 2900)
            env = gate(t, 0.008, 0.074) * (0.63 + 0.37 * exp(-t * 9))
            add(lead, swing(b), y * env, g * (0.178 if det == 1 else 0.075), p)

    # 每个音依次记录十六分音符位置、MIDI 音高、时值和起始滑音半音数。
    mel = [
        [
            (0, 73, 2.5, -3),
            (3, 76, 1, 0),
            (5, 78, 2, -2),
            (8, 76, 1, 0),
            (10, 73, 1.55, 0),
            (13, 69, 2, 0),
        ],
        [(0, 71, 1.5, -2), (3, 73, 3, 0), (7, 69, 1, 0), (9, 68, 1.6, 0), (12, 69, 2.65, -1)],
        [
            (0, 73, 2.5, -3),
            (3, 76, 1, 0),
            (5, 78, 2, -2),
            (8, 81, 1, 0),
            (10, 78, 1.6, 0),
            (13, 76, 2, 0),
        ],
        [
            (0, 77, 2, 1),
            (3, 73, 2.7, 0),
            (7, 71, 1, 0),
            (9, 68, 1.4, 0),
            (11, 65, 2.1, 0),
            (14, 68, 1.3, -1),
        ],
    ]
    for bar in [1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 14]:
        for k, m, d, s in mel[bar % 4]:
            if bar in [1, 14] and k < 8:
                continue
            if bar in [5, 13, 14] and k >= 11:
                continue
            if bar == 12 and k in (8, 10, 13):
                m += 12
            hook(
                bar * 4 + k / 4,
                m - (12 if bar in [1, 2, 3] else 0),
                d / 4,
                1 if bar >= 8 else 0.71,
                s,
                bar >= 8,
            )
            if 8 <= bar < 14:
                hook(bar * 4 + k / 4, m - 12, d / 4, 0.41, s)
    for b, m in [
        (31.5, 69),
        (31.75, 71),
        (47.5, 69),
        (47.75, 71),
        (55, 78),
        (55.5, 76),
        (56, 73),
        (57, 69),
        (58, 71),
        (60, 66),
    ]:
        hook(b, m, 0.19 if b % 1 else 0.53 if b != 60 else 1.09, 0.92, -1)

    # 用噪声、扫频和低频下滑音衔接段落。
    for b in [0, 8, 16, 24, 32, 40, 48, 56, 60]:
        t = time(1.75)
        for p in [-0.72, 0.72]:
            add(
                air,
                b,
                noise(t, 5000) * exp(-t * 3.2) * gate(t, 0.007, 0.16),
                0.064 if b in [8, 32, 48] else 0.041,
                p,
            )
        add(air, b, sin(phase(43 + 76 * exp(-t * 12))) * exp(-t * 4) * gate(t, 0.008), 0.19)
    for b, n in [(3, 1), (7, 1), (15, 1), (22, 2), (24, 7), (38, 2), (46, 2), (52, 3), (59, 1)]:
        t = time(n * beat)
        f = t / t[-1]
        for p in [-0.67, 0.67]:
            y = noise(t, 600, 12000) * f**2
            if n >= 3:
                w = phase(118 * 2 ** (f * 3.5))
                y += 0.51 * f * (sin(w) + 0.51 * sin(w * 1.012) + 0.45 * sin(w * 2))
            add(air, b, y * gate(t, 0.01, 0.026), 0.071 if n >= 3 else 0.041, p)

    # 开罐、气泡和掠过声单独走音效轨，方便导出纯音乐。
    def pop(b, f, g, p):
        t = time(0.123)
        add(
            fx,
            b,
            sin(phase(f * (1 + 0.49 * (1 - exp(-t * 81))))) * exp(-t * 45) * gate(t, 0.0012),
            g,
            p,
        )

    def tab(b):
        t = time(0.45)
        for i, f in enumerate([997, 1980, 2981, 5083, 6289, 7021]):
            add(
                fx,
                b,
                sin(t * 2 * pi * f) * exp(-t * (16 + i * 7)) * gate(t, 0.00028),
                0.124 - 0.01 * i,
                0.16 * (-1) ** i,
            )
        for c in [0, 0.055]:
            add(fx, b, noise(t, 860, 14000) * exp(-t * 115) * gate(t), 0.30, 0, c * 1000)
        for p in [-0.74, 0.74]:
            t = time(1.48)
            add(fx, b, noise(t, 2700, 13500) * exp(-t * 3.4) * gate(t, 0.055), 0.085, p, 64)
        for i in range(18):
            pop(
                b + rng.uniform(0.2, 2), rng.uniform(620, 2900), 0.029, rng.uniform(-0.85, 0.85)
            )

    tab(0)
    tab(32)
    for b in [
        2.5,
        3,
        6.5,
        8,
        9.5,
        10,
        12,
        17.5,
        18,
        20,
        21.5,
        23,
        26,
        27.5,
        30,
        34.5,
        35,
        38,
        42,
        44,
        46,
        48,
        49.5,
        50.5,
        54,
        56,
        57,
        58,
        60,
    ]:
        pop(b, 427 + 117 * (b % 4), 0.114, 0.5 * sin(b))
    for b in [
        3.95,
        7.95,
        11.95,
        15.95,
        19.95,
        23.95,
        27.95,
        31.91,
        35.96,
        39.96,
        43.95,
        47.95,
        51.91,
        55.95,
        59.94,
    ]:
        t = time(0.397)
        u = t / t[-1]
        for p in [-1, 1]:
            add(
                fx,
                b - 0.53,
                noise(t, 160, 4200) * np.exp(-(((u - 0.52 - 0.114 * p) / 0.21) ** 2)),
                0.035,
                p * 0.84,
            )

    # 每次底鼓响起时，贝斯和和弦短暂收低，给鼓头腾出空间。
    duck = np.ones(N)
    for b in K:
        t = time(0.332)
        i = round(b * beat * R)
        duck[i : i + len(t)] *= 1 - 0.85 * np.exp(-((t / 0.107) ** 1.65))
    duck = duck[:, None]
    lead += delay(lead, 0.75, 0.205) + delay(lead, 1.5, 0.115, False) + verb(lead, 1.35, 0.159)
    riffs += delay(riffs, 0.5, 0.32)
    keys += verb(keys, 1.08, 0.15)
    perc += verb(perc, 0.53, 0.087, 900)
    beatbed = (
        dr
        + perc
        + 0.99 * low * duck
        + (keys + riffs) * (0.20 + 0.80 * duck)
        + lead * (0.65 + 0.35 * duck)
        + air
    )

    # 第一条曲线调整段落力度，第二条负责第 31 拍的停顿和片尾淡出。
    grid = np.arange(N) / R / beat
    beatbed *= np.interp(
        grid,
        [0, 8, 23.5, 24, 31.5, 32, 56, 60, 64],
        [0.91, 0.94, 0.94, 0.77, 0.84, 1.09, 1.09, 1, 1],
    )[:, None]
    beatbed *= np.interp(
        grid,
        [0, 30.87, 31, 31.41, 31.5, 32, 62, 63.96, 64],
        [1, 1, 0.018, 0.018, 0.91, 1, 1, 0, 0],
    )[:, None]

    def master(x):
        x = filt(x, 27, "highpass")
        x = 1.18 * x + 0.105 * filt(x, 5500, "highpass")
        x = np.tanh(1.16 * x) * 0.825
        limit = maximum_filter1d(np.max(abs(x), axis=1), size=721)
        g = np.minimum(1, 0.78 / (0.001 + limit))
        g = sig.fftconvolve(g, np.ones(533) / 533, mode="same")
        return x * g[:, None]

    return master(beatbed), master(beatbed + fx + verb(fx, 0.57, 0.083))


def write_wav(path, audio):
    # 将有符号整数的低三字节按小端顺序写入，左右声道交错。
    pcm = np.round(audio * 8388607).astype("<i4", order="C")
    packed = pcm.view(np.uint8).reshape(-1, 4)[:, :3]
    with wave.open(str(path), "wb") as output:
        output.setparams((2, 3, R, 0, "NONE", "not compressed"))
        output.writeframes(packed.tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="新建目录，用于保存两份 WAV")
    output = parser.parse_args().output
    if output.exists():
        parser.error(f"{output} 已存在，请指定一个新的目录。")
    music, film = compose()
    output.mkdir(parents=True)
    for name, audio in (("bop-128.wav", music), ("bop-mix.wav", film)):
        path = output / name
        write_wav(path, audio)
        print(path)


if __name__ == "__main__":
    main()
