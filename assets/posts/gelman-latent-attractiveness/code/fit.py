from cmdstanpy import CmdStanModel 
import matplotlib.pyplot as plt
import numpy as np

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


X = np.array([
    [208, 640, 40],
    [501, 9879, 464],
    [51, 1439, 1432]
])

multinomial = CmdStanModel(stan_file="multinomial.stan")

N = X.sum()
T = 2
K = 3

data = {
    "N": X.sum(),
    "T": T,
    "L": 1.5,
    "U": 2.5,
    "K": K,
    "X": X.astype("int"),
    "learn": 1,
}

multinomial_fit = multinomial.sample(data=data, inits=0, seed=1234)

style = f"blog.light.mplstyle"
yanchor = 25
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        figsize = 7, 5
        R, C = K, K
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(R, C, figsize=figsize)
        x_tilde = multinomial_fit.x_tilde_vec.reshape((4000, 3, 3))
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
        plt.savefig(f"../static/fit-counts-{background}.png")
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
        params = np.array([multinomial_fit.mu, multinomial_fit.sigma])
        for i, (r, c) in enumerate(rc):
            ax[r, c].hist(params[r].T[c], bins=bins, label="Posterior")
            p = "mu" if not r else "sigma"
            ax[r, c].set_xlabel(rf"$\{p}_{c+1}$")
            mean = np.mean(params[r].T[c])
            lower, upper = np.quantile(params[r].T[c], (0.025, 0.975))
            ax[r, c].plot((lower, upper), (yanchor, yanchor), lw=3, color="blue")
            ax[r, c].plot(mean, yanchor, marker="o", color="blue")
        plt.savefig(f"../static/fit-parameters-{background}.png")
        plt.close()


style = f"blog.light.mplstyle"
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        figsize = 7, 5
        R, C = 4, 4
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(R, C, figsize=figsize)
        bins = 40
        pmap = {k: i for i, k in enumerate(multinomial_fit.column_names) if "mu" in k or "sigma" in k}
        params = multinomial_fit.draws(concat_chains=False)[:,:,list(pmap.values())]
        for r in range(R):
            for c in range(C):
                if r == c:
                    ax[r, c].plot(
                        params[:,:,r], 
                        color="black",
                        lw=0.5,
                        alpha=0.5,
                        label="Trace"
                    )
                else:
                    ax[r, c].scatter(
                        params[:,:,r],
                        params[:,:,c],
                        alpha=0.2,
                    )
                p = "mu" if r < 2 else "sigma"
                ax[r, c].set_xlabel(rf"$\{p}_{r+1}$")
        plt.savefig(f"../static/fit-parameters-trace-{background}.png")
        plt.close()


multinomial_error = CmdStanModel(stan_file="multinomial_error.stan")
fit = multinomial_error.sample(data=data, seed=1234)

style = f"blog.light.mplstyle"
yanchor = 25
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        figsize = 7, 5
        R, C = K, K
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(R, C, figsize=figsize)
        x_tilde = fit.x_tilde_vec.reshape((4000, 3, 3))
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
        plt.savefig(f"../static/fit-error-counts-{background}.png")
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
        for i, (r, c) in enumerate(rc):
            ax[r, c].hist(params[r].T[c], bins=bins, label="Posterior")
            p = "mu" if not r else "sigma"
            ax[r, c].set_xlabel(rf"$\{p}_{c+1}$")
            mean = np.mean(params[r].T[c])
            lower, upper = np.quantile(params[r].T[c], (0.025, 0.975))
            ax[r, c].plot((lower, upper), (yanchor, yanchor), lw=3, color="blue")
            ax[r, c].plot(mean, yanchor, marker="o", color="blue")
        plt.savefig(f"../static/fit-error-parameters-{background}.png")
        plt.close()


style = f"blog.light.mplstyle"
for background, colors in BACKGROUNDS.items():
    if background.lower() == "dark":
        style = [style, style.replace("light", "dark")]
    with plt.style.context(style, after_reset=True):
        figsize = 12, 6
        R, C = 2, 9
        rc = [(rr, cc) for rr in range(R) for cc in range(C)]
        fig, ax = plt.subplots(R, C, figsize=figsize, constrained_layout=True, sharey="row")
        bins = 40
        params = np.array([fit.phi.reshape((4000, 9)), fit.phi_star])
        for i, (r, c) in enumerate(rc):
            ax[r, c].hist(params[r].T[c], bins=bins, label="Posterior")
            p = "phi" if not r else "phi^{*}"
            mean = np.mean(params[r].T[c])
            lower, upper = np.quantile(params[r].T[c], (0.025, 0.975))
            ax[r, c].plot((lower, upper), (yanchor, yanchor), lw=3, color="blue")
            ax[r, c].plot(mean, yanchor, marker="o", color="blue")
            ax[r, c].set_xlabel(rf"$\{p}_{{{c+1}}}$")
        plt.savefig(f"../static/fit-error-phis-{background}.png")
        plt.close()

