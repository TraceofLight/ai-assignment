# 행렬 변환과 경사하강법으로 이해하는 딥러닝의 핵심 원리

선형대수, 미적분, 역전파, 최적화, 확률·통계를 **순수 NumPy 구현**과 **Matplotlib 시각화(Seaborn 스타일 테마 적용)**로 연결한 AI 수학 실습 리포트입니다. 신경망의 선형층을 행렬 변환으로 해석하고, 연쇄 법칙으로 2층 신경망 역전파를 손계산·검증하며, 손실을 줄이는 경사하강법 경로와 MSE·Cross-Entropy의 최대우도추정(MLE) 연결을 수식과 코드로 정리했습니다.

> **인터랙티브 프레젠테이션으로 한눈에 보기**  
> - [**HTML Preview로 바로 보기 (14장 슬라이드 + 실시간 체험 랩)**](https://htmlpreview.github.io/?https://github.com/TraceofLight/ai-assignment/blob/a2-1/docs/a2-1_ai_math_presentation.html)  
> - [GitHub 원본 HTML 보기 (`docs/a2-1_ai_math_presentation.html`)](https://github.com/TraceofLight/ai-assignment/blob/a2-1/docs/a2-1_ai_math_presentation.html)

---

## 목차

- [과제 목표 한눈에 보기](#과제-목표-한눈에-보기)
- [개발 환경 및 실행 방법](#개발-환경-및-실행-방법)
- [파일 구조](#파일-구조)
- [데이터와 재현성](#데이터와-재현성)
- [주요 결과 요약](#주요-결과-요약)
- [시각화 산출물](#시각화-산출물)
- [수학적 원리 및 구현 해석](#수학적-원리-및-구현-해석)
- [주요 파라미터 및 옵션 선택 근거](#주요-파라미터-및-옵션-선택-근거)
- [제약 사항 준수, 품질 관리 및 문제 해결](#제약-사항-준수-품질-관리-및-문제-해결)
- [최종 검증 기록](#최종-검증-기록)

---

## 과제 목표 한눈에 보기

| 학습 목표 | 핵심 개념 | 구현 모듈 / 노트북 | 주요 산출물 |
|---|---|---|---|
| 1. 행렬 곱셈과 행렬식 | 2D 선형 변환(회전·스케일링·전단)과 면적 변화율 $\|\det(A)\|$ | `src/linear_algebra.py` | `rotation/scaling/shear_transform.png` |
| 2. 고유값·고유벡터 & SVD | Power Iteration 최대 고유쌍 추정, 상위 $k$ 특이값 이미지 압축 | `src/linear_algebra.py` | `svd_compression.png`, `evidence/summary.txt` |
| 3. 미적분 & 연쇄 법칙 역전파 | 중심차분, Gradient 수직 등고선, 2층 신경망(2→2→1) 손계산·검증 | `src/calculus.py`, `notebooks/backprop_derivation.ipynb` | `gradient_field.png`, `evidence/backprop_numpy_check.txt` |
| 4. Learning Rate & Momentum | Vanilla GD 수렴·발산, 타원형 협곡에서 Momentum(+보너스 Adam) 비교 | `src/optimizer.py` | `optimization_*.png` (5종) |
| 5. 손실 함수와 확률적 의미 | 정규 PDF·베르누이 PMF·Softmax, MSE·Cross-Entropy ↔ MLE (+보너스 정보 이론) | `src/probability.py`, `notebooks/probability_loss.ipynb` | `normal_pdfs.png`, `bernoulli_pmfs.png` |

---

## 개발 환경 및 실행 방법

### 개발 환경 및 고정 의존성

- **Python**: `Python 3.12` 기준 (`Dockerfile`: `python:3.12-slim`, 노트북 메타데이터 `3.12` / `numpy==2.4.5` 지원 범위상 최소 `Python 3.11+` 필요)
- **난수 시드**: `np.random.seed(42)` (`scripts/run.py`) 및 `np.random.default_rng(seed=42)` (`src/linear_algebra.py` `power_iteration`)

| 패키지 | 고정 버전 (`requirements.txt`) | 용도 |
|---|---|---|
| `numpy` | `2.4.5` | 모든 수학 연산 및 알고리즘 직접 구현 |
| `matplotlib` | `3.10.9` | 시각화 및 `outputs/*.png` 저장 |
| `seaborn` | `0.13.2` | `sns.set_theme(style="whitegrid")` 스타일 테마 |
| `pytest` | `8.3.4` | 핵심 수학 API 단위 테스트 자동 검증 |

### 로컬 실행 (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/run.py
python -m pytest tests/test_linear_algebra.py tests/test_calculus.py tests/test_optimizer.py tests/test_probability.py -q
```

### 로컬 실행 (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/run.py
python -m pytest -q
```

### Docker 실행

```powershell
docker build -t ai-assignment .
docker run --rm ai-assignment
```

`scripts/run.py`는 모든 그림을 `outputs/`에 PNG로 저장하고, 수치 검증 로그를 `evidence/summary.txt`와 `evidence/backprop_numpy_check.txt`에 기록합니다.

---

## 파일 구조

| 경로 | 역할 |
|---|---|
| `docs/a2-1_ai_math_presentation.html` | 전체 리포트를 쉽게 설명하는 14장 인터랙티브 HTML 발표 자료 (PNG 12종 내장) |
| `src/linear_algebra.py` | 회전·스케일링·전단 행렬, Shoelace 면적비 검증, Power Iteration, SVD 이미지 복원 |
| `src/calculus.py` | 중심차분 수치 미분, 2변수 함수 Gradient 등고선 시각화 |
| `src/optimizer.py` | `VanillaGD`, `Momentum`, 보너스 `Adam` 옵티마이저, 수렴 경로 시각화 |
| `src/probability.py` | 정규분포 PDF, 베르누이 PMF, 안정적 Softmax, 보너스 정보 이론(`entropy`, `kl_divergence`, `cross_entropy`) |
| `notebooks/backprop_derivation.ipynb` | 2층 신경망 순전파/역전파 수식 유도, 손계산, NumPy 4자리 검증 |
| `notebooks/probability_loss.ipynb` | 확률 분포 시각화 코드, MSE·Cross-Entropy의 MLE 유도, 정보 이론 해설 |
| `scripts/run.py` | 전체 실험·시각화·로그 생성을 한 번에 재현하는 단일 진입점 |
| `tests/` | 단위 테스트 4개 파일(`test_linear_algebra.py` 4, `test_calculus.py` 2, `test_optimizer.py` 3, `test_probability.py` 3 — 총 12개) |
| `outputs/` | 변환·SVD·Gradient·최적화·확률 분포 시각화 PNG 12종 |
| `evidence/` | 수치 검증 텍스트 로그 2종(`summary.txt`, `backprop_numpy_check.txt`) |
| `requirements.txt`, `Dockerfile` | 고정 버전 의존성 및 컨테이너 재현 환경 정의 |

---

## 데이터와 재현성

- **SVD 예시 이미지**: 별도 논문 인용 이미지가 아니라, Matplotlib 라이브러리에 기본 번들로 포함된 공식 샘플 이미지 `grace_hopper.jpg`를 사용합니다. 원본은 컴퓨터 과학자 그레이스 호퍼(Grace Hopper) 미국 해군 공식 초상 사진으로, 미국 연방 정부 공무 수행 저작물이라 퍼블릭 도메인입니다: [File:Grace_Hopper.jpg](https://en.wikisource.org/wiki/File:Grace_Hopper.jpg).
- **전처리**: `scripts/run.py`의 `load_grayscale_sample(size=64)`가 표준 휘도 가중치(`0.299R + 0.587G + 0.114B`)로 Grayscale 변환 후 정중앙 `64×64` 픽셀을 잘라 사용하므로 별도 다운로드 없이 완전히 재현됩니다.
- **Rank 클램핑 처리**: `k=10, 50, 100` 복원을 모두 실행하되, `64×64` 행렬의 최대 rank는 `64`이므로 `k=100` 요청은 내부적으로 `rank_used=64`인 완전 rank 복원으로 처리합니다. 이는 "64×64 이하 Grayscale 이미지"와 "`k=10, 50, 100` 비교" 조건을 동시에 만족시키기 위한 설계입니다.
- **난수 시드 고정**: 전역 `np.random.seed(42)`와 더불어 `power_iteration()` 내부에서도 `np.random.default_rng(seed=42)`를 고정해 매 실행마다 동일한 수렴 결과를 보장합니다.

---

## 주요 결과 요약

### 필수 항목 검증 (`evidence/summary.txt` 기준)

| 영역 | 항목 | 검증 결과 | 과제 기준 |
|---|---|---|---|
| 선형대수 | 회전 $R(\pi/4)$ | $\det = 1.000000$, 면적비 `1.000000`, 상대오차 `0.00000000` | 오차 1% 이내 |
| 선형대수 | 스케일링 $S(2, 0.5)$ | $\det = 1.000000$, 면적비 `1.000000`, 상대오차 `0.00000000` | 오차 1% 이내 |
| 선형대수 | 전단 $\mathrm{Sh}(1.0)$ | $\det = 1.000000$, 면적비 `1.000000`, 상대오차 `0.00000000` | 오차 1% 이내 |
| 선형대수 | Power Iteration ($A=[[4,1],[1,3]]$) | $\lambda = 4.61803399$ (`np.linalg.eig` 동일, 오차 `0.00000000`, 37회 수렴)<br>고유벡터 `[-0.850651, -0.525731]` (`np.linalg.eig` 동일) | 오차 5% 이내 |
| 선형대수 | SVD 압축 (`64×64`) | `k=10`: `0.99766132` (`rank=10`), `k=50`: `0.99999963` (`rank=50`), `k=100`: `1.00000000` (`rank_used=64`) | 1 Figure 비교 |
| 미적분 | 중심차분 ($f(x)=x^2, x=3$) | `6.0000000000` (해석값 `6`, 절대오차 `0.0000000000`) | 오차 `1e-4` 이내 |
| 역전파 | 2층 신경망 손계산 vs NumPy | 순전파 중간값 및 역전파 기울기 6종 전 항목 소수점 4자리 일치 | 4자리 일치 |
| 최적화 | Vanilla GD (`lr=0.1`, 시작 `[5,5]`, 100회) | 최종 `[1.0185e-09, 1.0185e-09]`, 원점 반경 `0.0000000014` | 반경 `0.1` 이내 |
| 최적화 | 발산 확인 (`lr=1.1`, 시작 `[1,1]`, 20회) | 시작 반경 `1.4142135624` → 최종 반경 `54.2175537620` | `lr ≥ 0.5` 발산 |
| 최적화 | 원형 Momentum (`lr=0.1, β=0.9`, 100회) | 최종 좌표 `[-0.01425706, -0.01425706]` | 경로 겹쳐 비교 |
| 최적화 | 타원 함수 ($x^2+10y^2$, `lr=0.01`, 100회) | Vanilla `0.4396986651` vs Momentum `0.0024795600` (약 177배 감소) | Momentum 이점 확인 |
| 확률·통계 | Softmax (`[1, 2, 3]`) | `[0.0900305732, 0.2447284711, 0.6652409558]`, 합 `1.0000000000`, 오차 `0.000000000000` | 합 오차 `1e-6` 이내 |

### 보너스 구현 검증

| 보너스 항목 | 설정 | 검증 결과 (`evidence/summary.txt`) | 핵심 확인 사항 |
|---|---|---|---|
| **Adam 옵티마이저** | $x^2+10y^2$, `lr=0.12`, `beta1=0.9`, `beta2=0.999`, `eps=1e-8`, 100회 | 최종 목적 함수 값 `0.0160775851` | 1·2차 모멘트 + 편향 보정으로 Vanilla(`0.4397`) 대비 약 27배 감소 |
| **정보 이론 3종** | $P=[0.25, 0.75]$, $Q=[0.40, 0.60]$ (자연로그 $\ln$, 단위 `nat`, `eps=1e-12`) | $H(P) = 0.5623351446$<br>$D_{\mathrm{KL}}(P\|Q) = 0.0498567562$<br>$H(P, Q) = 0.6121919008$ | $H(P) + D_{\mathrm{KL}}(P\|Q) = H(P, Q)$ 정확히 성립 (오차 `0`) |

---

## 시각화 산출물

### 1. 선형대수: 행렬 변환 3종

| 회전 $R(\pi/4)$ | 스케일링 $S(2, 0.5)$ | 전단 $\mathrm{Sh}(1.0)$ |
|---|---|---|
| ![회전 변환](outputs/rotation_transform.png) | ![스케일링 변환](outputs/scaling_transform.png) | ![전단 변환](outputs/shear_transform.png) |

### 2. 선형대수(SVD 압축) & 미적분(Gradient 등고선)

![SVD 이미지 압축 비교](outputs/svd_compression.png)

| Gradient 등고선 ($f(x, y) = x^2 + y^2$) |
|---|
| ![Gradient 등고선](outputs/gradient_field.png) |

### 3. 최적화: 경사하강법 수렴·발산·Momentum·보너스 Adam

| Vanilla GD 수렴 (`lr=0.1`) | 학습률 발산 (`lr=1.1`) |
|---|---|
| ![Vanilla GD 수렴](outputs/optimization_vanilla_quadratic.png) | ![발산 경로](outputs/optimization_divergence_lr1_10.png) |

| 원형 함수: Vanilla vs Momentum | 타원 함수: Vanilla vs Momentum |
|---|---|
| ![원형 Momentum 비교](outputs/optimization_momentum_compare.png) | ![타원 Momentum 비교](outputs/optimization_elliptic_compare.png) |

| 보너스: Vanilla GD vs Momentum vs Adam ($x^2 + 10y^2$) |
|---|
| ![보너스 Adam 비교](outputs/optimization_adam_bonus.png) |

### 4. 확률 분포: 정규분포 PDF & 베르누이 PMF

| 정규분포 PDF: $N(0, 1^2)$ vs $N(2, 0.5^2)$ | 베르누이 PMF: $\mathrm{Bernoulli}(0.3)$ vs $\mathrm{Bernoulli}(0.7)$ |
|---|---|
| ![정규분포 PDF](outputs/normal_pdfs.png) | ![베르누이 PMF](outputs/bernoulli_pmfs.png) |

---

## 수학적 원리 및 구현 해석

### 1. 선형대수 (`src/linear_algebra.py`)

2D 점들을 행벡터 배열 `(n, 2)`로 저장하고 `points @ A.T`로 적용해 각 열벡터 점 $p$에 대한 $p' = Ap$를 계산합니다.

$$
R(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{bmatrix}, \quad
S(2, 0.5) = \begin{bmatrix} 2 & 0 \\ 0 & 0.5 \end{bmatrix}, \quad
\mathrm{Sh}(k) = \begin{bmatrix} 1 & k \\ 0 & 1 \end{bmatrix}
$$

- **행렬식과 면적비**: 세 변환 모두 $\det(A) = 1$이므로 도형의 모양은 바뀌어도 넓이는 보존됩니다. 단위 원을 720개 점의 다각형으로 근사하고 Shoelace 공식으로 면적비를 실측해 $|\det(A)|$와 비교했습니다.

$$
\mathrm{Area} = \frac{1}{2} \left| \sum_{i=1}^{n} (x_i y_{i+1} - y_i x_{i+1}) \right|
$$

- **Power Iteration**: 고유값 계산 자체에 `np.linalg.eig`를 쓰지 않고, 반복 정규화와 Rayleigh quotient로 최대 고유쌍을 추정합니다. 검증 시에는 고유벡터 부호 불변성($v \equiv -v$)을 반영해 내적 부호를 맞춰 비교합니다.

$$
v_{t+1} = \frac{A v_t}{\|A v_t\|_2}, \qquad \lambda = \frac{v^\top A v}{v^\top v}
$$

- **SVD 압축**: $A = U \Sigma V^\top$에서 상위 $k$개 특이값만 남긴 저랭크 근사 $A_k = U_{:,:k} \Sigma_{:k,:k} V^\top_{:k,:}$를 복원하고, 보존 에너지 비율 $\frac{\sum_{i=1}^{k} \sigma_i^2}{\sum_{i=1}^{r} \sigma_i^2}$로 정보 유지율을 측정합니다.

### 2. 미적분 (`src/calculus.py`)

좌우 대칭으로 오차를 상쇄하는 중심차분 공식을 사용했습니다($h = 10^{-5}$).

$$
f'(x) \approx \frac{f(x + h) - f(x - h)}{2h}
$$

2변수 함수 $f(x, y) = x^2 + y^2$의 등고선은 반지름이 $\sqrt{c}$인 동심원이고, 기울기 $\nabla f(x, y) = [2x, 2y]^\top$는 원점에서 바깥으로 향하는 반지름 방향이므로 모든 점에서 등고선의 접선과 수직(90°)을 이룹니다.

### 3. 역전파 손계산 및 NumPy 검증 (`notebooks/backprop_derivation.ipynb`)

고정 예제: $x = [1, 0]$, $W_1 = \begin{bmatrix} 0.1 & 0.2 \\ 0.3 & 0.4 \end{bmatrix}$, $b_1 = [0, 0]$, $W_2 = [0.5, 0.6]$, $b_2 = 0$, $y_{\text{true}} = 1$, 활성화 함수 $\sigma(z) = \frac{1}{1 + e^{-z}}$, 손실 함수 BCE $L = -\big(y\ln\hat{y} + (1-y)\ln(1-\hat{y})\big)$.

- **순전파**: $z_1 = W_1 x + b_1$, $a_1 = \sigma(z_1)$, $z_2 = W_2 \cdot a_1 + b_2$, $\hat{y} = \sigma(z_2)$
- **역전파 연쇄 법칙**:

$$
\frac{\partial L}{\partial \hat{y}} = -\frac{y}{\hat{y}} + \frac{1-y}{1-\hat{y}}, \qquad
\frac{\partial L}{\partial z_2} = \frac{\partial L}{\partial \hat{y}} \cdot \hat{y}(1-\hat{y}) = \hat{y} - y_{\text{true}}
$$

$$
\frac{\partial L}{\partial W_2} = \frac{\partial L}{\partial z_2}\, a_1, \qquad
\frac{\partial L}{\partial a_1} = \frac{\partial L}{\partial z_2}\, W_2, \qquad
\frac{\partial L}{\partial z_1} = \frac{\partial L}{\partial a_1} \odot a_1 \odot (1 - a_1), \qquad
\frac{\partial L}{\partial W_1} = \mathrm{outer}\!\left(\frac{\partial L}{\partial z_1}, x\right)
$$

| 단계 | Shape | 손계산 (4자리) | NumPy 검증 (`evidence/backprop_numpy_check.txt`) |
|---|---|---|---|
| `z1` | `(2,)` | `[0.1000, 0.3000]` | `[0.1, 0.3]` |
| `a1` | `(2,)` | `[0.5250, 0.5744]` | `[0.5249791875, 0.5744425168]` |
| `z2` | `scalar` | `0.6072` | `0.6071551038` |
| `y_pred` ($\hat{y}$) | `scalar` | `0.6473` | `0.6472915700` |
| `loss` ($L$) | `scalar` | `0.4350`\* | `0.4349584369` |
| `dL/dy_pred` | `scalar` | `-1.5449` | `-1.5448988468` |
| `dL/dz2` (체크포인트) | `scalar` | `-0.3527` | `-0.3527084300` |
| `dL/dW2` | `(2,)` | `[-0.1852, -0.2026]` | `[-0.1851645850, -0.2026107182]` |
| `dL/da1` | `(2,)` | `[-0.1764, -0.2116]` | `[-0.1763542150, -0.2116250580]` |
| `dL/dz1` (체크포인트) | `(2,)` | `[-0.0440, -0.0517]` | `[-0.0439785158, -0.0517335044]` |
| `dL/dW1` | `(2, 2)` | `[[-0.0440, 0.0000], [-0.0517, 0.0000]]` | `[[-0.0439785158, 0.0], [-0.0517335044, 0.0]]` |

> \* **반올림 참고**: 정밀값 `y_pred = 0.6472915700`을 대입한 `L = 0.4349584369`의 소수점 4자리 반올림은 `0.4350`입니다. `notebooks/backprop_derivation.ipynb`의 손계산 Markdown 셀에서는 중간 반올림값 `0.6473`을 대입해 `-log(0.6473) = 0.4349`로 표기했습니다.

### 4. 최적화 (`src/optimizer.py`)

- **Vanilla GD**: $\theta_{t+1} = \theta_t - \eta \nabla f(\theta_t)$. $f(x, y) = x^2 + y^2$에서는 $\theta_{t+1} = (1 - 2\eta)\theta_t$이므로 $\eta = 0.1$이면 매 스텝 `0.8`배로 수축해 빠르게 수렴하지만, $\eta = 1.1$에서는 $|1 - 2\eta| = 1.2 > 1$이 되어 부호가 반전되며 발산합니다.
- **Heavy-ball Momentum**:

$$
v_t = \beta v_{t-1} + \nabla f(\theta_t), \qquad \theta_{t+1} = \theta_t - \eta v_t
$$

- **보너스 Adam** (`beta1=0.9`, `beta2=0.999`, `eps=1e-8`, `scripts/run.py`에서 `lr=0.12`):

$$
m_t = \beta_1 m_{t-1} + (1 - \beta_1) g_t, \qquad
v_t = \beta_2 v_{t-1} + (1 - \beta_2) g_t^2
$$

$$
\hat{m}_t = \frac{m_t}{1 - \beta_1^t}, \qquad
\hat{v}_t = \frac{v_t}{1 - \beta_2^t}, \qquad
\theta_{t+1} = \theta_t - \eta \frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \varepsilon}
$$

- **타원형 함수($x^2 + 10y^2$) 비교 해석**: `lr=0.01`, 100회 기준 Momentum(`0.002480`)은 y축 진동을 상쇄하고 x축으로 가속해 Vanilla GD(`0.439699`)보다 약 177배 낮은 손실에 도달합니다. Adam은 2차 모멘트로 축별 기울기를 정규화하는 특성상 별도 `lr=0.12`로 실행해 `0.016078`(Vanilla 대비 약 27배 낮은 손실)을 기록했습니다.

### 5. 확률 분포, 손실 함수 MLE 유도 및 정보 이론 (`src/probability.py`, `notebooks/probability_loss.ipynb`)

- **수치 안정적 Softmax** (최댓값 시프트로 `exp` overflow 방지):

$$
\mathrm{softmax}(z_i) = \frac{\exp(z_i - \max_k z_k)}{\sum_j \exp(z_j - \max_k z_k)}
$$

- **MSE 최소화 = 정규분포 MLE**: 회귀 오차 $\varepsilon_i = y_i - f(x_i; \theta) \sim \mathcal{N}(0, \sigma^2)$ 가정 시 조건부 우도의 자연로그는 다음과 같습니다.

$$
\ln L(\theta) = \sum_{i=1}^{n} \left[ -\ln\sqrt{2\pi\sigma^2} - \frac{(y_i - f(x_i; \theta))^2}{2\sigma^2} \right]
$$

$\sigma$가 고정일 때 상수항을 제거하고 $n$으로 나누면 $\arg\max_\theta \ln L(\theta) = \arg\min_\theta \frac{1}{n}\sum_{i=1}^{n}(y_i - f(x_i;\theta))^2 = \arg\min_\theta \mathrm{MSE}$입니다.

- **Cross-Entropy 최소화 = 베르누이/카테고리 MLE**:

$$
-\ln L_{\text{Bernoulli}}(\theta) = -\sum_{i=1}^{n} \Big[ y_i \ln p_i + (1 - y_i) \ln(1 - p_i) \Big] \quad (\text{Binary Cross-Entropy의 합})
$$

$$
-\ln L_{\text{Categorical}}(\theta) = -\sum_{i=1}^{n} \sum_{k} y_{ik} \ln p_{ik} \quad (\text{Categorical Cross-Entropy의 합})
$$

- **보너스 정보 이론** (`src/probability.py`, 자연로그 $\ln$ 기준 단위 `nat`, `eps=1e-12`):

$$
H(P) = -\sum_i p_i \ln p_i, \qquad
D_{\mathrm{KL}}(P \| Q) = \sum_i p_i \ln \frac{p_i}{q_i}, \qquad
H(P, Q) = -\sum_i p_i \ln q_i = H(P) + D_{\mathrm{KL}}(P \| Q)
$$

참 분포 $P$가 고정되어 있으면 $H(P)$는 상수이므로, Cross-Entropy 최소화는 곧 KL-Divergence 최소화와 동치입니다.

---

## 주요 파라미터 및 옵션 선택 근거

- `python scripts/run.py`: 데이터 준비, 계산, 시각화, evidence 로그 저장을 한 번에 재현하는 단일 진입점
- `Power Iteration tol=1e-10`: 요구 기준(5% 이내)보다 엄격한 수렴 허용 오차로 대칭 행렬의 정밀 일치 확인
- `unit_circle num_points=720`: 다각형 Shoelace 면적 근사 오차를 최소화하기 위한 샘플 수
- `central_difference h=1e-5`: 절단 오차(truncation error)와 부동소수점 상쇄 오차(cancellation) 사이의 균형점
- `Vanilla GD lr=0.1`: $x^2 + y^2$에서 안정 수축 계수 `0.8`로 원점 수렴을 관찰하는 기준값
- `divergence lr=1.1`: `lr ≥ 0.5` 범위에서 $|1 - 2\eta| > 1$ 발산 궤적을 명확히 보여주는 설정
- `elliptic lr=0.01`: $x^2 + 10y^2$의 큰 y축 곡률(기울기 `20y`)에서 Vanilla GD 안정성을 유지하며 Momentum 누적 효과를 비교하는 값
- `Adam lr=0.12` (보너스): Adam은 2차 모멘트 $\sqrt{\hat{v}_t}$로 기울기를 정규화해 스텝 크기가 대략 $\pm \eta$ 수준이 되므로, `(5, 5)`에서 100회 내 원점 부근에 도달하도록 `src/optimizer.py` 기본값(`0.05`)보다 큰 `0.12`를 적용

---

## 제약 사항 준수, 품질 관리 및 문제 해결

### 제약 사항 및 품질 통제

- **허용 라이브러리 준수**: PyTorch, TensorFlow, JAX, scikit-learn을 전혀 사용하지 않고 순수 NumPy와 Matplotlib/Seaborn만 사용했습니다.
- **검증 함수 격리**: `np.linalg.eig`는 오직 `scripts/run.py`의 Power Iteration 비교 검증에만 사용하며 `power_iteration()` 내부에는 포함하지 않았습니다.
- **수치 안정성**: `softmax` 최댓값 시프트, 중심차분 `h=1e-5` 고정, `src/probability.py`의 정보 이론 함수(`entropy`, `kl_divergence`, `cross_entropy`) 로그 계산 시 `eps=1e-12`를 적용했습니다.
- **산출물 및 테스트 범위**: `outputs/`(12개 PNG), `evidence/`(2개 텍스트 로그), `docs/a2-1_ai_math_presentation.html`을 저장소에 포함했습니다. `tests/`의 12개 단위 테스트는 필수 모듈 핵심 API를 검증하며(보너스 함수인 `Adam`·정보 이론 3종은 `scripts/run.py` 실행 결과와 `evidence/summary.txt`로 검증), 재현 가능한 Docker 환경까지 제공합니다.

### 문제 해결 절차

- `ModuleNotFoundError: No module named 'src...'`: 저장소 루트 디렉토리에서 `python scripts/run.py` 또는 `python -m pytest`를 실행합니다.
- Matplotlib GUI 창 오류: `scripts/run.py`는 `Agg` 백엔드를 강제하므로 헤드리스 환경에서도 PNG가 정상 생성됩니다.
- `grace_hopper.jpg` 샘플 누락: `pip install -r requirements.txt`로 Matplotlib를 재설치합니다(스크립트에 합성 패턴 폴백이 있으나 정상 재현은 번들 샘플 기준).
- Power Iteration 벡터 부호가 반대인 경우: $v$와 $-v$는 동일한 1차원 고유공간을 의미하므로 고유값과 방향 일치 여부(내적 절댓값 1)로 판단합니다.

---

## 최종 검증 기록

```powershell
python scripts/run.py
python -m pytest tests/test_linear_algebra.py tests/test_calculus.py tests/test_optimizer.py tests/test_probability.py -q
```

- `scripts/run.py` 실행으로 `outputs/` PNG 12종, `evidence/summary.txt`, `evidence/backprop_numpy_check.txt`가 재현되었습니다.
- `pytest` 단위 테스트 **12개 모두 통과**했습니다.
