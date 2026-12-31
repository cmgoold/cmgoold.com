import numpy as np
from scipy.stats import norm
from cmdstanpy import CmdStanModel 
import matplotlib.pyplot as plt

BACKGROUNDS = {
    "light": {
        "background": "#f9f8ef",
        "highlight": "#e35336",
        "blue": "#227FA5",
        "edgecolors": "black",
    },
    "dark": {
        "background": "#0f141a",
        "highlight": "#04da75",
        "blue": "#82C8E5",
        "edgecolors": "#c5c5c5",
    },
}


def ordered_probit_rng(
    theta: list[float],
    mu: float,
    sigma: float,
    rng: np.random.Generator | None = None,
    n: int | None = None,
) -> tuple[list[float], list[int]]:
    if rng is None:
        rng = np.random.default_rng()
    K = len(theta) + 1
    thetab = np.array([-np.inf] + [*theta] + [np.inf])
    pi = norm.cdf((thetab[1:] - mu) / sigma) - norm.cdf((thetab[:-1] - mu) / sigma)
    if n is None:
        sims = rng.choice(range(1, K + 1, 1), p=pi)
    else:
        sims = rng.choice(range(1, K + 1, 1), size=n, p=pi)
    return pi, sims

def sim_data(mu: np.ndarray | None = None, sigma: np.ndarray | None = None, seed: int | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    N = 14_654
    T = 2
    K = 3
    J = K - 1
    L = 1.5
    U = K - 0.5
    t = np.array([i for i in range(T) for _ in range(N)])
    n = [i for _ in range(T) for i in range(N)]
    theta = np.arange(L, U + 1)
    if mu is None:
        mu = rng.normal(0, 10, size=2)
    if sigma is None:
        sigma = abs(rng.normal(0, 5, size=2))
    eta = mu[t]
    pi, y = zip(*[ordered_probit_rng(theta, m, s, rng) for m, s in zip(mu[t], sigma[t])])

    t1 = np.array(y)[:N]
    t2 = np.array(y)[N:]

    X = np.zeros(shape=(K, K))
    for i in range(K):
        for j in range(K):
            X[i, j] = sum((t1 == (i + 1)) * (t2 == (j + 1)))
    return (mu, sigma), pi, y, X

(mu, sigma), pi, y, X = sim_data(np.array([2.5, 1.5]), np.array([1.5, 1]), seed=1234)

model = CmdStanModel(stan_file="multinomial.stan")

data = {
    "N": int(X.sum()),
    "T": 2,
    "L": 1.5,
    "U": 2.5,
    "K": 3,
    "X": X.astype("int"),
    "learn": 1,
}

fit = model.sample(data=data, seed=1234)

style = f"blog.light.mplstyle"
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        grid = np.linspace(-2, 6, 1000)
        figsize = 6, 3
        fig, ax = plt.subplots(2, 1, figsize=figsize, sharex=True, constrained_layout=True)
        for r in range(2):
            scores = np.histogram(t1, bins=K)[0]
            pdf = norm(mu[r], sigma[r]).pdf(grid)
            ax[r].axvline(1.5, color=colors["blue"], ls=":", label=r"$\theta$")
            ax[r].axvline(2.5, color=colors["blue"], ls=":")
            ax[r].bar(range(1, K+1), scores / max(scores), label="Scores")
            ax[r].plot(grid, pdf / max(pdf), color=colors["highlight"], label="Latent scale")
            if r == 0:
                ax[r].legend(frameon=False)
            else:
                ax[r].set_xticks([-2, 1, 2, 3, 6])
            ax[r].set_title(rf"$t = ${r + 1}", loc="right")
        fig.supylabel("Density")
        plt.savefig(f"../static/simulation-example-y-{background}.png")
        plt.close()

style = f"blog.light.mplstyle"
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        grid = np.linspace(-2, 6, 1000)
        figsize = 6, 4
        R, C = K, K
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(K, K, figsize=figsize, sharey=True)
        for (r, c) in rc:
            ax[r,c].bar(0, X[r, c])
            ax[r,c].set_xticks([0])
            ij = f"{r+1}{c+1}"
            ax[r,c].set_xticklabels([rf"$x_{{{ij}}}$"])
        fig.supylabel("Frequency")
        plt.savefig(f"../static/simulation-example-joint-{background}.png")
        plt.close()


style = f"blog.light.mplstyle"
yanchor = 25
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        figsize = 7, 5
        S = fit.x_tilde_vec.shape[0]
        x_tilde = fit.x_tilde_vec.reshape((S, K, K))
        R, C = K, K
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(R, C, figsize=figsize)
        for i, (r, c) in enumerate(rc):
            mean = np.mean(x_tilde[:, r, c])
            lower, upper = np.quantile(x_tilde[:, r, c], (0.025, 0.975))
            ax[r, c].hist(x_tilde[:, r, c], bins=40)
            ax[r, c].axvline(X[r, c], ls=":") 
            ax[r, c].plot((lower, upper), (yanchor, yanchor), lw=3, color="blue")
            ax[r, c].plot(mean, yanchor, marker="o", color="blue")
            ij = f"{r+1}{c+1}"
            ax[r,c].set_xlabel(rf"$\tilde{{x}}_{{{ij}}}$")
            if c >= 1:
                ax[r, c].set_yticks([])
        fig.supylabel("Frequency")
        fig.supxlabel(r"$\mathbf{X}$")
        plt.savefig(f"../static/simulation-example-{background}.png")
        plt.close()

style = f"blog.light.mplstyle"
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        figsize = 7, 3
        R, C = 2, 2
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(R, C, figsize=figsize, sharey=True)
        bins = 40
        params = np.array([fit.mu, fit.sigma])
        reals = np.array([mu, sigma])
        for i, (r, c) in enumerate(rc):
            ax[r, c].hist(params[r].T[c], bins=bins, label="Posterior")
            ax[r, c].axvline(reals[r][c], color="blue", ls=":", label="True")
            mean = np.mean(params[r].T[c])
            lower, upper = np.quantile(params[r].T[c], (0.025, 0.975))
            ax[r, c].plot((lower, upper), (yanchor, yanchor), lw=3, color="blue")
            ax[r, c].plot(mean, yanchor, marker="o", color="blue")
            p = "mu" if not r else "sigma"
            ax[r, c].set_xlabel(rf"$\{p}_{c+1}$")
            if not i:
                ax[r, c].legend(frameon=False, loc="upper left")
        plt.savefig(f"../static/simulation-example-parameters-{background}.png")
        plt.close()
