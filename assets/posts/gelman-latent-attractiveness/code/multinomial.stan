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
    int<lower=0> N;
    int<lower=0> T;
    real L;
    real<lower=L> U;
    int<lower=2> K;
    array[K, K] int X;
    int<lower=0, upper=1> learn;
}

transformed data {
    int<lower=1> J = K - 1;
    int<lower=1> Q = K * K;
}

parameters {
    simplex[J - 1] theta_star;
    vector[T] mu;
    vector[T] log_sigma;
}

transformed parameters {
    matrix<lower=0, upper=1>[T, K] pi;
    array[K, K] real<lower=0, upper=1> phi;
    ordered[J] theta;
    theta[1] = L;
    theta[2:J] = L + (U - L) * cumulative_sum(theta_star);
    real lp;
    
    for(t in 1:T) 
        pi[t] = ordered_probit_probs(mu[t], exp(log_sigma[t]), theta)';

    for(i in 1:K) {
        for(j in 1:K) {
            phi[i, j] = pi[1, i] * pi[2, j]; 
        }
    }

    lp = multinomial_lpmf(to_array_1d(X) | to_vector(to_array_1d(phi)));
}

model {
    mu ~ normal(0, 10);
    log_sigma ~ normal(0, 1);
    if(learn) target += lp;
}

generated quantities {
    array[Q] int x_tilde_vec;
    x_tilde_vec = multinomial_rng(to_vector(to_array_1d(phi)), N);
}
