"""Image + video creation tools for Agent Milo.

Honest design:
- With a provider key in the environment, Milo calls a real generation API.
  Image: OpenAI-compatible POST {MILO_IMAGE_BASE_URL}/images/generations
         (env: MILO_IMAGE_API_KEY, MILO_IMAGE_MODEL, MILO_IMAGE_BASE_URL)
  Video: pluggable HTTP provider POST {MILO_VIDEO_BASE_URL} with JSON
         {"prompt": ..., "model": ...} expecting {"url": ...} or a video file
         (env: MILO_VIDEO_API_KEY, MILO_VIDEO_MODEL, MILO_VIDEO_BASE_URL).
         Video APIs differ per vendor, so this is an adapter point, not a
         claim that every vendor works unchanged.
- Without keys, Milo generates LOCAL placeholder media so the workflow still
  works end-to-end offline: a procedurally-drawn PNG poster (pure Python,
  zlib/struct — no Pillow) and an animated GIF "video" preview. These are
  clearly labelled placeholders, NOT AI-generated photos/films.
"""
from __future__ import annotations
import hashlib, json, os, struct, urllib.request, zlib
from pathlib import Path

def _palette(prompt: str):
    h = hashlib.sha256(prompt.encode()).digest()
    return [(h[i], h[i+1], h[i+2]) for i in (0, 3, 6, 9)]

def _png(width, height, rows_rgb) -> bytes:
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    raw = b"".join(b"\x00" + row for row in rows_rgb)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))

def local_image(prompt: str, out: Path, size: int = 512) -> Path:
    """Procedural gradient + circles poster derived from the prompt hash."""
    pal = _palette(prompt)
    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            t = (x + y) / (2 * size)
            r = int(pal[0][0] * (1 - t) + pal[1][0] * t)
            g = int(pal[0][1] * (1 - t) + pal[1][1] * t)
            b = int(pal[0][2] * (1 - t) + pal[1][2] * t)
            for i, (cx, cy, rad) in enumerate([(0.3, 0.35, 0.16), (0.7, 0.6, 0.22), (0.55, 0.25, 0.1)]):
                if (x/size - cx)**2 + (y/size - cy)**2 < rad**2:
                    r, g, b = pal[2 + (i % 2)]
            row += bytes((r, g, b))
        rows.append(bytes(row))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(_png(size, size, rows))
    return out

def _gif(frames, width, height, delay_cs=20) -> bytes:
    """Minimal GIF89a writer (256-colour global palette, LZW via fixed codes)."""
    # Build palette from all frames' colours (quantised to 3-3-2 bits).
    palette = bytes(v for i in range(256) for v in ((i >> 5) * 36, ((i >> 2) & 7) * 36, (i & 3) * 85))
    def indices(frame):
        return bytes(((r >> 5) << 5) | ((g >> 5) << 2) | (b >> 6) for r, g, b in frame)
    def lzw(data: bytes) -> bytes:
        # Emit clear code + literal codes (valid, if not maximally compressed).
        out_bits, cur, cur_len = bytearray(), 0, 0
        def emit(code, size):
            nonlocal cur, cur_len
            cur |= code << cur_len; cur_len += size
            while cur_len >= 8:
                out_bits.append(cur & 0xff); cur >>= 8; cur_len -= 8
        emit(256, 9)
        for i, px in enumerate(data):
            emit(px, 9)
            if i and i % 200 == 0: emit(256, 9)
        emit(257, 9)
        if cur_len: out_bits.append(cur & 0xff)
        blocks = b"".join(bytes([len(out_bits[i:i+255])]) + out_bits[i:i+255]
                          for i in range(0, len(out_bits), 255))
        return blocks + b"\x00"
    gif = bytearray(b"GIF89a" + struct.pack("<HH", width, height) + b"\xf7\x00\x00" + palette)
    gif += b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00"  # loop forever
    for frame in frames:
        gif += b"\x21\xf9\x04\x00" + struct.pack("<H", delay_cs) + b"\x00\x00"
        gif += b"\x2c" + struct.pack("<HHHH", 0, 0, width, height) + b"\x00\x08"
        gif += lzw(indices(frame))
    return bytes(gif) + b"\x3b"

def local_video(prompt: str, out: Path, frames_n: int = 12, size: int = 240) -> Path:
    """Animated GIF preview: a glowing orb drifting over a prompt-coloured sky."""
    pal = _palette(prompt)
    frames = []
    for f in range(frames_n):
        cx, cy = 0.15 + 0.7 * f / max(frames_n - 1, 1), 0.5 + 0.25 * ((f % 6) - 3) / 3
        frame = []
        for y in range(size):
            for x in range(size):
                t = y / size
                r = int(pal[0][0] * (1 - t) + pal[1][0] * t)
                g = int(pal[0][1] * (1 - t) + pal[1][1] * t)
                b = int(pal[0][2] * (1 - t) + pal[1][2] * t)
                if (x/size - cx)**2 + (y/size - cy)**2 < 0.02:
                    r, g, b = pal[2]
                frame.append((r, g, b))
        frames.append(frame)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(_gif(frames, size, size))
    return out

def _post_json(url, payload, api_key, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(), resp.headers.get_content_type()

def create_image(prompt: str, out_dir: str | Path = "outputs") -> dict:
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    key = os.environ.get("MILO_IMAGE_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if key:
        base = os.environ.get("MILO_IMAGE_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        model = os.environ.get("MILO_IMAGE_MODEL", "gpt-image-1")
        try:
            raw, _ = _post_json(f"{base}/images/generations",
                                {"model": model, "prompt": prompt, "n": 1, "size": "1024x1024"}, key)
            item = json.loads(raw)["data"][0]
            path = out_dir / "milo-image.png"
            if item.get("b64_json"):
                import base64; path.write_bytes(base64.b64decode(item["b64_json"]))
            else:
                with urllib.request.urlopen(item["url"], timeout=60) as r: path.write_bytes(r.read())
            return {"path": str(path), "provider": f"api:{model}", "placeholder": False, "prompt": prompt}
        except Exception as e:  # fall through to local, but say so
            path = local_image(prompt, out_dir / "milo-image-placeholder.png")
            return {"path": str(path), "provider": "local-placeholder", "placeholder": True,
                    "prompt": prompt, "api_error": str(e)[:200]}
    path = local_image(prompt, out_dir / "milo-image-placeholder.png")
    return {"path": str(path), "provider": "local-placeholder", "placeholder": True, "prompt": prompt,
            "note": "Set MILO_IMAGE_API_KEY for real AI image generation."}

def create_video(prompt: str, out_dir: str | Path = "outputs") -> dict:
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    key, base = os.environ.get("MILO_VIDEO_API_KEY"), os.environ.get("MILO_VIDEO_BASE_URL")
    if key and base:
        model = os.environ.get("MILO_VIDEO_MODEL", "default")
        try:
            raw, ctype = _post_json(base, {"prompt": prompt, "model": model}, key, timeout=300)
            if ctype.startswith("video/"):
                path = out_dir / "milo-video.mp4"; path.write_bytes(raw)
                return {"path": str(path), "provider": f"api:{model}", "placeholder": False, "prompt": prompt}
            url = json.loads(raw).get("url")
            if url:
                path = out_dir / "milo-video.mp4"
                with urllib.request.urlopen(url, timeout=120) as r: path.write_bytes(r.read())
                return {"path": str(path), "provider": f"api:{model}", "placeholder": False, "prompt": prompt}
            raise ValueError("video provider returned no url/video")
        except Exception as e:
            path = local_video(prompt, out_dir / "milo-video-preview.gif")
            return {"path": str(path), "provider": "local-placeholder", "placeholder": True,
                    "prompt": prompt, "api_error": str(e)[:200]}
    path = local_video(prompt, out_dir / "milo-video-preview.gif")
    return {"path": str(path), "provider": "local-placeholder", "placeholder": True, "prompt": prompt,
            "note": "Set MILO_VIDEO_API_KEY + MILO_VIDEO_BASE_URL for real AI video generation."}
