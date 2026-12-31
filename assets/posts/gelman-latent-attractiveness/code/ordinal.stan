functions {
    vector ordered_probit_probs(real mu, real sigma, vector theta) {
        int J = size(theta);
        int K = J + 1;
        vector[K] pi;
        pi[1] = Phi_approx( (theta[1] - mu) / sigma);
        pi[K] = 1 - Phi_approx( (theta[J] - mu) / sigma);
        pi[2:J] = (
            Phi_approx( (theta[2:J] - mu) / sigma ) -
            Phi_approx( (theta[1:J-1] - mu) / sigma )
        );
        return pi;
    }
}


data {
    int<lower=0> M;
    int<lower=0> T;
    real L;
    real<lower=L> U;
    int<lower=2> K;
    int<lower=2> Q;
    array[Q, Q] int x;
}

transformed data {
    int<lower=1> J = K - 1;
}

parameters {
    simplex[J - 1] theta_star;
    vector[T] mu;
    vector<lower=0>[T] sigma;
}

transformed parameters {
    matrix[T, K] pi;
    array[Q, Q] real P;
    matrix[Q, Q] lp;
    array[M, Q * Q] real lps;
    ordered[J] theta;
    theta[1] = L;
    theta[2:J] = L + (U - L) * cumulative_sum(theta_star);

    for(t in 1:2) {
        pi[t] = ordered_probit_probs(mu[t], sigma[t], theta)';
    }

    for(i in 1:Q) {
        for(j in 1:Q) {
            P[i, j] = pi[1, i] * pi[2, j]; 
        }
    }

    for(z in 1:M) {
        lps[z] = multinomial_lpmf(
            to_array_1d(x) | 
            to_vector(to_array_1d(P))
        );
        lps[z] += multinomial_lpmf(to_array_1d(x) | softmax(lps[z]));
    }

    {
        int c = 1;
        for(i in 1:Q) {
            for(j in 1:Q) {
                lp[i, j] = log_sum_exp(lps[,c]);
                c += 1;
            }
        }
    }
}

model {
    mu ~ normal(0, 5);
    sigma ~ normal(0, 5);
    target += sum(lp);
}

generated quantities {
    array[Q*Q] int x_tilde;
    array[Q*Q] int z;

    for(m in 1:M) z = multinomial_rng(M, softmax(lps[,c]));
    x_tilde[i, j] = multinomial_rng(M, softmax(z[i, j]));
}
