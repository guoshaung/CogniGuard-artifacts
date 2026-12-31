# CogniGuard

**A Joint Protection Framework for Knowledge Assets and Personal Privacy in Multi-Agent Applications**

When several recipients compare replies, they can infer facts that no single reply reveals. CogniGuard models both the recovery of a protected knowledge asset and inference about a personal attribute. It accounts for what recipients learn from full replies, degraded replies and refusals in a registered finite model.

This repository contains research code, selected experimental outputs and offline checks for **manuscript V16.2**. The table numbers refer to that version. The release includes observations from simulations, paired measurements and aggregate evaluation results. No external service or model API key is needed for the included checks.

## Verify the reported results

From the repository root, run the following with Python 3.10 or later. The verification script uses only the Python standard library.

```bash
python3 verify_results.py
```

The script checks [file digests](checksums.sha256), recomputes metrics where individual measurements are available, and checks selected entries from summary tables against the manuscript. It covers Tables 2–10 and Figure 11. A successful run ends with the prior-shift check for Figure 11. See the [results guide](docs/results.md) for what each check establishes.

## Run the controller on two saved instances

The examples use the [finite-state engine](experiments/v41_core_engine/engine/engine.py) and [multi-prior controller](experiments/v43_robust_prior/robust.py). The tested environment was Python 3.13.18, NumPy 2.4.4 and SciPy 1.18.0.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python run_examples.py
```

On Windows, activate the environment with `.venv\\Scripts\\Activate.ps1` in PowerShell. The script first checks a two-recipient reconstruction witness and an example attribute constraint. It then solves two 24-state, four-request instances with a single prior and with a second candidate prior. It checks that the probability mass remains one and tests the constraints under each registered prior. The second prior is constructed for this demonstration. The study's prior-shift results are provided separately.

## Find the data

| Manuscript | Files | What to inspect |
| --- | --- | --- |
| Table 2 | [EduJoint](results/02_edujoint) | 20,000 observations across ten policies, two thresholds and 1,000 instances. Both definitions of a cap violation are preserved. |
| Table 3 | [Comparisons](results/03_comparisons) | Operating points, intervals and sensitivity analyses for the separate evaluation set |
| Table 4 | [Student programs](results/04_programs) | Held-out aggregate results from Refactory and IntroClass |
| Table 5 | [Policy synthesis](results/05_synthesis) | Paired one-step utility and probability mass across simulated and program-based tasks |
| Table 6 | [Text benchmarks](results/06_text) | Sum Leaks scenario outcomes and Agent Mosaic run-level counts and selected flow results |
| Table 7 | [Attribute inference](results/07_privacy) | OULAD and UCI test metrics at the selected retention targets |
| Table 8 | [Classroom feedback](results/08_classroom) | OpenMAIC case outcomes for eight conditions across two model runs |
| Table 9 | [Programming feedback](results/09_programming) | Registered-output metrics and text evaluation summaries for 80 OpenMAIC instances |
| Table 10 | [Application outcomes](results/10_applications) | Yuxi and MedAgentSim case scores and paired comparisons |
| Tables 4 and 9, Section 5.3 | [Robust generation](results/11_robust_generation) | Joint and separate generation with the same candidate priors, on 400 new instances and on the earlier instances |
| Figure 11 and Section 5.3 | [Prior shift](results/prior_shift) | Simulated prior error and additional analyses of estimated priors |

## Scope of the release

- The full controller checks both protection requirements under a registered model. Its robust mode certifies only the specified finite set of priors.
- The [reconstruction check](cogniguard/governance/reconstruction.py) operates on registered units. The [receipt ledger](cogniguard/integrations/e2e_sidecar/ledger.py) records decisions. Free-text results concern knowledge reconstruction and depend on fact identification. They do not certify arbitrary wording or personal attributes.
- The [privacy component](experiments/v30_real_privacy/rp/mech.py) implements finite-domain mechanisms for the student-record experiments.
- This is an offline verification release. It does not include the full historical development repository, all experiment runners, hosted model sessions, raw learner records, student code, private prompts or provider credentials. Re-running every original experiment from raw inputs requires additional materials and services. The [source guide](docs/data-sources.md) identifies the external datasets.

Third-party data and software retain their own terms. No license for third-party material is granted here.
