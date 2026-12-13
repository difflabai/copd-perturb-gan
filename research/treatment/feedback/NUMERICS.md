# ParticleGAN numerical failure with 20 example policies

Two small inputs reproduce failures in the **unchanged 0.18.0 PyPI release** under the [primary Unified v17 settings](../formulation.json). Reproduction requires no drug data, model checkpoints or credentials. These are 20 bounded 16-dimensional vectors per starting population, taken from the other two studies for the bone follow-up decision. The error occurs during optimization before the program requests any generated vectors. Both runs also failed under the default math backend.

[Input arrays](examples.json) · [Failure records](diagnostic.json) · [Small reproducer](reproduce.py) · [Trainer](../mechanisms/propose.py)

## What to reproduce

Install the release and the same CPU-capable PyTorch build (2.14.1+cu130) in the project environment. From this directory run

```sh
env -u PYTHONPATH MKL_CBWR=COMPATIBLE OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B reproduce.py
```

This reads the two example arrays, runs the regular proposal code until the error, inspects the matrices in the failing frame and verifies the recorded values. The exact failing row can depend on CPU arithmetic. Use `--extract` with the [full replay environment](REPLAY.md) to verify the example arrays against the original source studies. The script uses a traceback for diagnosis only. It does not continue training from a failed step.

## Where precision mattered

The failing operation is the Cholesky factorization of a regularized Gram matrix in `_whitened_burg_pullback_v17`. For these square inputs W the expression is WWᵀ + 0.001 I. It must be positive definite in exact arithmetic.

| Seed | Update | Failures at float32 | After casting the stored matrix to float64 | Forming and factoring in float64 |
|---|---:|---:|---:|---:|
| 22 | 3 | 4 | 0 | 0 |
| 251 | 4 | 1 | 1 | 0 |

For seed 22, the smallest eigenvalue of the stored regularized matrix was approximately 0.000375 versus a largest value near 233,337. For seed 251, the stored minimum was **−0.00239**, becoming **+0.00101** when we formed the product and applied the regularizer in double precision from the same finite whitened inputs.

This distinguishes loss of precision during matrix construction from a failure that disappears on a higher precision factorization alone. For a library regression test, include both cases. A fix should preserve the mathematical expression and check the backward pass, precision, runtime and full training trajectory. We have only verified the local calculation. We made no changes to the release and credited no proposals from either failed run.
