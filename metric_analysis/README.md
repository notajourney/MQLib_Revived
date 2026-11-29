# Graph Metric Analysis — Results and Resources

## Overview

This directory contains selected outputs from our previous statistical analysis of MQLib's graph metrics.

The main motivation behind this work was to better understand the underlying structure of the metric space, identify redundancy, and organize related metrics into meaningful families.

These resources may provide a useful starting point for feature selection, structural graph analysis, and investigations into the relationships between graph properties, fitness landscapes, and solver performance.

## 1. Dataset at a glance

| Property | Value |
|---|---:|
| Evaluated graph instances | 3,506 |
| Original numerical features | 70 |
| Structural metrics | 58 |
| Metric computation-time features | 12 |
| Redundancy groups (including singletons) | 41 |
| Final metric families | 15 |

The statistical analysis focuses on the 58 structural metrics, excluding the 12 computation-time features.

## 2. The three-stage analysis

The analysis followed three main stages:

### Stage 1 — Revealing the latent structure

Principal Component Analysis (PCA) was performed on the metric correlation matrix to investigate the effective dimensionality of the metric space.

Two effective-dimensionality estimates were obtained:

- Participation ratio: approximately 7.63.
- Entropy-based effective rank: approximately 13.63.

These results suggest that the 58 structural metrics contain substantial shared information and can be studied through a considerably smaller number of effective directions.

### Stage 2 — Identifying redundancy

Highly related metrics were grouped using a combination of correlation thresholds, hierarchical clustering, and eigenvector-based co-occurrence.

The purpose was to identify metrics carrying largely overlapping information and select representative metrics for their groups.

### Stage 3 — Constructing metric families

Hierarchical clustering based on absolute correlation was used to organize the metrics into broader families of related structural features.

Several candidate numbers of families were explored, eventually selecting a partition into 15 families as a compromise between within-family coherence and fragmentation.

A representative metric was selected for each family based on its average absolute correlation with the other family members.

## 3. Directory structure

```text
metric_analysis/
├── precomputed_metrics/
│   ├── all_graph_metrics.csv
│   └── mqlib_corr_matrix.csv
├── pca_analysis/
│   ├── eigenvectors_output.csv
│   ├── report_first_N_components.csv
│   ├── spectrum_output.csv
│   └── summary_output.csv
├── redundancy_analysis/
│   ├── metric_families_long.csv
│   └── metric_families_summary.csv
└── families_K15/
    ├── families_long.csv
    ├── families_summary.csv
    └── family_family_corr.csv
```

## 4. What can you find in each directory?

### `precomputed_metrics/`

A good starting point if you simply want to access the graph metrics without recomputing them.

| File | Description |
|---|---|
| `all_graph_metrics.csv` | Precomputed metrics for 3,506 graph instances. Each row corresponds to an instance, identified by `graphname`, which contains its original archive filename. |
| `mqlib_corr_matrix.csv` | A 58 × 58 Pearson correlation matrix describing the relationships between the structural metrics across the analyzed dataset. |

### `pca_analysis/`

Resources for exploring the underlying statistical structure of the metric space.

| File | Description |
|---|---|
| `spectrum_output.csv` | Eigenvalues, explained variance, and cumulative explained variance for the principal components. |
| `summary_output.csv` | Effective-dimensionality estimates based on the eigenvalue spectrum. |
| `eigenvectors_output.csv` | Eigenvector coefficients describing how the original metrics contribute to each principal component. |
| `report_first_N_components.csv` | A more readable view of the leading components, ranking their contributing metrics by absolute eigenvector coefficient. |

### `redundancy_analysis/`

Resources for identifying metrics carrying highly overlapping information.

| File | Description |
|---|---|
| `metric_families_long.csv` | Maps each metric to its redundancy group and indicates whether it is the group's representative. |
| `metric_families_summary.csv` | Summarizes the groups, their sizes, representative metrics, and correlation-based coherence scores. |

The 41 groups include both multi-metric redundancy groups and individual metrics (singletons).

### `families_K15/`

The final, broader organization of the metric space into 15 families.

| File | Description |
|---|---|
| `families_long.csv` | Maps each of the 58 structural metrics to its family. |
| `families_summary.csv` | Describes each family, its size, representative metric, coherence, and principal-component alignment diagnostics. |
| `family_family_corr.csv` | A 15 × 15 correlation matrix between the representative metrics of the families. |

Some useful column definitions:

- `family_id`: Family identifier.
- `is_representative`: 1 if the metric is the selected representative, 0 otherwise.
- `representative`: The metric selected to represent the family.
- `rep_medoid_score_avg_abs_corr`: Average absolute correlation between the representative and the other family members.
- `family_coherence_avg_abs_corr`: Average pairwise absolute correlation within the family.
- `pc_signature_top`: Leading principal components associated with the family.
- `pc_alignment_score_0to1`: A diagnostic describing the concentration of the family's component alignment.

## 5. Where should I start?

Depending on what you are interested in:

- **Getting graph metrics:** start with `all_graph_metrics.csv`.
- **Exploring metric relationships:** start with `mqlib_corr_matrix.csv`.
- **Avoiding highly redundant metrics:** explore `redundancy_analysis/`.
- **Selecting a smaller set of representative metrics:** start with `families_K15/families_summary.csv`.
- **Understanding the latent structure:** explore `pca_analysis/`.

One possible starting point for further experiments is to use the 15 representative metrics rather than immediately working with all 58 structural metrics.

## 6. Potential research applications

These resources may be useful for:

- Selecting structural features for new experiments.
- Reducing redundancy in statistical analysis.
- Investigating relationships between graph structure and fitness landscape properties.
- Exploring associations between structural metric families and solver performance.
- Exploring relationships between graph properties and minor-embedding performance.

## 7. Scope and limitations

This directory contains the outputs of an exploratory, dataset-dependent statistical analysis.

The identified metric families describe empirical relationships between metrics across the analyzed graph corpus. They should not be interpreted as universally independent structural factors.

The analysis itself does not establish that particular metrics predict solving difficulty, embedding difficulty, or quantum annealing performance. These are potential directions for further investigation.

Only the analysis outputs are included here, rather than the complete analysis pipeline.