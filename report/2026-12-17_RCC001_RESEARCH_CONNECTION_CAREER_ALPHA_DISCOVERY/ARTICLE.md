# RCC-001 | Scientific Machine Learning for Investment Research
**2026-12-17T21:20:57+08:00 (Asia/Shanghai)** · PUBLIC / CONCEPTUAL RESEARCH PROTOCOL / SYNTHETIC ONLY

Investment research can adopt elements of the scientific method: systematic literature review, critical discussion, falsifiable hypotheses, reproducibility and independent validation. A forecasting model, however, is not itself a tradable strategy. The investment research process must distinguish prediction from economic value after costs and risk; no financial advice or actual strategy is offered here.

## Three related workflows
Commercial banking structures and evaluates transactions under independent approval and risk processes. Quantitative investment research evaluates economic mechanisms, data and models under portfolio and execution constraints. Academic science seeks generalizable knowledge and meaningful falsification under research ethics and evidence standards. All can benefit from critical thinking, mathematical modelling, careful experiments and reproducible artifacts, but their outcome criteria differ.

## Research protocol
1. Review prior work, identify a mechanism, baseline, null and rejection criteria.
2. Define the universe, point-in-time timestamps, label availability, earliest fill and evaluation horizon.
3. Establish lawful data provenance, corporate actions, delistings, time-ordered train/validation/holdout, and purge overlapping labels where needed.
4. Compare simple and complex models with matched inputs, budget, and evaluation.
5. Evaluate predictive evidence, stability and uncertainty separately from net portfolio simulation, costs, turnover, capacity and risk.
6. Preserve negative results. Report only observed outcomes and limitations. No live investment without independent review and authorized processes.

## Example: stability/plasticity under a distribution shift
The accompanying notebook generates entirely synthetic observations with fixed seeds. It compares expanding and rolling linear estimators under a stable mechanism and an intentionally designed shift. Targets are delayed by one observation. The comparison is an engineering and methodological illustration, not a validation of a financial signal, market result or profitable strategy.

Relevant public literature: [Online Continual Learning with Contrastive Vision Transformer (ECCV 2022)](https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136800614.pdf) and [Continual Learning with Lifelong Vision Transformer (CVPR 2022)](https://openaccess.thecvf.com/content/CVPR2022/papers/Wang_Continual_Learning_With_Lifelong_Vision_Transformer_CVPR_2022_paper.pdf). These studies motivate the concept of adaptation; their vision results are not empirical investment results. No paper replication claimed.

## Research collaboration
Discuss specific non-confidential questions, substantively exchange appropriately licensed artifacts, and respect consent, IP/data rights, authorship and publication policies. Research fit, resources, direction and autonomy can be considered as conditional factors when evaluating collaboration or professional roles.

![Conceptual research workflow](figures/research_connection_career.svg)

The notebook's seven scoped synthetic checks ran locally. Market data, portfolio costs, trading results and any professional outcomes are unmeasured. No private correspondence, personnel data, hiring or internal work included.
