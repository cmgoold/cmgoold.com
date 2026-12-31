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

def sim_data(mu: np.ndarray | None = None, sigma: np.ndarray | None = None, seed: int | None = None, sigma_prior: tuple[float, float] | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    N = 1000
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
        sigma = abs(rng.normal(*sigma_prior, size=2))
    eta = mu[t]
    pi, y = zip(*[ordered_probit_rng(theta, m, s, rng) for m, s in zip(mu[t], sigma[t])])

    t1 = np.array(y)[:N]
    t2 = np.array(y)[N:]

    X = np.zeros(shape=(K, K))
    for i in range(K):
        for j in range(K):
            X[i, j] = sum((t1 == (i + 1)) * (t2 == (j + 1)))
    return (mu, sigma), pi, y, X

M = 1000
sbcdata = []
for i in range(M):
    print(f"{round(100*(i+1)/M, 2)}%")
    sbcdata.append(sim_data())

model = CmdStanModel(stan_file="multinomial.stan")

fits = [
    model.sample(
        data={
            "N": int(X.sum()),
            "T": 2,
            "K": 3,
            "L": 1.5,
            "U": 2.5,
            "X": X.astype(int),
            "learn": 1,
        },
        seed=1234,
    )
    for *_, X
    in sbcdata
]

ranks = []
for m in range(M):
    mu, sigma = sbcdata[m][0]
    X = sbcdata[m][-1]
    ranks.append([
        np.sum(fits[m].mu < mu, axis=0),
        np.sum(fits[m].sigma < sigma, axis=0),
        np.sum(fits[m].x_tilde_vec.reshape((4000, 3, 3)) < X, axis=0).reshape((9,)),
    ])


style = f"blog.light.mplstyle"
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        figsize = 6, 4
        R, C = 2, 2
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(R, C, figsize=figsize, sharey=True)
        bins = 20
        flat_ranks = [[yy for v in y for yy in v] for y in ranks]
        for i, (r, c) in enumerate(rc):
            if i > 12:
                continue
            #pranks = np.array(ranks)[:, r, c]
            pranks = [fr[i] for fr in flat_ranks]
            ax[r, c].hist(pranks, bins=bins, label="Posterior")
            p = "mu" if not r else "sigma"
            ax[r, c].set_xlabel(rf"$\{p}_{c+1}$")
        plt.savefig(f"../static/sbc-ranks-{background}.png")
        plt.close()

M = 1000
sbcdata_prior = []
for i in range(M):
    print(f"{round(100*(i+1)/M, 2)}%")
    sbcdata_prior.append(sim_data(sigma_prior=(2, 1)))

model = CmdStanModel(stan_file="multinomial.stan")

fits = [
    model.sample(
        data={
            "N": int(X.sum()),
            "T": 2,
            "K": 3,
            "L": 1.5,
            "U": 2.5,
            "X": X.astype(int),
            "learn": 1,
        },
        seed=1234,
    )
    for *_, X
    in sbcdata_prior
]

ranks_prior = []
for m in range(M):
    mu, sigma = sbcdata_prior[m][0]
    X = sbcdata_prior[m][-1]
    ranks_prior.append([
        np.sum(fits[m].mu < mu, axis=0),
        np.sum(fits[m].sigma < sigma, axis=0),
        np.sum(fits[m].x_tilde_vec.reshape((4000, 3, 3)) < X, axis=0).reshape((9,)),
    ])


style = f"blog.light.mplstyle"
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        figsize = 6, 4
        R, C = 2, 2
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(R, C, figsize=figsize, sharey=True)
        bins = 20
        flat_ranks = [[yy for v in y for yy in v] for y in ranks_prior]
        for i, (r, c) in enumerate(rc):
            if i > 12:
                continue
            #pranks = np.array(ranks)[:, r, c]
            pranks = [fr[i] for fr in flat_ranks]
            ax[r, c].hist(pranks, bins=bins, label="Posterior")
            p = "mu" if not r else "sigma"
            ax[r, c].set_xlabel(rf"$\{p}_{c+1}$")
        plt.savefig(f"../static/sbc-ranks-prior-{background}.png")
        plt.close()


def sim_simple_data(seed: int | None = None) -> tuple[np.ndarray]:
    rng = np.random.default_rng(seed)
    N = 1000
    pi = rng.dirichlet([1]*9) 
    X = rng.multinomial(N, pi)
    return pi, X

M = 1000
sbcdata_simple = []
for i in range(M):
    print(f"{round(100*(i+1)/M, 2)}%")
    sbcdata_simple.append(sim_simple_data())

model_simple = CmdStanModel(stan_file="multinomial_simple.stan")

fits_simple = [
    model_simple.sample(
        data={
            "N": int(X.sum()),
            "Q": len(X),
            "X": X.astype(int),
            "learn": 1,
        },
        seed=1234,
    )
    for *_, X
    in sbcdata_simple
]

ranks_simple = []
for m in range(M):
    phi, X = sbcdata_simple[m]
    ranks_simple.append([
        np.sum(fits_simple[m].phi < phi, axis=0),
        np.sum(fits_simple[m].x_tilde_vec < X, axis=0),
    ])

style = f"blog.light.mplstyle"
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        figsize = 7, 4
        R, C = 3, 3
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(R, C, figsize=figsize, sharey=True)
        bins = 20
        flat_ranks = [[yy for v in y for yy in v] for y in ranks_simple]
        for i, (r, c) in enumerate(rc):
            if i > 8:
                continue
            pranks = [fr[i] for fr in flat_ranks]
            ax[r, c].hist(pranks, bins=bins, label="Posterior")
            p = "mu" if not r else "sigma"
            ax[r, c].set_xlabel(rf"$\{p}_{c+1}$")
        plt.savefig(f"../static/sbc-ranks-simple-{background}.png")
        plt.close()
