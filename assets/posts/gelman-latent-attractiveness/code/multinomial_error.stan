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
    vector<lower=0>[T] sigma;
    real<lower=0> kappa;
    simplex[Q] phi_star;
}

transformed parameters {
    matrix[T, K] pi;
    array[K, K] real phi;
    ordered[J] theta;
    theta[1] = L;
    theta[2:J] = L + (U - L) * cumulative_sum(theta_star);
    real lp;
    vector[Q] alpha;
    
    for(t in 1:T) 
        pi[t] = ordered_probit_probs(mu[t], sigma[t], theta)';

    for(i in 1:K) {
        for(j in 1:K) {
            phi[i, j] = pi[1, i] * pi[2, j]; 
        }
    }

    alpha = kappa * to_vector(to_array_1d(phi));
    lp = multinomial_lpmf(to_array_1d(X) | phi_star);
}

model {
    kappa ~ normal(0, 1);
    phi_star ~ dirichlet(alpha);
    mu ~ normal(0, 10);
    sigma ~ normal(0, 5);
    if(learn) target += lp;
}

generated quantities {
    array[Q] int x_tilde_vec;
    x_tilde_vec = multinomial_rng(phi_star, N);
}
