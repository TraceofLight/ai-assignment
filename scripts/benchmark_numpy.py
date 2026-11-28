"""NumPy 벡터 연산과 Python 행 반복문의 성능 차이를 실측해 evidence/numpy_benchmark.txt로 남긴다.

사용법:
    python scripts/benchmark_numpy.py [--max-rows N]
"""

from __future__ import annotations

import argparse
import platform
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.pipeline import DataAnalyzer

EVIDENCE_PATH = Path("evidence/numpy_benchmark.txt")


def timed(fn, repeats: int = 3) -> float:
    """호출당 평균 시간(초)을 반환한다."""
    best = float("inf")
    for _ in range(repeats):
        start = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - start)
    return best


def vectorized_features(tensor: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """파이프라인이 사용하는 방식: 축 지정 1회 호출로 전체 행을 한 번에 계산한다."""
    return (
        tensor.mean(axis=(1, 2)),
        tensor.std(axis=(1, 2)),
        (np.abs(np.diff(tensor, axis=2)).mean(axis=(1, 2)) + np.abs(np.diff(tensor, axis=1)).mean(axis=(1, 2))) / 2.0,
    )


def loop_features(tensor: np.ndarray) -> tuple[list[float], list[float], list[float]]:
    """동일 결과를 Python 인덱싱과 2D 메서드 호출의 행 반복으로 계산한다."""
    means, stds, edges = [], [], []
    for row in tensor:
        means.append(row.mean())
        stds.append(row.std())
        ex = np.abs(np.diff(row, axis=1)).mean()
        ey = np.abs(np.diff(row, axis=0)).mean()
        edges.append((ex + ey) / 2.0)
    return means, stds, edges


def main() -> None:
    parser = argparse.ArgumentParser(description="Vectorized vs row-loop image feature benchmark")
    parser.add_argument("--input-csv", default="data/ecommerce/data.csv", type=Path)
    parser.add_argument("--max-rows", default=0, type=int, help="0 means full dataset")
    parser.add_argument("--image-size", default=8, type=int)
    args = parser.parse_args()

    analyzer = DataAnalyzer(args.input_csv)
    analyzer.load_data(nrows=args.max_rows or None)
    analyzer.handle_missing_values()
    tensor = analyzer._generate_product_image_tensor(analyzer.df, image_size=args.image_size)
    rows = len(tensor)

    vector_seconds = timed(lambda: vectorized_features(tensor))
    loop_seconds = timed(lambda: loop_features(tensor), repeats=1)

    lines = [
        "NumPy vectorization benchmark (image_mean/image_std/edge_strength)",
        f"date: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"python: {platform.python_version()} | numpy: {np.__version__} | machine: {platform.machine()}",
        f"tensor shape: {tensor.shape}, dtype: {tensor.dtype}, contiguous: {tensor.flags['C_CONTIGUOUS']}, nbytes: {tensor.nbytes / 1e6:.1f} MB",
        "",
        f"vectorized (mean/std axis=(1,2) + np.diff, best of 3): {vector_seconds * 1e3:.2f} ms",
        f"python row loop (row.mean()/row.std() x {rows:,}, single run): {loop_seconds * 1e3:.2f} ms",
        f"speedup: {loop_seconds / vector_seconds:.1f}x",
        "",
        "SIMD dispatch config:",
    ]
    try:
        blas = getattr(np, "__config__", {}).CONFIG.get("Build Dependencies", {}).get("blas", {})
        lines.append(f"  BLAS provider: {blas.get('name', 'n/a')} {blas.get('version', '')}".rstrip())
    except Exception as exc:  # numpy 빌드에 따라 __config__ 구조가 다를 수 있음
        lines.append(f"  __config__ unavailable: {exc}")

    try:
        from numpy._core import _multiarray_umath as umath
    except ImportError:
        from numpy.core import _multiarray_umath as umath
    features = getattr(umath, "__cpu_features__", {})
    dispatched = sorted(k for k, v in features.items() if v and k.startswith(("AVX", "SSE", "X86_V")))
    lines.append(f"  CPU SIMD features detected: {', '.join(dispatched)}")
    lines.append(f"  NumPy runtime dispatch target: {getattr(umath, '__cpu_dispatch__', 'n/a')}")

    EVIDENCE_PATH.parent.mkdir(exist_ok=True)
    EVIDENCE_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nsaved -> {EVIDENCE_PATH}")


if __name__ == "__main__":
    main()
