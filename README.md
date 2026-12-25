# Tracing algorithmic management from instructions to outcomes

Reproduction files for Paper 1, S23, 25 December 2026. This repository runs the analysis of the archived aggregate tables, recalculates the experimental statistics and generates the five main and five supplementary figures. All three tasks work offline once dependencies are installed. Public release remains subject to author review.

## Quick start

Use a clean environment with Python 3.9–3.12. Run these commands from the directory containing `run.py`.

~~~sh
python -m pip install -r requirements.txt
python -m unittest -v
python run.py --all --font portable
python verify.py
~~~

The portable setting uses STIXGeneral distributed with Matplotlib. The GitHub Actions workflow uses the same commands. It has read-only repository access and uploads no files.

| Task | Code | Command | Files written under `build/` |
|---|---|---|---|
| 1. Analyse the selection and the evidence available for RQ1–3 | [analysis](analysis/) | `python run.py` | `summary.json` and six CSV tables in `analysis/` |
| 2. Generate the manuscript figures from the data | [figures](figures/) | `python run.py --figures` | Ten single-page PDFs in `figures/artwork/`, ten PNGs in `figures/overleaf/figures/`, previews, 22 panel PDFs, panel map and hashes |
| 3. Calculate statistical results | [stats](stats/) | `python run.py --stats` | `stats/S5_welch.csv`, `stats/S7_anova.csv`, roles, recovery fractions and three separate tables of published associations |

`--stats` also runs the analysis. `--figures` runs both prerequisites before drawing. `--all` adds a separate diagnostic, `selection.png`. Only the default analysis needs no third-party packages. Use `--out build/custom` on both the run and verification commands to keep runs separate. The repository allowlist excludes generated files.

## 1. Analysis and denominators

[analysis/tables.py](analysis/tables.py) calculates the changes across selection stages. [analysis/snapshot.py](analysis/snapshot.py) checks the count identities that join the tables to the graphs. [analysis/selection.py](analysis/selection.py) contains the four assignment rules and eight retrieval rules. The public tables support aggregate calculations. Replaying individual decisions requires restricted local inputs.

- There were 669 question assignments across 400 reports. A report can contribute to more than one question. Of 135 provisional direct assignments, 40 were in the fixed set of 62 reports before filtering their questions. The filter kept 37. The two losses were 95 and 3.
- Of the 62 reports, 45 had passages available and 17 were held. All three provisional direct RQ3 assignments were held. The assignment counts do not establish final eligibility or the number of independent studies.
- The 27 signals comprise 21 health-only and six safety-inclusive reports. Relaxing the outcome filter recovered nine additional health reports and no additional safety reports. Only 32 of the 229 accessible RQ3 reports had historical observation rows. Recovery depends on previous extraction.
- The 27 include 25 measures of perceived exposure and two implementation proxies. The exploratory scale-specific check applies to the former and identified evidence in 16. The implementation pathways require other checks. A missing assessment cannot establish an absent exposure.

| Input | Unit and origin in S23 |
|---|---|
| `data/flow.csv` | Search log and separate working register. The 782 records removed under the abstract rule and the 782 inventory records have different origins. |
| `data/stages.csv` | Stage × passage status. Direct counts assignments. Any and multiple count reports. |
| `data/roles.csv` | Table 1. RQ1 covers management decisions, RQ2 measurement and RQ3 outcomes. D denotes an identified component. Other includes context and pending roles. |
| `data/selection.csv` | Table S2. Historical rule, removal of automatic D retention, common routes, then relaxation of prior roles for RQ1–2. |
| `data/retrieval.csv` | Table S3 and field-only sensitivity. Two management-term scopes and four outcome rules. Safety takes priority over health in the mutually exclusive counts. |
| `data/overlap.csv` | Figure S1. Original plus extra gives the broadest recovery. The final two columns split omissions by missing observation rows and missing terms. |
| `data/measurement.csv` | Eleven alternative definitions and archived scenarios. These rows overlap. |
| `data/figure_values.json` | S23 aggregate figure inputs, study-level summary estimates and labelled design examples. The time windows and check counts in Figure 5 illustrate a proposal. |
| `data/speed_groups.csv` | Group size, mean and sample SD for two outcomes in three arms and two nested populations. Derived from the archived summaries of the [public experiment](https://osf.io/qruaf/). |
| `data/speed_reference.csv` | S23 reference results used to check calculations. The two reported F statistics are kept in a separate column. |

## 2. Figure generation

[figures/inputs.py](figures/inputs.py) assembles shared counts and calculated intervals. [figures/panels.py](figures/panels.py) draws quantitative panels with Matplotlib. [figures/compose.py](figures/compose.py) places panels, labels and diagrams with PyMuPDF. [figures/generate.py](figures/generate.py) checks the set in a temporary directory before copying it. No PowerPoint installation or pre-rendered artwork is required.

For full resolution use `--print`. The archived appearance requires locally installed Times New Roman. Set `PAPER1_FONTS` to the directory containing `times.ttf`, `timesbd.ttf`, `timesi.ttf` and `timesbi.ttf` if needed. No font files are redistributed.

~~~sh
python run.py --all --print --font times --out build/print
python verify.py --out build/print --exact
~~~

The default verifier checks the ten input hashes, reproduced tables, plotted inputs, file counts, output hashes and image dimensions. `--exact` additionally compares 22 panel PDFs and ten 7,620-pixel-wide PNGs with the S23 digests in `reference.json`. Matching those bytes may require the original fonts and rendering environment. The local reference run used Python 3.9 on Windows and the package versions in `requirements.txt`. The ordinary PNG export is 230 dpi. The print export is 1,016 dpi.

## 3. Statistical analysis

[stats/experiment.py](stats/experiment.py) computes four pointwise, two-sided 95% Welch intervals for the automatic minus fixed difference in means. It uses independent groups and Welch–Satterthwaite degrees of freedom. The human arm is excluded from these pairwise comparisons and included in the separate three-arm one-way ANOVA checks on participant averages.

All 31 completers form the main population. The 27-person post-assignment subset is a sensitivity analysis within that population. Do not combine their sample sizes. The restricted flow check gives F = 4.96 rounded to two decimals. The source reports 4.97. Both values remain in `S7_anova.csv`. Group summaries cannot recover person-level correlations or reproduce a trial-level repeated-measures model.

[stats/summary.py](stats/summary.py) also calculates recovery proportions and shares by research question. The `reported_*.csv` files preserve source odds ratios (OR) and prevalence ratios (PR) with their own model labels and confidence limits. Those estimates are transcribed, without refitting or pooling. Multiple contrasts can come from one sample.

## Optional restricted replay

Authorised researchers can keep the local archive outside this directory and run the command below. No private inputs are needed for the quick start.

~~~sh
python run.py --private ../Paper1_S23_Private_Inputs_DO_NOT_UPLOAD.zip
~~~

Six CSVs are read in memory. Four contain coded records for 400 reports, 669 assignments, 229 accessible RQ3 reports and 377 observations. Two contain experiment summaries and reference intervals. The replay checks 2,676 assignment decisions, 1,832 retrieval memberships, five aggregate tables and four intervals. It writes `build/private-summary.json` locally.

Keep article PDFs, manuscripts, private inputs and generated files out of version control. Do not force-add ignored files. The workflow does not repeat searches or adjudicate original reports. Independent human assessment and final eligibility remain open. No permission to redistribute private material is implied.

## Software reference

The Matplotlib skill informed the plotting and export checks. Kassis et al. (2026), [Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents](https://arxiv.org/abs/2609.00065).
