---
title: 연구하며 자주 만나는 수학 공식
description: 급할 때는 맨 위 공식표만, 까먹었을 때는 증명과 예제까지.
date: 2026-12-23
---

## Cheat sheet
{: #cheat-sheet}

| 이름 | 공식 | 언제 꺼내나 |
| :--- | :--- | :--- |
| [Gaussian 적분](#gaussian-integral) | $$\displaystyle\int_{-\infty}^{\infty} e^{-ax^2+bx}\,dx=\sqrt{\frac{\pi}{a}}\;e^{b^2/4a}$$ | 정규화 상수, characteristic function |
| [1D normal](#normal-1d) | $$\displaystyle\frac{1}{\sqrt{2\pi\sigma^2}}\exp\!\Big(-\frac{(x-\mu)^2}{2\sigma^2}\Big)$$ | MSE loss의 확률적 해석, score |
| [Multivariate normal](#normal-nd) | $$\displaystyle\frac{1}{(2\pi)^{d/2}(\det\Sigma)^{1/2}}\exp\!\Big(-\tfrac12(x-\mu)^\top\Sigma^{-1}(x-\mu)\Big)$$ | latent, noise, embedding 분포 |
| [Trace trick](#kl) | $$\mathbb E[x^\top A x]=\operatorname{tr}(A\Sigma)+\mu^\top A\mu$$ | 이차형식의 기댓값 |
| [Gaussian KL](#kl) | $$\tfrac12\Big[\operatorname{tr}(\Sigma_1^{-1}\Sigma_0)+\Delta^\top\Sigma_1^{-1}\Delta-d+\log\tfrac{\det\Sigma_1}{\det\Sigma_0}\Big]$$ | VAE, diffusion, latent world model |
| [KL, 공분산이 같을 때](#kl) | $$\tfrac12\,\Delta^\top\Sigma^{-1}\Delta$$ | KL이 MSE로 바뀌는 지점 |
| [조건부 평균](#conditioning) | $$\mu_1+\Sigma_{12}\Sigma_{22}^{-1}(x_2-\mu_2)$$ | denoising, DDPM posterior, Kalman |
| [조건부 공분산](#conditioning) | $$\Sigma_{11}-\Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}$$ | 관측 후 남는 불확실성 |
| [JVP](#jvp) | $$\displaystyle J_f(x)\,v=\frac{d}{d\varepsilon}f(x+\varepsilon v)\Big\rvert_{\varepsilon=0}$$ | MeanFlow, consistency model |
| [1을 곱하는 trick](#multiply-one) | $$\displaystyle\mathbb E_p[f]=\mathbb E_q\Big[f\,\frac pq\Big],\quad \nabla p=p\,\nabla\log p$$ | 적분을 기댓값으로, policy gradient |
| [Exp-log trick](#exp-log) | $$\displaystyle\log\sum_ie^{a_i}=m+\log\sum_ie^{a_i-m}$$ | 수치 안정성, InfoNCE, 양수 제약 |
| [Jensen 부등식](#jensen) | $$\log\mathbb E[X]\ge\mathbb E[\log X]$$ | ELBO, KL이 0 이상 |

표기: $$\Delta=\mu_1-\mu_0$$, $$d$$는 차원, KL은 $$D_{\mathrm{KL}}(\mathcal N(\mu_0,\Sigma_0)\,\Vert\,\mathcal N(\mu_1,\Sigma_1))$$ 방향이다. 공분산은 모두 역행렬이 있다고 둔다.

1~5절은 Gaussian 계산, 6절은 미분, 7~9절은 식을 바꾸는 trick이다. 따로 보이지만 한 흐름으로 이어진다. 7~9절로 log-likelihood를 ELBO로 바꾸면 Gaussian끼리의 KL이 남고, 1~5절이 그것을 MSE로 만든다. JVP는 그다음 세대인 few-step 생성 모델에서 등장한다.

## 1. Gaussian 적분
{: #gaussian-integral}

$$
\int_{-\infty}^{\infty} e^{-ax^2}\,dx=\sqrt{\frac{\pi}{a}}\qquad(a>0)
$$

| 피적분함수 | $$a$$ | 값 |
| :--- | :--- | :--- |
| $$e^{-x^2}$$ | $$1$$ | $$\sqrt{\pi}\approx1.772$$ |
| $$e^{-x^2/2}$$ | $$1/2$$ | $$\sqrt{2\pi}\approx2.507$$ |
| $$e^{-2x^2}$$ | $$2$$ | $$\sqrt{\pi/2}\approx1.253$$ |

**헷갈리는 지점.** 값이 $$\sqrt\pi$$인 것은 $$e^{-x^2}$$이다. $$a$$가 커지면 종 모양이 좁아지므로 넓이는 줄어야 한다. 이 방향만 기억하면 $$\pi a$$인지 $$\pi/a$$인지 틀리지 않는다.

<details>
<summary>증명: 제곱해서 극좌표로</summary>

$$e^{-ax^2}$$의 부정적분은 초등함수로 쓸 수 없다. 대신 구하려는 값 $$I$$를 제곱하면 2차원 적분이 되고, 원 대칭이 생긴다.

$$
I^2=\iint e^{-a(x^2+y^2)}\,dx\,dy=\int_0^{2\pi}\!\!\int_0^\infty e^{-ar^2}\,r\,dr\,d\theta
$$

극좌표로 바꿀 때 나온 $$r$$ 덕분에 이제 적분이 된다.

$$
I^2=2\pi\Big[-\frac{1}{2a}e^{-ar^2}\Big]_0^\infty=\frac{\pi}{a}
$$

$$I>0$$이므로 $$I=\sqrt{\pi/a}$$이다.

</details>

**일차항이 붙은 경우.** 완전제곱식으로 만들면 평행이동한 같은 적분이다.

$$
-ax^2+bx=-a\Big(x-\frac{b}{2a}\Big)^2+\frac{b^2}{4a}
\;\;\Rightarrow\;\;
\int e^{-ax^2+bx}\,dx=\sqrt{\frac{\pi}{a}}\,e^{b^2/4a}
$$

$$b=ic$$를 넣고 실수부를 보면 $$\int\cos(cx)\,e^{-ax^2}dx=\sqrt{\pi/a}\;e^{-c^2/4a}$$도 얻는다. 다차원에서는 다음과 같다.

$$
\int_{\mathbb R^d}\exp\!\Big(-\tfrac12x^\top Ax+b^\top x\Big)dx=\frac{(2\pi)^{d/2}}{(\det A)^{1/2}}\exp\!\Big(\tfrac12b^\top A^{-1}b\Big)
$$

### 연구에서: SIGReg의 세 적분

[LeJEPA](https://arxiv.org/abs/2511.08544)(Balestriero & LeCun, 2025)는 embedding이 등방 Gaussian을 따르도록 SIGReg로 규제한다. Embedding을 임의의 방향으로 1차원 투영한 뒤, 투영값 $$x_1,\dots,x_N$$이 $$\mathcal N(0,1)$$과 얼마나 다른지를 characteristic function의 차이로 잰다.

$$
N\int\big\lvert\hat\varphi(t)-e^{-t^2/2}\big\rvert^2\,w(t)\,dt,\qquad \hat\varphi(t)=\frac1N\sum_j e^{itx_j}
$$

$$w(t)=e^{-t^2}$$으로 두고 제곱을 전개하면 세 항이 모두 위의 공식 하나로 계산된다.

| 항 | 적분 | 값 |
| :--- | :--- | :--- |
| 샘플과 샘플 | $$\int\cos\big(t(x_i-x_j)\big)e^{-t^2}dt$$ | $$\sqrt{\pi}\;e^{-(x_i-x_j)^2/4}$$ |
| 샘플과 목표 | $$\int\cos(tx_j)\,e^{-3t^2/2}dt$$ | $$\sqrt{2\pi/3}\;e^{-x_j^2/6}$$ |
| 목표와 목표 | $$\int e^{-2t^2}dt$$ | $$\sqrt{\pi/2}$$ |

첫 번째 항은 모든 샘플 쌍을 봐야 해서 $$O(N^2)$$이다. 논문은 닫힌 형태 대신 $$t$$를 17개 정도의 점으로 나눠 수치 적분하고, 그래서 비용이 batch 크기에 선형이다. 닫힌 형태가 있다고 항상 그쪽을 쓰는 것은 아니라는 좋은 예다.

## 2. 1D normal
{: #normal-1d}

$$
p(x)=\frac{1}{\sqrt{2\pi\sigma^2}}\exp\!\Big(-\frac{(x-\mu)^2}{2\sigma^2}\Big)
$$

앞의 상수는 외울 필요가 없다. 1절에 $$a=\frac{1}{2\sigma^2}$$을 넣으면 넓이가 $$\sqrt{2\pi\sigma^2}$$이고, 확률의 합이 1이 되도록 나눈 것뿐이다.

<details>
<summary>증명: 평균이 μ, 분산이 σ²인 이유</summary>

$$y=x-\mu$$로 옮기면 $$y\,e^{-y^2/2\sigma^2}$$은 홀함수라 적분이 0이고, 따라서 $$\mathbb E[x]=\mu$$이다.

분산은 1절의 식을 $$a$$로 미분해서 얻는다.

$$
-\frac{d}{da}\int e^{-ay^2}dy=\int y^2e^{-ay^2}dy=\frac{\sqrt\pi}{2}a^{-3/2}
$$

이것을 정규화 상수 $$\sqrt{\pi/a}$$로 나누면 $$\mathbb E[y^2]=\frac{1}{2a}=\sigma^2$$이다.

</details>

**같이 기억할 두 가지**

$$
-\log p(x)=\frac{(x-\mu)^2}{2\sigma^2}+\frac12\log(2\pi\sigma^2),\qquad
\underbrace{\frac{d}{dx}\log p(x)}_{\text{score}}=-\frac{x-\mu}{\sigma^2}
$$

**예제.** $$\mathcal N(3,4)$$에서 $$x=5$$의 score는 $$-(5-3)/4=-0.5$$이다. 음수이므로 값을 줄이는 방향, 즉 평균 쪽을 가리킨다.

### 연구에서: MSE와 score

- **MSE loss.** 모델 출력이 평균이고 $$\sigma$$가 고정이면, negative log-likelihood는 상수배와 상수항을 빼고 MSE와 같다. MSE로 학습한다는 것은 오차가 고정 분산의 Gaussian이라고 가정한 것과 같다. 미래 프레임처럼 답이 여러 개인 문제에서 MSE가 흐릿한 평균을 내놓는 것도 여기서 이해할 수 있다. MSE의 최적해는 조건부 평균이다.
- **Score와 noise.** $$x_t=\sqrt{\bar\alpha_t}\,x_0+\sqrt{1-\bar\alpha_t}\,\epsilon$$이면 $$\nabla_{x_t}\log q(x_t\mid x_0)=-\epsilon/\sqrt{1-\bar\alpha_t}$$이다. Noise를 맞히는 모델이 score를 배우는 모델로 해석되는 이유다.

## 3. Multivariate normal
{: #normal-nd}

$$
p(x)=\frac{1}{(2\pi)^{d/2}(\det\Sigma)^{1/2}}\exp\!\Big(-\frac12(x-\mu)^\top\Sigma^{-1}(x-\mu)\Big)
$$

1D 공식과 나란히 놓으면 대응이 보인다. $$(x-\mu)^2/\sigma^2$$이 $$(x-\mu)^\top\Sigma^{-1}(x-\mu)$$로, $$\sigma$$가 $$(\det\Sigma)^{1/2}$$로 바뀌었다. 지수의 이차형식은 Mahalanobis 거리의 제곱으로, 분산이 큰 방향의 차이는 작게 쳐주는 거리다.

<details>
<summary>증명: 독립인 1D normal에서 만들기</summary>

독립인 $$z_i\sim\mathcal N(0,1)$$ $$d$$개의 결합 밀도는 1D 밀도의 곱이다.

$$
p(z)=(2\pi)^{-d/2}\exp\!\Big(-\tfrac12z^\top z\Big)
$$

$$\Sigma=LL^\top$$로 분해하고 $$x=\mu+Lz$$로 변환한다. 그러면 $$\operatorname{Cov}(x)=L\,\mathbb E[zz^\top]L^\top=\Sigma$$이다. 변수변환 공식에서 $$z=L^{-1}(x-\mu)$$이고 밀도에는 $$\lvert\det L\rvert^{-1}$$이 곱해진다.

$$
z^\top z=(x-\mu)^\top L^{-\top}L^{-1}(x-\mu)=(x-\mu)^\top\Sigma^{-1}(x-\mu),\qquad \lvert\det L\rvert=(\det\Sigma)^{1/2}
$$

두 식을 대입하면 끝난다. $$x=\mu+Lz$$는 VAE의 reparameterization trick과 같은 식이다.

</details>

**선형 변환과 합.** Gaussian은 두 연산에 대해 닫혀 있다.

$$
Ax+b\sim\mathcal N(A\mu+b,\;A\Sigma A^\top),\qquad
x\perp y\;\Rightarrow\;x+y\sim\mathcal N(\mu_x+\mu_y,\;\Sigma_x+\Sigma_y)
$$

**예제.** $$\mu=0$$, $$\Sigma=\begin{pmatrix}2&1\\1&2\end{pmatrix}$$이면 $$\det\Sigma=3$$, $$\Sigma^{-1}=\frac13\begin{pmatrix}2&-1\\-1&2\end{pmatrix}$$이다. 원점에서 똑같이 $$\sqrt2$$만큼 떨어진 두 점을 비교해 보자.

- $$x=(1,1)$$: Mahalanobis 제곱은 $$2/3$$
- $$x=(1,-1)$$: Mahalanobis 제곱은 $$2$$

두 변수가 양의 상관이므로 $$(1,1)$$이 더 그럴듯하다. 고유값이 $$(1,1)$$ 방향은 3, $$(1,-1)$$ 방향은 1인 것과도 맞는다.

### 연구에서: 한 번에 noise 넣기, 등방 embedding

- **DDPM의 한 번에 noise 넣기.** [DDPM](https://arxiv.org/abs/2006.11239)(Ho et al., 2020)의 한 step은 $$x_t=\sqrt{\alpha_t}\,x_{t-1}+\sqrt{\beta_t}\,\epsilon_t$$이고 $$\beta_t=1-\alpha_t$$이다. 독립 Gaussian의 합은 분산만 더하면 되므로 $$q(x_t\mid x_0)=\mathcal N(\sqrt{\bar\alpha_t}\,x_0,\,(1-\bar\alpha_t)I)$$가 된다. 분산을 확인하면 $$\alpha_t(1-\bar\alpha_{t-1})+(1-\alpha_t)=1-\bar\alpha_t$$이다. 학습 때 $$t$$번 반복하지 않아도 되는 근거다.
- **공분산은 표현의 모양이다.** Embedding 공분산의 고유값이 몇 개만 크면 일부 방향만 쓰는 상태이고, 심해지면 dimensional collapse다. LeJEPA가 목표로 삼는 $$\Sigma=I$$는 모든 방향을 고르게 쓰는 상태다.
- **고차원에서는 직관이 바뀐다.** $$z\sim\mathcal N(0,I_d)$$이면 $$\mathbb E\lVert z\rVert^2=d$$이고, 샘플은 대부분 반지름 $$\sqrt d$$ 근처의 껍질에 있다. 밀도가 가장 높은 원점에는 샘플이 거의 없다. Gaussian noise 두 개를 선형 보간하면 norm이 작아져 문제가 되는 이유이고, 이때 slerp를 쓰기도 한다.

## 4. Gaussian KL divergence
{: #kl}

$$p=\mathcal N(\mu_0,\Sigma_0)$$, $$q=\mathcal N(\mu_1,\Sigma_1)$$일 때

$$
D_{\mathrm{KL}}(p\,\Vert\,q)=\frac12\Big[\operatorname{tr}(\Sigma_1^{-1}\Sigma_0)+(\mu_1-\mu_0)^\top\Sigma_1^{-1}(\mu_1-\mu_0)-d+\log\frac{\det\Sigma_1}{\det\Sigma_0}\Big]
$$

항마다 역할이 있다. 두 번째 항은 평균의 차이를, 나머지 세 항은 합쳐서 공분산의 차이를 잰다. $$\Sigma_0=\Sigma_1$$이면 $$\operatorname{tr}(I)-d+\log1=0$$으로 사라진다. 평균의 차이도 $$\Sigma_0$$도 **두 번째 인자 $$q$$의** 공분산 $$\Sigma_1$$을 기준으로 잰다는 점에 주의한다.

### Trace trick

증명의 핵심 도구다. 스칼라는 자기 자신의 trace와 같고, trace 안에서는 순서를 돌릴 수 있다.

$$
x^\top Ax=\operatorname{tr}(x^\top Ax)=\operatorname{tr}(Axx^\top)
$$

이렇게 쓰는 이유는 기댓값 때문이다. $$A$$가 상수이면 랜덤한 부분이 $$xx^\top$$로 모이고, trace와 기댓값은 둘 다 선형이라 순서를 바꿀 수 있다.

$$
\mathbb E[x^\top Ax]=\operatorname{tr}\big(A\,\mathbb E[xx^\top]\big)=\operatorname{tr}(A\Sigma)+\mu^\top A\mu
$$

마지막에는 $$\mathbb E[xx^\top]=\Sigma+\mu\mu^\top$$를 썼다. Gaussian이 아니어도 성립한다.

<details>
<summary>증명: 일반 KL 공식</summary>

정의대로 로그 밀도의 차이를 $$p$$로 평균낸다. $$(2\pi)^{d/2}$$는 서로 지워진다.

$$
D_{\mathrm{KL}}=\frac12\,\mathbb E_p\Big[\log\frac{\det\Sigma_1}{\det\Sigma_0}-(x-\mu_0)^\top\Sigma_0^{-1}(x-\mu_0)+(x-\mu_1)^\top\Sigma_1^{-1}(x-\mu_1)\Big]
$$

**가운데 항.** Trace trick을 쓰면 $$d$$가 나온다.

$$
\mathbb E_p\big[(x-\mu_0)^\top\Sigma_0^{-1}(x-\mu_0)\big]=\operatorname{tr}(\Sigma_0^{-1}\Sigma_0)=\operatorname{tr}(I)=d
$$

**마지막 항.** $$x-\mu_1$$은 $$p$$ 아래에서 평균이 $$\mu_0-\mu_1$$, 공분산이 $$\Sigma_0$$이므로 다시 trace trick을 쓴다.

$$
\mathbb E_p\big[(x-\mu_1)^\top\Sigma_1^{-1}(x-\mu_1)\big]=\operatorname{tr}(\Sigma_1^{-1}\Sigma_0)+(\mu_0-\mu_1)^\top\Sigma_1^{-1}(\mu_0-\mu_1)
$$

세 항을 모으면 공식이 된다.

</details>

### 특수한 경우

| 조건 | $$D_{\mathrm{KL}}$$ | 쓰이는 곳 |
| :--- | :--- | :--- |
| 공분산이 같음, $$\Sigma_0=\Sigma_1=\Sigma$$ | $$\tfrac12(\mu_1-\mu_0)^\top\Sigma^{-1}(\mu_1-\mu_0)$$ | 평균만 학습할 때 |
| 같은 등방 공분산, $$\Sigma=\sigma^2I$$ | $$\dfrac{\lVert\mu_1-\mu_0\rVert^2}{2\sigma^2}$$ | DDPM, MSE |
| 평균이 같음, $$\mu_0=\mu_1$$ | $$\tfrac12\Big[\operatorname{tr}(\Sigma_1^{-1}\Sigma_0)-d+\log\tfrac{\det\Sigma_1}{\det\Sigma_0}\Big]$$ | 공분산 모양 비교 |
| 둘 다 대각 | $$\displaystyle\sum_j\Big[\log\frac{\sigma_{1j}}{\sigma_{0j}}+\frac{\sigma_{0j}^2+(\mu_{0j}-\mu_{1j})^2}{2\sigma_{1j}^2}-\frac12\Big]$$ | latent world model |
| 대각과 $$\mathcal N(0,I)$$ | $$\displaystyle\frac12\sum_j\big(\mu_j^2+\sigma_j^2-1-\log\sigma_j^2\big)$$ | VAE |

공분산이 같으면 KL이 대칭이 된다. 일반적으로는 아니다.

**예제.** 1D에서 방향을 바꿔 계산해 보자.

- $$D_{\mathrm{KL}}(\mathcal N(1,1)\,\Vert\,\mathcal N(0,4))=\log2+\frac{1+1}{8}-\frac12\approx0.443$$
- $$D_{\mathrm{KL}}(\mathcal N(0,4)\,\Vert\,\mathcal N(1,1))=\log\frac12+\frac{4+1}{2}-\frac12\approx1.307$$

넓은 분포를 좁은 분포로 설명하려 할 때 벌점이 더 크다. $$p$$가 샘플을 내는 곳에 $$q$$의 밀도가 거의 없기 때문이다.

### 연구에서: VAE, DDPM, latent world model

- **VAE.** [Kingma & Welling (2013)](https://arxiv.org/abs/1312.6114)의 regularizer가 표의 마지막 줄이다. 닫힌 형태라서 이 항에는 샘플링 분산이 없다.
- **DDPM.** 학습 목표는 step마다 두 Gaussian의 KL이다. Reverse 분산 $$\sigma_t^2I$$를 학습하지 않고 고정하므로 trace와 log det 항은 파라미터와 무관한 상수가 되고, 평균의 차이만 남는다.

$$
L_{t-1}=\mathbb E_q\Big[\frac{1}{2\sigma_t^2}\big\lVert\tilde\mu_t(x_t,x_0)-\mu_\theta(x_t,t)\big\rVert^2\Big]+C
$$

- **Latent world model.** [PlaNet](https://arxiv.org/abs/1811.04551)(Hafner et al., 2018)은 관측을 본 posterior와 관측 없이 예측한 prior를 둘 다 Gaussian으로 두고 그 KL을 줄인다. 한 step 예측이 관측 후의 믿음과 가까워지도록 만드는 항이다.

## 5. Gaussian conditioning
{: #conditioning}

$$
\begin{pmatrix}x_1\\x_2\end{pmatrix}\sim\mathcal N\!\left(\begin{pmatrix}\mu_1\\\mu_2\end{pmatrix},\begin{pmatrix}\Sigma_{11}&\Sigma_{12}\\\Sigma_{21}&\Sigma_{22}\end{pmatrix}\right)
$$

이면 $$x_1\mid x_2$$도 Gaussian이고, 평균과 공분산은 다음과 같다.

$$
\mathbb E[x_1\mid x_2]=\mu_1+\Sigma_{12}\Sigma_{22}^{-1}(x_2-\mu_2),\qquad
\operatorname{Cov}[x_1\mid x_2]=\Sigma_{11}-\Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}
$$

**말로 읽기.** 평균은 "원래 예상 + gain × 예상 밖의 정도"이고, 공분산은 "원래 불확실성 − 관측이 설명한 만큼"이다. 조건부 공분산에는 $$x_2$$의 값이 들어 있지 않다. 무엇을 관측했는지만 중요하고 어떤 값이 나왔는지는 상관없다. 일반적인 분포에서는 보통 성립하지 않는 성질이다.

<details>
<summary>증명: x₂와 무관한 부분을 떼어내기</summary>

Block 역행렬을 전개하는 방법도 있지만, 이쪽이 짧고 의미도 보인다. $$G=\Sigma_{12}\Sigma_{22}^{-1}$$로 두고 $$x_1$$에서 $$x_2$$로 설명되는 부분을 뺀다.

$$
u=x_1-Gx_2
$$

$$u$$와 $$x_2$$의 공분산을 계산하면 0이다.

$$
\operatorname{Cov}(u,x_2)=\Sigma_{12}-\Sigma_{12}\Sigma_{22}^{-1}\Sigma_{22}=0
$$

$$(u,x_2)$$는 결합 Gaussian의 선형 변환이라 역시 결합 Gaussian이고, 이 경우 공분산이 0이면 독립이다. 따라서 $$x_2$$를 알아도 $$u$$의 분포는 그대로다. $$x_1=u+Gx_2$$에서 $$x_2$$는 이제 상수이므로

$$
\mathbb E[x_1\mid x_2]=\mathbb E[u]+Gx_2=\mu_1-G\mu_2+Gx_2
$$

$$
\operatorname{Cov}[x_1\mid x_2]=\operatorname{Cov}(u)=\Sigma_{11}-\Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}
$$

이다.

</details>

**Gaussian이 아니라면?** 위의 평균 식은 여전히 가장 좋은 **선형** 예측이고, 공분산 식은 그 예측의 오차 공분산이다. 다만 진짜 조건부 평균과 같다는 보장은 없다.

**예제: 1D denoising.** $$x_0\sim\mathcal N(0,1)$$에 noise를 더해 $$y=x_0+\sigma\epsilon$$를 관측했다. $$\Sigma_{12}=1$$, $$\Sigma_{22}=1+\sigma^2$$이므로

$$
\mathbb E[x_0\mid y]=\frac{y}{1+\sigma^2},\qquad \operatorname{Var}[x_0\mid y]=\frac{\sigma^2}{1+\sigma^2}
$$

$$\sigma=1$$, $$y=2$$이면 평균 1, 분산 0.5다. 관측의 절반만 믿고 나머지는 prior 쪽으로 당긴다. $$\sigma$$가 커질수록 관측을 무시하고 0을 답한다.

### 연구에서: DDPM posterior와 Kalman filter

**DDPM posterior.** $$q(x_{t-1}\mid x_t,x_0)$$를 이 공식으로 바로 구할 수 있다. $$x_0$$를 고정하면 $$(x_{t-1},x_t)$$는 결합 Gaussian이고 필요한 값은 평균 둘, 분산 둘, 공분산 하나다.

| 항목 | 값 |
| :--- | :--- |
| $$x_{t-1}$$의 평균, 분산 | $$\sqrt{\bar\alpha_{t-1}}\,x_0,\quad 1-\bar\alpha_{t-1}$$ |
| $$x_t$$의 평균, 분산 | $$\sqrt{\bar\alpha_t}\,x_0,\quad 1-\bar\alpha_t$$ |
| 둘의 공분산 | $$\sqrt{\alpha_t}\,(1-\bar\alpha_{t-1})$$ |

<details>
<summary>대입해서 DDPM 식 얻기</summary>

평균 식에 대입한다.

$$
\tilde\mu_t=\sqrt{\bar\alpha_{t-1}}\,x_0+\frac{\sqrt{\alpha_t}(1-\bar\alpha_{t-1})}{1-\bar\alpha_t}\big(x_t-\sqrt{\bar\alpha_t}\,x_0\big)
$$

$$x_0$$의 계수를 모은다. $$\sqrt{\alpha_t}\sqrt{\bar\alpha_t}=\alpha_t\sqrt{\bar\alpha_{t-1}}$$이고 $$\alpha_t\bar\alpha_{t-1}=\bar\alpha_t$$이므로

$$
\sqrt{\bar\alpha_{t-1}}\cdot\frac{(1-\bar\alpha_t)-\alpha_t(1-\bar\alpha_{t-1})}{1-\bar\alpha_t}=\frac{\sqrt{\bar\alpha_{t-1}}\,(1-\alpha_t)}{1-\bar\alpha_t}
$$

분산도 같은 소거로 정리된다.

$$
\tilde\beta_t=(1-\bar\alpha_{t-1})-\frac{\alpha_t(1-\bar\alpha_{t-1})^2}{1-\bar\alpha_t}=\frac{1-\bar\alpha_{t-1}}{1-\bar\alpha_t}\,\beta_t
$$

</details>

$$
\tilde\mu_t=\frac{\sqrt{\bar\alpha_{t-1}}\,\beta_t}{1-\bar\alpha_t}\,x_0+\frac{\sqrt{\alpha_t}(1-\bar\alpha_{t-1})}{1-\bar\alpha_t}\,x_t,\qquad
\tilde\beta_t=\frac{1-\bar\alpha_{t-1}}{1-\bar\alpha_t}\,\beta_t
$$

이 $$\tilde\mu_t$$가 4절의 DDPM loss에서 모델이 맞혀야 하는 정답이다.

**Kalman filter와 latent world model.** 상태의 예측이 $$z\sim\mathcal N(m,P)$$이고 관측이 $$y=Hz+n$$, $$n\sim\mathcal N(0,R)$$이면 $$\Sigma_{12}=PH^\top$$, $$\Sigma_{22}=HPH^\top+R$$이다. 대입하면 그대로 Kalman update다.

$$
K=PH^\top(HPH^\top+R)^{-1},\qquad m'=m+K(y-Hm),\qquad P'=P-KHP
$$

PlaNet 같은 모델의 "prior로 예측하고 관측으로 posterior를 만든다"는 구조는 이 과정의 비선형 버전으로 볼 수 있다. Gain을 공식으로 구하는 대신 encoder가 배운다.

**Regression target의 정체.** Diffusion의 $$x_0$$ 예측과 flow matching의 velocity 예측은 모두 MSE로 학습하므로 최적해가 조건부 평균 $$\mathbb E[\,\cdot\mid x_t]$$이다. 데이터가 Gaussian이면 이 절의 공식이 그 정답을 정확히 준다. 새 parameterization을 구현했을 때 정답을 아는 toy 테스트로 쓰기 좋다.

## 6. JVP (Jacobian-vector product)
{: #jvp}

$$f:\mathbb R^n\to\mathbb R^m$$의 Jacobian이 $$J_f(x)\in\mathbb R^{m\times n}$$일 때

$$
\operatorname{JVP}:\;J_f(x)\,v=\frac{d}{d\varepsilon}f(x+\varepsilon v)\Big\rvert_{\varepsilon=0}\in\mathbb R^m,
\qquad
\operatorname{VJP}:\;w^\top J_f(x)\in\mathbb R^n
$$

**의미.** 입력을 $$v$$ 방향으로 살짝 밀 때 출력이 변하는 속도, 즉 방향미분이다. 알고 싶은 것이 한 방향의 변화뿐이라면 $$m\times n$$ Jacobian을 만들 필요가 없다.

| | JVP | VJP |
| :--- | :--- | :--- |
| 자동미분 방식 | forward mode | reverse mode (backprop) |
| 묻는 것 | 입력을 이렇게 밀면 출력은? | 출력의 이 방향은 입력 어디서 왔나? |
| 한 번에 얻는 것 | Jacobian의 열 방향 정보 | Jacobian의 행 방향 정보 |
| 중간 activation 저장 | 필요 없음 | 필요함 |
| 유리한 경우 | 입력 방향이 적을 때 | 출력이 스칼라일 때 (loss) |

<details>
<summary>유도: forward 한 번에 같이 계산되는 이유</summary>

$$f=f_L\circ\cdots\circ f_1$$이면 chain rule은 다음과 같다.

$$
J_f\,v=J_{f_L}\cdots J_{f_2}\,(J_{f_1}v)
$$

오른쪽부터 곱하면 항상 행렬 × 벡터이고, 계산 순서가 forward pass와 같다. 그래서 각 layer에서 값과 tangent의 쌍을 함께 넘기면 된다.

$$
(h,\;\dot h)\;\longmapsto\;\big(f_\ell(h),\;J_{f_\ell}(h)\,\dot h\big)
$$

예를 들어 linear layer는 $$(Wh,\;W\dot h)$$, 원소별 activation은 $$(\phi(h),\;\phi'(h)\odot\dot h)$$이다. VJP는 왼쪽부터 곱하므로 forward가 끝난 뒤 거꾸로 가야 하고, 그래서 중간값을 저장해야 한다.

</details>

**예제.** $$f(x_1,x_2)=(x_1x_2,\;x_1^2)$$, $$x=(2,3)$$, $$v=(1,-1)$$이면

$$
J=\begin{pmatrix}x_2&x_1\\2x_1&0\end{pmatrix}=\begin{pmatrix}3&2\\4&0\end{pmatrix},\qquad Jv=\begin{pmatrix}1\\4\end{pmatrix}
$$

```python
import torch
from torch.func import jvp

f = lambda x: torch.stack([x[0] * x[1], x[0] ** 2])
x, v = torch.tensor([2.0, 3.0]), torch.tensor([1.0, -1.0])

out, tangent = jvp(f, (x,), (v,))  # out = [6, 4], tangent = [1, 4]
```

### 연구에서: 궤적을 따라가는 시간 미분

생성 모델에서 JVP가 나오는 이유는 대부분 하나다. 시간에 따라 움직이는 $$z_t$$ 위에서 네트워크 $$u(z_t,t)$$의 **전미분**이 필요하기 때문이다. $$dz_t/dt=v$$이면

$$
\frac{d}{dt}u(z_t,t)=\frac{\partial u}{\partial z}\,v+\frac{\partial u}{\partial t}\cdot1=J_u\begin{pmatrix}v\\1\end{pmatrix}
$$

이고, 이것은 tangent가 $$(v,1)$$인 JVP 한 번이다.

**MeanFlow.** [Geng et al. (2025)](https://arxiv.org/abs/2505.13447)는 순간 속도 $$v$$ 대신 구간 $$[r,t]$$의 평균 속도 $$u$$를 배워서 한 step에 생성한다. 정의에서 출발해 $$t$$로 미분하면 학습 목표가 나온다.

$$
(t-r)\,u(z_t,r,t)=\int_r^t v(z_\tau,\tau)\,d\tau
\;\;\Rightarrow\;\;
u=v-(t-r)\frac{d}{dt}u(z_t,r,t)
$$

입력이 $$(z,r,t)$$이고 $$r$$은 고정이므로 tangent는 $$(v,0,1)$$이다. 실제 학습에서는 $$v$$ 자리에 샘플마다 바로 계산되는 $$\epsilon-x$$를 넣는다. 적분을 직접 계산하지 않고 평균 속도를 배울 수 있는 것이 핵심이다.

```python
# t, r: z와 broadcast되는 shape, v = eps - x
u, dudt = jvp(u_theta, (z, r, t), (v, torch.zeros_like(r), torch.ones_like(t)))
u_target = (v - (t - r) * dudt).detach()  # stop-gradient
loss = ((u - u_target) ** 2).mean()
```

목표에 stop-gradient를 걸기 때문에 JVP를 다시 통과하는 이중 역전파가 없다. 논문은 JVP로 늘어난 시간이 전체 학습 시간의 20% 미만이라고 보고한다.

**Continuous-time consistency model.** [sCM](https://arxiv.org/abs/2410.11081)(Lu & Song, 2024)도 PF-ODE 궤적을 따라가는 $$df/dt$$가 필요하고, 네트워크 부분을 tangent $$(dx_t/dt,\,1)$$인 JVP로 구한다. 이 값이 커지면 학습이 불안정해져서 tangent normalization과 warmup을 함께 쓴다.

**Hutchinson trace estimator.** Continuous normalizing flow의 log-likelihood에는 $$\operatorname{tr}(J)$$가 필요하다. $$\mathbb E[vv^\top]=I$$인 랜덤 $$v$$를 뽑으면 Jacobian을 만들지 않고 추정할 수 있다.

$$
\mathbb E[v^\top Jv]=\operatorname{tr}\big(J\,\mathbb E[vv^\top]\big)=\operatorname{tr}(J)
$$

4절의 trace trick과 같은 식이다. [FFJORD](https://arxiv.org/abs/1810.01367)(Grathwohl et al., 2018)가 이 추정량을 쓴다. $$v^\top J v$$는 JVP와 VJP 어느 쪽으로도 계산할 수 있다.

## 7. 1을 곱하는 trick
{: #multiply-one}

값이 1인 분수를 곱해도 식은 변하지 않는다. 어떤 분수를 고르느냐로 식을 원하는 모양으로 바꾼다.

$$
\int f(x)\,p(x)\,dx=\int f(x)\,\frac{p(x)}{q(x)}\,q(x)\,dx=\mathbb E_{x\sim q}\!\left[f(x)\,\frac{p(x)}{q(x)}\right]
$$

**왜 하나.** 적분은 그대로 계산하기 어렵지만 기댓값은 샘플 평균으로 추정할 수 있다. $$q/q$$를 곱하면 적분이 "내가 샘플을 뽑을 수 있는 분포 $$q$$"의 기댓값으로 바뀐다. 조건은 하나다. $$f(x)p(x)\ne0$$인 곳에서는 $$q(x)>0$$이어야 한다.

| 곱하는 1 | 얻는 것 | 쓰이는 곳 |
| :--- | :--- | :--- |
| $$\dfrac{q(x)}{q(x)}$$ | $$\mathbb E_p[f]=\mathbb E_q\big[f\,\tfrac pq\big]$$ | importance sampling, off-policy RL |
| $$\dfrac{q(z)}{q(z)}$$ | $$\displaystyle\int p(x,z)\,dz=\mathbb E_q\Big[\tfrac{p(x,z)}{q(z)}\Big]$$ | ELBO의 첫 줄 (9절) |
| $$\dfrac{p_\theta(x)}{p_\theta(x)}$$ | $$\nabla_\theta p_\theta=p_\theta\,\nabla_\theta\log p_\theta$$ | policy gradient, score |

세 번째 줄은 **log-derivative trick**이라는 이름으로 더 유명하다.

<details>
<summary>증명: log-derivative trick과 policy gradient</summary>

Chain rule에서 $$\nabla\log p=\nabla p/p$$이므로, $$p/p$$를 곱하면 바로 나온다.

$$
\nabla_\theta p_\theta(x)=p_\theta(x)\,\frac{\nabla_\theta p_\theta(x)}{p_\theta(x)}=p_\theta(x)\,\nabla_\theta\log p_\theta(x)
$$

기댓값의 gradient에 쓰면 다시 기댓값이 된다.

$$
\nabla_\theta\,\mathbb E_{p_\theta}[f(x)]=\int f(x)\,\nabla_\theta p_\theta(x)\,dx=\mathbb E_{p_\theta}\big[f(x)\,\nabla_\theta\log p_\theta(x)\big]
$$

$$f$$를 미분할 필요가 없다는 점이 핵심이다. $$f=1$$을 넣으면 $$\mathbb E_{p_\theta}[\nabla_\theta\log p_\theta]=0$$도 얻는다. (미분과 적분의 순서를 바꿀 수 있다고 가정한다.)

</details>

**예제: 드문 사건의 확률.** $$x\sim\mathcal N(0,1)$$일 때 $$P(x>3)\approx0.00135$$를 샘플 10,000개로 추정해 보자.

- 그대로 뽑으면 3을 넘는 샘플이 평균 13.5개뿐이라 상대 오차가 약 27%다.
- $$q=\mathcal N(3,1)$$에서 뽑고 가중치 $$p/q=e^{-3x+4.5}$$를 곱하면 상대 오차가 약 1.8%로 준다.

반대로 $$q$$가 $$p$$보다 꼬리가 얇으면 일부 샘플의 가중치가 폭발해서 분산이 오히려 커진다. $$q$$를 잘 고르는 것이 이 방법의 전부다.

### 연구에서: marginal score와 off-policy 학습

- **Denoising score matching이 성립하는 이유.** 우리가 원하는 것은 marginal score $$\nabla\log p_t(x_t)$$인데, 계산할 수 있는 것은 조건부 score $$\nabla\log q(x_t\mid x_0)$$뿐이다. 1을 곱하는 trick이 둘을 잇는다.

$$
\nabla\log p_t(x_t)=\frac{\int p(x_0)\,\nabla q(x_t\mid x_0)\,dx_0}{p_t(x_t)}=\int\underbrace{\frac{p(x_0)\,q(x_t\mid x_0)}{p_t(x_t)}}_{p(x_0\mid x_t)}\nabla\log q(x_t\mid x_0)\,dx_0
$$

즉 marginal score는 조건부 score의 조건부 평균 $$\mathbb E[\nabla\log q(x_t\mid x_0)\mid x_t]$$이다. MSE의 최적해가 조건부 평균이므로, 조건부 score를 맞히도록 학습하면 marginal score를 배우게 된다. Flow matching에서 조건부 velocity로 학습해도 되는 이유도 같은 구조다.

- **PPO 계열 RL.** 이전 policy로 모은 샘플을 재사용하려고 $$\pi_\theta(a\mid s)/\pi_{\text{old}}(a\mid s)$$를 곱한다. 이 비율이 1에서 너무 멀어지면 분산이 커지므로 clipping을 건다.

**사촌 격 trick: 0을 더하기.** $$a-b=(a-c)+(c-b)$$처럼 같은 값을 더하고 뺀다. $$c$$에 평균을 넣으면 bias-variance 분해가 된다.

## 8. Exp-log trick
{: #exp-log}

$$
x=e^{\log x}\quad(x>0),\qquad \prod_i p_i=\exp\Big(\sum_i\log p_i\Big)
$$

**왜 하나.** 값은 그대로 두고 계산하는 공간만 바꾼다. 얻는 것은 세 가지다.

| 목적 | 식 | 이유 |
| :--- | :--- | :--- |
| 곱을 합으로 | $$\log\prod_ip_i=\sum_i\log p_i$$ | 작은 확률을 여러 번 곱해도 0이 되지 않는다 |
| 지수의 합을 안전하게 | $$\log\sum_ie^{a_i}=m+\log\sum_ie^{a_i-m}$$ | $$m=\max_ia_i$$로 두면 overflow가 없다 |
| 양수 제약 없애기 | $$\sigma=e^{s/2},\;\;s=\log\sigma^2$$ | 네트워크는 실수 $$s$$를 자유롭게 출력한다 |

<details>
<summary>증명: log-sum-exp의 안정화, 범위, 기울기</summary>

**안정화.** 합에서 $$e^m$$을 묶어낸다.

$$
\log\sum_ie^{a_i}=\log\Big(e^m\sum_ie^{a_i-m}\Big)=m+\log\sum_ie^{a_i-m}
$$

$$m$$이 최댓값이면 남은 지수가 모두 0 이하라 각 항이 1을 넘지 않는다.

**범위.** 항이 $$n$$개일 때 $$\sum_ie^{a_i-m}$$은 1과 $$n$$ 사이에 있으므로 log-sum-exp는 부드러운 max다.

$$
\max_ia_i\;\le\;\log\sum_ie^{a_i}\;\le\;\max_ia_i+\log n
$$

**기울기.** 미분하면 softmax가 나온다.

$$
\frac{\partial}{\partial a_j}\log\sum_ie^{a_i}=\frac{e^{a_j}}{\sum_ie^{a_i}}
$$

</details>

**예제.**

- $$a=(1000,1001)$$이면 $$e^{1000}$$은 float32는 물론 float64에서도 overflow다. 안정화한 식으로는 $$1001+\log(1+e^{-1})\approx1001.313$$이다.
- 확률 0.1을 50번 곱하면 $$10^{-50}$$이라 float32에서는 0이 된다. 로그로는 $$50\log0.1\approx-115.1$$이다.

```python
torch.logsumexp(a, dim=-1)             # log(exp(a).sum())을 직접 쓰지 않는다
ratio = (logp_new - logp_old).exp()    # 7절의 비율 p/q도 로그에서 빼고 exp
sigma = (0.5 * logvar).exp()           # 항상 양수
```

### 연구에서: contrastive loss, VAE의 logvar

- **InfoNCE.** 유사도 $$s_{ij}$$와 temperature $$\tau$$에 대한 loss를 풀어 쓰면 log-sum-exp가 그대로 보인다.

$$
-\log\frac{e^{s_{ii}/\tau}}{\sum_je^{s_{ij}/\tau}}=-\frac{s_{ii}}{\tau}+\log\sum_je^{s_{ij}/\tau}
$$

뒤 항은 부드러운 max이므로 $$\tau$$가 작을수록 가장 헷갈리는 negative에 집중한다. [CLIP](https://arxiv.org/abs/2103.00020)(Radford et al., 2021)은 logit에 곱하는 $$1/\tau$$를 $$e^{t}$$ 꼴로 두고 $$t$$를 학습한다. 항상 양수로 유지되고, 배율이 100을 넘지 않도록 제한한다.

- **VAE와 latent world model의 분산.** Encoder가 $$\log\sigma^2$$를 출력하는 구현이 흔하다. 4절의 KL에 $$\log\sigma^2$$가 이미 들어 있어서 log를 다시 취할 필요도 없다.

## 9. Jensen 부등식
{: #jensen}

$$
\varphi\text{가 볼록(convex)}:\;\varphi(\mathbb E[X])\le\mathbb E[\varphi(X)],\qquad
\log\text{는 오목(concave)}:\;\log\mathbb E[X]\ge\mathbb E[\log X]
$$

등호는 $$X$$가 상수일 때 성립한다. $$\varphi$$가 strictly convex이면 그때만 성립한다.

**방향이 헷갈리면** 분산을 떠올린다. $$x^2$$은 볼록이고 $$\mathbb E[X^2]-(\mathbb E[X])^2=\operatorname{Var}(X)\ge0$$이므로, 볼록이면 함수를 먼저 씌우고 평균낸 쪽이 크다. 오목인 log는 반대로 평균을 먼저 낸 쪽이 크다.

<details>
<summary>증명: 접선 하나로 끝내기</summary>

볼록함수는 어느 점에서 그은 접선보다도 항상 위에 있다. $$\mu=\mathbb E[X]$$에서 접선을 긋고 기울기를 $$g$$라 하면 모든 $$x$$에 대해

$$
\varphi(x)\ge\varphi(\mu)+g\,(x-\mu)
$$

이다. 양변에 기댓값을 취하면 $$\mathbb E[X-\mu]=0$$이라 일차항이 사라진다.

$$
\mathbb E[\varphi(X)]\ge\varphi(\mu)=\varphi(\mathbb E[X])
$$

오목함수는 $$-\varphi$$가 볼록이므로 부등호가 뒤집힌다.

</details>

**예제.**

- $$X$$가 1 또는 9를 반반으로 가지면 $$\log\mathbb E[X]=\log5\approx1.609$$이고 $$\mathbb E[\log X]=\frac12\log9\approx1.099$$다.
- $$Z\sim\mathcal N(0,\sigma^2)$$이고 $$X=e^Z$$이면 $$\mathbb E[\log X]=0$$이고, 1절의 적분으로 $$\log\mathbb E[X]=\sigma^2/2$$다. $$X$$가 많이 흔들릴수록 차이가 벌어진다.

<details>
<summary>따름정리: KL은 항상 0 이상</summary>

$$
-D_{\mathrm{KL}}(p\,\Vert\,q)=\mathbb E_p\Big[\log\frac{q(x)}{p(x)}\Big]\le\log\mathbb E_p\Big[\frac{q(x)}{p(x)}\Big]=\log\int_{p>0}q(x)\,dx\le\log1=0
$$

등호는 $$p=q$$일 때만 성립한다.

</details>

### 연구에서: ELBO, 세 trick이 만나는 곳

Latent variable 모델의 $$\log p(x)$$에는 계산할 수 없는 적분이 들어 있다. 앞의 trick을 순서대로 쓰면 계산할 수 있는 하한이 된다.

$$
\log p(x)=\log\int p(x,z)\,dz
\overset{\text{7절}}{=}\log\mathbb E_{q(z\mid x)}\Big[\frac{p(x,z)}{q(z\mid x)}\Big]
\overset{\text{Jensen}}{\ge}\mathbb E_{q(z\mid x)}\Big[\log\frac{p(x,z)}{q(z\mid x)}\Big]
$$

$$p(x,z)=p(x\mid z)\,p(z)$$로 나누면 익숙한 모양이 된다.

$$
\text{ELBO}=\underbrace{\mathbb E_{q(z\mid x)}[\log p(x\mid z)]}_{\text{reconstruction}}-\underbrace{D_{\mathrm{KL}}\big(q(z\mid x)\,\Vert\,p(z)\big)}_{\text{4절의 Gaussian KL}}
$$

<details>
<summary>Jensen에서 버린 양은 정확히 얼마인가</summary>

$$p(x,z)=p(z\mid x)\,p(x)$$를 ELBO에 대입한다.

$$
\text{ELBO}=\mathbb E_q\Big[\log\frac{p(z\mid x)\,p(x)}{q(z\mid x)}\Big]=\log p(x)-D_{\mathrm{KL}}\big(q(z\mid x)\,\Vert\,p(z\mid x)\big)
$$

차이는 근사 posterior와 진짜 posterior의 KL이다. $$q$$가 진짜 posterior와 같으면 $$p(x,z)/q(z\mid x)=p(x)$$가 $$z$$에 대해 상수가 되고, Jensen의 등호 조건과 정확히 맞는다.

</details>

- **VAE, PlaNet, DDPM**은 모두 이 하한을 최대화하는 데서 출발한다. DDPM은 $$z$$ 자리에 $$x_{1:T}$$를 넣은 것이다.
- **IWAE.** [Burda et al. (2015)](https://arxiv.org/abs/1509.00519)는 log 안에서 샘플 $$K$$개를 평균낸다. 평균은 덜 흔들리므로 Jensen에서 버리는 양이 줄고, $$K$$가 커질수록 하한이 느슨해지지 않는다.
- **Log 안의 평균은 편향된다.** 추정값 $$\hat p$$가 unbiased여도 $$\mathbb E[\log\hat p]\le\log p$$다. 샘플 몇 개로 likelihood를 추정해 log를 취하면 평균적으로 낮게 나온다. 논문의 NLL을 비교할 때 샘플 수를 확인해야 하는 이유다.

## 한 줄로 잇기: log-likelihood에서 MSE까지

1. $$\log p(x_0)$$의 적분에 $$q/q$$를 곱해 기댓값으로 바꾼다. (7절)
2. Jensen으로 log를 기댓값 안에 넣어 ELBO를 얻는다. (9절)
3. ELBO를 step별로 정리하면 Gaussian끼리의 KL이 된다. 확률의 곱이 log에서 합이 되기 때문이다. (8절)
4. Gaussian의 합은 Gaussian이라 $$q(x_t\mid x_0)$$가 닫힌 형태다. (3절)
5. 결합 Gaussian을 조건부로 바꿔 정답 $$\tilde\mu_t$$를 얻는다. (5절)
6. Reverse 분산을 고정해서 KL에는 평균의 차이만 남는다. (4절)
7. $$x_0$$를 $$x_t$$와 $$\epsilon$$으로 바꿔 쓰면 평균 맞히기가 noise 맞히기로 바뀐다.

$$
-\log p(x_0)\;\le\;-\text{ELBO}\;\longrightarrow\;\sum_tD_{\mathrm{KL}}\;\longrightarrow\;\lVert\tilde\mu_t-\mu_\theta\rVert^2\;\longrightarrow\;\lVert\epsilon-\epsilon_\theta(x_t,t)\rVert^2
$$

## 스스로 확인하기

<details>
<summary>1. KL에서 두 공분산이 같으면 왜 대칭이 되나?</summary>

Trace, $$d$$, log det 항이 서로 지워지고 $$\frac12\Delta^\top\Sigma^{-1}\Delta$$만 남는다. $$\Delta$$의 부호를 바꿔도 값이 같다.

</details>

<details>
<summary>2. 상관계수가 ρ인 표준 이변량 normal에서 x₂를 알면 x₁의 분산은?</summary>

$$1-\rho\cdot1^{-1}\cdot\rho=1-\rho^2$$이다. $$\rho=0.9$$여도 표준편차는 $$\sqrt{0.19}\approx0.44$$로, 생각보다 많이 남는다.

</details>

<details>
<summary>3. MeanFlow의 tangent가 (v, 0, 0)이면 무엇이 빠지나?</summary>

$$\partial u/\partial t$$ 항이 빠진다. $$z_t$$가 움직이는 효과만 남고 네트워크가 $$t$$에 직접 의존하는 효과를 놓치므로 전미분이 아니다.

</details>

<details>
<summary>4. r = t이면 MeanFlow의 목표는 무엇이 되나?</summary>

$$(t-r)$$이 0이라 목표가 $$v$$가 된다. 일반적인 flow matching과 같다.

</details>

<details>
<summary>5. X가 양수일 때 E[1/X]와 1/E[X] 중 어느 쪽이 큰가?</summary>

$$1/x$$는 $$x>0$$에서 볼록이므로 Jensen에 따라 $$\mathbb E[1/X]\ge1/\mathbb E[X]$$이다.

</details>

<details>
<summary>6. ELBO가 log p(x)와 정확히 같아지는 때는?</summary>

$$q(z\mid x)=p(z\mid x)$$일 때다. 이때 $$p(x,z)/q(z\mid x)$$가 $$z$$와 무관한 상수가 되어 Jensen의 등호가 성립한다.

</details>
