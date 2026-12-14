# Research Production System V1.0 — Evidence, Computing Capital and Reproducibility

**Timestamp:** 2026-12-14T12:24:25+08:00 (Asia/Shanghai)  
**Type:** Original educational research-methods project  
**Evidence:** CPU-only synthetic teaching example executed; real inference, financial-market results and GPU performance UNMEASURED.  
**Data provenance:** Deterministically generated synthetic fixtures; no external or proprietary datasets, financial positions, private documents or third-party code.

[Executable Super Notebook](Super_Notebook.ipynb) · [Editable SVG](figures/research-production-flywheel.svg)

![Research Production System](figures/research-production-flywheel.svg)

## 1. Finance research as a production process

Research capacity is a combination of researcher time, admissible data, computing infrastructure, financial funding, organizational access and sound methods. A reproducible workflow converts these inputs into validated knowledge, not necessarily a publication or investment decision. The same workflow can inform capital-market research, fundamental financial analysis, bank model validation and the economics of financial AI infrastructure.

| Stage | Deliverable | Gate |
|---|---|---|
| Direction and literature | Research question, source matrix, nearest baselines | Verified sources and a falsifiable gap |
| Proposal and design | Hypothesis, baseline, control, metrics, analysis protocol | Prespecified evaluation and data rights |
| Resource planning | Compute, staff, storage and budget ledger | Approved access and spending cap |
| Execution | Code, configuration, run IDs and raw outcomes | Reproducible baseline and matched comparisons |
| Validation | Error analysis, uncertainty, robustness, reproducibility | Independent outcome assessment |
| Communication | Article/manuscript, figures, limitations and code | Review, attribution and release approval |

Funding is a constraint and a production input: proposed, approved, allocated and spent amounts must be distinguished. Human and computational capital are complementary; compute volume alone is not evidence of productivity.

## 2. Reproducible educational experiment

**Falsifiable fixture question:** on a fixed synthetic paired task trace and identical illustrative device allocation, can two arbitrary policies be compared without hiding abstentions, failures or service deadlines? The task is to validate accounting and metric definitions, not to establish superiority of actual AI policies or financial strategies.

**Baseline:** shared role eligibility; **alternative:** isolated role eligibility. Both are abstract policies with invented probabilities and latency parameters. The notebook creates a deterministic 240-task synthetic trace using Python standard-library pseudorandom generation, a 120-second observation window, a 2-second illustrative SLA and two hypothetical devices. It calculates accuracy, coverage, evidence fidelity, severe-error rate, all-terminal P95, deadline-correct goodput and allocated device-hours per correct task. A paired bootstrap illustrates uncertainty calculations; an edge-case assertion checks zero successful tasks.

| Synthetic result | Shared | Isolated |
|---|---:|---:|
| Accuracy | 0.737500 | 0.779167 |
| Coverage | 0.975000 | 0.954167 |
| P95 seconds | 2.412929 | 2.200098 |
| Deadline-correct goodput / second | 1.041667 | 1.241667 |

Both policies are non-dominated on the selected metrics in this deliberately constructed fixture. The numbers are outcomes of assumed inputs, not measurements of any actual model, queue, GPU, financial signal or production workload. No live strategy or financial transaction is performed.

## 3. Computing-capital ledger

For a planning scenario, allocated device-hours = device count × wall-clock hours per run × number of runs. At an arbitrary illustrative USD 3 per accelerator-hour, two devices for four hours over three runs imply 24 device-hours and USD 72, before CPU, data, storage, network, staffing and overhead. This is not a provider quote or a funding approval.

For finance research, report cost per validated deliverable rather than raw utilization alone. For fundamental equity use point-in-time financial statements, provenance and explicit accounting assumptions. For statistical research avoid look-ahead and survivorship bias and use chronological held-out evaluation with trading frictions. For credit or financial-document AI keep private data out of public artifacts and independently verify numerical evidence. These are methodological suggestions; no personal finance or investment recommendation is made.

## 4. Reproduction and limitations

Run all cells of the accompanying Jupyter notebook using Python 3. The notebook requires only the standard library. Its seven code cells and assertions were executed on CPU; outputs are included. Generated fixture data can be reproduced from the included seed; there are no external datasets. The SVG is original editable diagram source. The experimental fixture is not a real serving simulator, and its bootstrap is an instructional example; actual time-dependent data may require block-based inference.

To progress from a teaching example to empirical research, establish the real literature gap, data rights, compute authorization, valid control and independent evaluation. Record environment, code commit, actual resource use, replication, review and limitations. No actual GPU, model, external budget, market experiment or manuscript submission is recorded. This is a documentation-only contribution; existing application code and protocols are unchanged.
