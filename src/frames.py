from pathlib import Path
from PIL import Image


def prepare_frame_cache(
    frames_dir: str,
    cache_dir: str,
    size: tuple[int, int] = (22, 22),
    filename_prefix: str | None = None,
) -> list[str]:
    """
    Берёт PNG кадры из frames_dir, ресайзит до size и сохраняет в cache_dir.
    Возвращает список путей к закэшированным кадрам (в правильном порядке).

    filename_prefix: если задан (например "heart_"), берём только файлы,
    начинающиеся с этого префикса.
    """
    frames_path = Path(frames_dir)
    if not frames_path.exists():
        raise RuntimeError(f"Frames directory not found: {frames_dir}")

    files = []
    for p in frames_path.iterdir():
        if p.suffix.lower() != ".png":
            continue
        if filename_prefix is not None and not p.name.startswith(filename_prefix):
            continue
        files.append(p)

    files = sorted(files)
    if not files:
        prefix_info = f" with prefix '{filename_prefix}'" if filename_prefix else ""
        raise RuntimeError(f"No .png frames found in: {frames_dir}{prefix_info}")

    cache_path = Path(cache_dir)
    cache_path.mkdir(parents=True, exist_ok=True)

    cached: list[str] = []
    for i, src in enumerate(files):
        img = Image.open(src).convert("RGBA")
        img = img.resize(size, Image.LANCZOS)

        dst = cache_path / f"frame_{i:03d}.png"
        img.save(dst, format="PNG")
        cached.append(str(dst))

    return cached