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

## The same seeds can produce different proposals

In the controller comparison we used a second implementation with the same 20 examples, initialization, minibatches, proposal stream and 1,200 updates. In the original bone-22 discrepancy, training traces agreed when both scripts loaded PyTorch first. Changing only the import order in [one program](import_order.py) then reproduced **both** end results exactly in this environment. Single-thread CPU, `MKL_CBWR=COMPATIBLE`, NumPy 1.26.4 and PyTorch 2.14.1+cu130 were held fixed.

| First import | Intel MKL reported by PyTorch | Bone 22 controller SHA-256 prefix | Bone 22 primary error at update | Bone 251 primary error at update |
| --- | --- | --- | ---: | ---: |
| [NumPy](math/controller-numpy.json) | 2023.1 | `90374edb1643` | [3](math/primary-numpy.json) | 4 |
| [PyTorch](math/controller-torch.json) | 2024.2 | `fe0c3a55b451` | [3](math/primary-torch.json) | 10 |

The primary comparison used NumPy first and the controller comparison PyTorch first. Neither arithmetic setting fixed the primary fits. This is specific to the two linked runtime builds on this machine. It does not imply that one import order is preferred everywhere.

The [independent implementation](standalone.py) loads NumPy first. Across three historical targets and two initial populations, **none** of the six arrays had an identical row at the same index. The number of common IDs in the original and repeated five-compound lists was 5, 2 for airway, 5, 1 for bone and 1, 2 for neurons. Only the first bone list preserved order. The second bone choice changed from four passes without a warning to three with a warning. The other five counts remained the same. We fixed the [comparison plan](STABILITY.md) and committed every choice before computing these yields. This example is a reason to store actual outputs, library versions, selected IDs and checksums along with seeds.

Use a fresh Python process for each command in the environment above.

```sh
for first in numpy torch
do
  python -B import_order.py "$first" primary
  python -B import_order.py "$first" controller
done
```
