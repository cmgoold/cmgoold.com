data {
    int<lower=0> N;
    int<lower=2> Q;
    array[Q] int X;
    int<lower=0, upper=1> learn;
}

parameters {
    simplex[Q] phi;
}

transformed parameters {
    real lp;
    lp = multinomial_lpmf(X | phi);
}

model {
    if(learn) target += lp;
}

generated quantities {
    array[Q] int x_tilde_vec;
    x_tilde_vec = multinomial_rng(phi, N);
}
