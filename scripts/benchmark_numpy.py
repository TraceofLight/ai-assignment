"""NumPy 벡터 연산과 Python 행 반복문의 성능 차이를 실측해 evidence/numpy_benchmark.txt로 남긴다.

사용법:
    python scripts/benchmark_numpy.py [--image-idx PATH]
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
    parser.add_argument("--image-idx", default="data/fashion_mnist/train-images-idx3-ubyte.gz", type=Path)
    args = parser.parse_args()

    analyzer = DataAnalyzer("unused.csv")
    full = analyzer.load_image_bank(args.image_idx).astype(np.float32)
    rows = len(full)

    results = []
    for step in (1, 2, 4):
        # 과제에서 허용한 NumPy 슬라이싱 다운샘플링: 이미지당 계산량만 바꿔 오버헤드 비중을 비교한다.
        tensor = np.ascontiguousarray(full[:, ::step, ::step])
        for fast, slow in zip(vectorized_features(tensor), loop_features(tensor)):
            np.testing.assert_allclose(fast, np.asarray(slow), rtol=1e-4)
        vector_seconds = timed(lambda: vectorized_features(tensor))
        loop_seconds = timed(lambda: loop_features(tensor), repeats=1)
        results.append((tensor.shape[1:], tensor.nbytes / 1e6, vector_seconds, loop_seconds))

    lines = [
        "NumPy vectorization benchmark (image_mean/image_std/edge_strength) on real Fashion-MNIST images",
        f"date: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"python: {platform.python_version()} | numpy: {np.__version__} | machine: {platform.machine()}",
        f"images: {rows:,}, dtype: float32, contiguous: {full.flags['C_CONTIGUOUS']}",
        "results verified equal (assert_allclose rtol=1e-4) between vectorized and loop implementations",
        "",
        "resolution | tensor MB | vectorized (best of 3) | python loop (1 run) | speedup",
    ]
    for (height, width), megabytes, vector_seconds, loop_seconds in results:
        lines.append(
            f"{height}x{width} | {megabytes:.1f} | {vector_seconds * 1e3:.2f} ms | "
            f"{loop_seconds * 1e3:.2f} ms | {loop_seconds / vector_seconds:.1f}x"
        )
    lines += ["", "SIMD dispatch config:"]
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
