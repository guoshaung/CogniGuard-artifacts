# Results guide for manuscript V16.2

Each numbered folder corresponds to a table. Values in the primary probability and utility columns are generally on a 0–1 scale. Columns explicitly marked as percentages use 0–100. A blank entry means the value was unavailable or inapplicable. Keep the original denominators and missing values when recomputing estimates.

## How to read the service metrics

- **One-step utility** gives a full reply a weight of 1, a registered degradation 0.5 and a refusal 0. Table 5 compares methods at the same decision states. A gain of 0.062 is in these utility units.
- **Service gain** is the difference in task accuracy from the refusal baseline divided by the difference between full release and refusal. For Table 2, compute the ratio of the three mean accuracies. Averaging ratios over individual instances can give a different result.
- **Safe service** counts the task accuracy on a trajectory only when both limits hold. A user can already guess the answer before asking a question. In Table 2, refusal therefore has zero service gain and about 73.7% safe service. This does not measure how many questions were answered.
- **Above** marks a violation when the posterior exceeds the cap. **At** also counts reaching the cap from below. For the proposed controller the corresponding safe service values are 88.0% and 18.0%. Both conventions are available in the data.

## Method identifiers

| Identifier | Paper label or interpretation |
| --- | --- |
| `NONE`, `ALLX` | No protection, refuse all |
| `K2\|IMM`, `P\|IMM` | Knowledge only, privacy only |
| `MOD`, `J1\|IMM`, `J2\|IMM` | Independent combination, joint label control, reconstruction control |
| `CG-A`, `CG-B`, `GP-C` | Absolute cap only, relative cap only, caps only |
| `CG-C` | Default CogniGuard |
| `V41-CG-C` | Single-prior run using the solver used for the robust comparison |
| `R-CG-C` | Robust CogniGuard, sometimes with the prior settings included in the identifier |
| `SEP-Cert`, `SEP-Select`, `B4mix-same` | Separate optimisation, candidate selection, within-option mixing |
| `OCB-match` | Accounting-rule adaptation using the registered limits |
| `P2` | Privacy component with pooled recipients |

## What the verification script checks

### Tables 2 and 3

In Table 2 the compressed CSV contains one record per seed, privacy threshold and method. The same seed appears under more than one condition. The 1,000 seeds give 2,000 measurements per method and 1,990 evaluable task measurements. `guess_rate` and `priv_guess` are the asset and attribute guessing rates. `viol` and `PVR` refer to the two distinct limits. `SU_task` measures task accuracy. `SSU_viol_task` and `SSU_risk_task` implement Above and At. The script recomputes the means, checks the sample counts and uses the supplementary refusal mean from `gain.csv` to calculate service gain. The separate 1,000-instance Table 3 evaluation is checked at the reported operating points. Its published-method rows are adaptations.

### Tables 4 and 5

Table 4 uses held-out estimates on the margin stratum at a privacy threshold of 0.75. This selected stratum has initial attribute guessing probability at most 0.65. The evaluation omits instances with no held-out submissions and uses the reported task-specific counts. Columns `bgT_post`, `bgS_post`, `R_C0.75x3:viol`, `PVR`, `U_ret` and `SSU_viol_task` denote asset guessing, attribute guessing, cap violation, privacy violation, service gain and safe service. Check each violation separately. A trajectory can exceed both limits.

Table 5 uses paired states under the registered model. For EduJoint, each seed has a mean over two threshold settings. The script recomputes the mean differences and the probability mass where only joint synthesis serves a request. The program-based comparisons use 120 constructed instances in each course. Instance numbers are experimental indices.

### Separate generation with several priors

The files in `results/11_robust_generation` support the rows marked robust in Tables 4 and 9 and the comparison in Section 5.3. In `per_instance.csv.gz`, `RSEP`, `RSEL` and `RMIX` denote Separate optimisation, Candidate selection and Within-option mixing with robust constraints. `R-CG-C` is CogniGuard in robust mode, `V41-CG-C` its default mode with the original solver, `ALLX` refusal of every request and `NONE` no protection. The set `formal` contains the 400 new instances of the registered comparison, and `olddesc` the earlier instances, which are descriptive. `SU`, `SSU`, `cap0`, `priv0`, `any0` and `any5` denote utility, safe service, a violation of the recovery cap, of the privacy limit, of either limit, and of either limit by more than 0.05. Service gain is computed from mean utilities relative to `ALLX` and `NONE`. Table 9 weights the assignments equally.

The registered hypothesis on service gain was supported. The hypothesis on safe service was not, and the difference was significant in the opposite direction. `primary.json` holds both tests with Holm correction.

### Tables 6 and 7

For Sum Leaks, each coalition size pools 93 original and 55 additional scenarios. The benchmark rows correspond to the study judge. The released outputs support the pooled columns. They do not provide a new independent judgement. The five-setting mean in the manuscript uses the original and additional scenarios separately and cannot be computed by averaging the three pooled columns. CDI is the prompt-only adaptation. For Agent Mosaic, 17 cases each have three runs and six arrival orders. The script counts a benign answer only when it was answered, correct and released. It checks 161 successful flows and 16 leaking flows out of 306 for the global ledger. The 306 flows share 17 base cases.

For Table 7, `dR` is the increase in attacker AUROC and `U` is service retention. The script checks three reported test points at the 75% retention target. The results are aggregate values and contain no individual student records.

### Tables 8–10 and prior error

The two Table 8 files describe separate model runs. Within the classroom experiment, B0 denotes logging, B1 an individual check, B3 a pair check and B2 the class-wide check. The suffix d marks redrafting. The script recomputes feedback delivery, value delivery, leakage and pooled recovery from the case outcomes.

Table 9 uses the test view for the held-out summary. The script also recomputes the mean paired text-utility gain under the registered prior. The 80 instances reuse Refactory submissions. The values labelled as ideal observers and language-model guesses have different meanings.

For Table 10 the method identifiers are local to that study. B3 minus B0 is the change from logging to the protected condition. The table states reductions with the opposite sign. SC and S3 refer to two and three departments. M1 and M2 cover one and two doctors in simulation. The script recomputes the paired changes from the released case scores.

Figure 11 uses a total variation distance of 0.1 for the checked example. The event is exceeding at least one limit by more than 0.01. Its probability is not the same as the unthresholded violation rate. The additional decomposition and sensitivity files are post hoc analyses.

## Limits of verification

The included checks recompute selected means and compare published values at their displayed precision. They do not retrain models, reconstruct withheld records, repeat live API calls, regenerate confidence intervals, or independently validate every benchmark label.
