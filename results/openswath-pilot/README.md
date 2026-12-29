# OpenSWATH pilot: one run, from raw file to protein list

This folder holds the quality-control plots and the protein list from a pilot reprocessing of
**one** SWATH-MS run of [PXD014943](https://www.ebi.ac.uk/pride/archive/projects/PXD014943)
(Zhu *et al.*, 2019 [1]). The goal was to test whether the raw data can be reprocessed with free,
open tools on a public server, and whether the result agrees with the published one. It is a check
of agreement, not a reproduction of the authors' pipeline
([why](#what-differs-from-the-authors-pipeline-and-why)).

**At a glance**

| | |
|---|---|
| Proteins identified at 1% FDR | **1,950** |
| Of these, also in the published list | 99% (1,935 of 1,950); a high value is expected, because both searches probably used the same library |
| Share of the published list seen in this single run | **34%** (1,935 of 5,769, from 113 runs) |
| Published run that agrees best with the pilot | **the same sample**, out of 113 (closely followed by another region of the same tumor) |
| Effect of a wider extraction window (second run) | small: 1,838 proteins, 1,756 of them shared with the first run |

| | |
|---|---|
| Run | `weissto_I170422_003` (`wlym3` in Table S6 of Zhu 2019) |
| Sample | Primary central nervous system lymphoma (PCNSL), FFPE tissue |
| Instrument | TripleTOF 6600, 100 variable SWATH windows |
| Platform | [usegalaxy.eu](https://usegalaxy.eu/) |
| Date | December 2026 |

## Files

| File | Content |
|---|---|
| `score_report.pdf` | PyProphet report for the peak-group scoring |
| `peptide_global.pdf` | Error-rate control for peptides, global context |
| `protein_global.pdf` | Error-rate control for proteins, global context |
| `protein_global.png` | The same protein report as an image, shown below |
| `pilot_proteins_1pct_fdr.csv` | The 1,950 proteins, with gene name, number of peptides and q-value |
| `run2_score_report.pdf`, `run2_peptide_global.pdf`, `run2_protein_global.pdf` | The same three PyProphet reports for the second run |
| `runs_comparison.csv` | The 2,032 proteins found in either run, with peptides per run and functional group |
| `protein_groups.png` | Functional groups in both runs and in the published list |

## How it was done

| Step | Tool | Main settings |
|---|---|---|
| 1. Convert `.wiff` to mzML | ProteoWizard MSConvert [2], on a local computer | |
| 2. Convert the spectral library | TargetedFileConverter (OpenMS) | Pan-Human Library `phl004_s32` [3], which already contains decoys |
| 3. Extract the signals | OpenSwathWorkflow 3.1+galaxy0 [4] | 11 iRT peptides for calibration, linear, 7 RT bins; 600 s RT window; 100 SWATH windows with overlaps removed; other settings at tool defaults |
| 4. Score the peak groups | PyProphet score 2.1.4 [5] | LDA classifier, MS1 and MS2 scores |
| 5. Control the error rates | PyProphet peptide, then protein [6] | Global context |
| 6. Export | PyProphet export | `legacy_merged` format |

The workflow started from the Galaxy Training Network tutorial
[DIA Analysis using OpenSwathWorkflow](https://gxy.io/GTN:T00211).

Two problems shaped these choices:

- **OpenSwathWorkflow 3.1 instead of 3.6.** Version 3.6 stopped with an error on this library. The
  differences between the tutorial and the current tool version were reported in
  [galaxyproject/training-material#7306](https://github.com/galaxyproject/training-material/issues/7306).
- **LDA instead of XGBoost.** The XGBoost run stopped with an error while estimating pi0. The cause
  was not confirmed. LDA is the default classifier in PyProphet, and it completed normally.

### Are the settings right for this instrument?

The pilot and the authors start from the same raw file, so the instrument is the same: a TripleTOF
6600. Only the software settings can differ. Three points support the ones used here:

- **The tool's defaults were made for this type of instrument.** The
  [OpenSwathWorkflow documentation](https://openms.de/documentation/TOPP_OpenSwathWorkflow.html)
  states that its parameters are optimized for SCIEX 5600 and 6600 TripleTOF instruments, with 2-hour
  gradients and peaks of about 30 seconds. The gradient of this file is shorter (60 minutes), but the
  peaks have the expected width: the median for the identified precursors is 27 seconds.
- **The authors' m/z tolerance was tested.** Zhu *et al.* report two extraction settings: 0.05 Da in
  m/z and 300 s in retention time. The second run described below used 0.05 Th, with little effect on
  the result.
- **The retention time window was wide enough.** It covers 300 s to each side of the expected time,
  and 99.5% of the identified precursors were found within 250 s. A narrower window of 150 s to each
  side, the other way to read the article, would have left out 6.5% of them.

### What differs from the authors' pipeline, and why

| Step | Zhu 2019 | This pilot | Reason for the choice |
|---|---|---|---|
| Signal extraction | OpenSWATH in OpenMS 1.10 | OpenSwathWorkflow 3.1 | Same family of tools, in the version used by the Galaxy tutorial and available on a free public server, so that anyone can repeat it |
| Extraction window | 0.05 Da | 50 ppm (first run), 0.05 Th (second run) | Start from the tool's default, then test the authors' value |
| Quantification | DIA-expert, which compares every sample with a reference sample | Intensities from OpenSwathWorkflow | DIA-expert needs a set of runs, and this pilot has only one |
| Protein values | One peptide per protein (the "best flier") | No protein abundance is reported, only identifications | Enough for the question of this pilot |

Because of these differences, equal numbers are not expected. What can be asked is whether the two
results agree, and the comparison with Table S6 below answers that question.

## How to read the plots

![PyProphet protein-level report](protein_global.png)

The library contains real sequences (**targets**, green) and false ones (**decoys**, red). Decoys
cannot be in the sample, so their scores show what a random match looks like.

- **Score distributions.** Most targets overlap with the decoys: they are in the library but were
  not detected. The long green tail on the right, where decoys are almost absent, holds the
  detected proteins.
- **p-value histogram.** A tall bar near zero followed by a nearly flat line is the expected shape.
- **pi0** is the estimated fraction of targets that are *not* in the sample.

| Level | pi0 | Estimated fraction present |
|---|---|---|
| Peak groups | 0.756 | 24% |
| Peptides | 0.747 | 25% |
| Proteins | 0.691 | 31% |

## Results

Rows were kept when `decoy = 0`, `peak_group_rank = 1` and `m_score < 0.01`. The export had already
been filtered at 1% global FDR for peptides and proteins.

| Count | This pilot (1 run, 1 patient) | Zhu 2019, Table S6 (113 runs, 41 patients) |
|---|---|---|
| Protein groups | 2,804 | not reported |
| **Proteins with at least one unique peptide** | **1,950** | **5,769** |
| Proteins with two or more unique peptides | 1,505 | 4,264 |
| Unique peptides | 10,891 | 47,078 |

**The two columns are not a like-for-like comparison.** The published numbers describe the whole
cohort of 113 runs from 41 patients, and the article gives no count for a single run. The authors
also took each peptide found in one run and measured it again in all the others, so every protein
has a value in every run, including `wlym3`. This pilot can only report what was identified in its
own run. The peptide figures in the last column come from the `numPep` column of Table S6, which
the article does not define; they assume that it counts the peptides of each protein.

"Unique" means that the library assigns the peptide to a single protein. The CSV lists only these
1,950 proteins.

**Agreement with the published matrix (Table S6).** 1,935 of the 1,950 proteins (99%) are also in
the published list. For the 1,190 peptide precursors quantified in both, the pilot intensities were
compared with each of the 113 published runs (Spearman correlation):

| Published run | Correlation |
|---|---|
| `wlym3`, the same sample | 0.75 |
| `wlym66`, another region of the same tumor | 0.74 |
| Median of the other 112 runs | 0.58 |

**The six candidate proteins of this project.** Three were identified by unique peptides: MPO (30
peptides), CRYAB (5) and UCHL1 (4). ZAP70 was matched only by a peptide shared with other proteins.
GOLM1 and MAP1A had no evidence of their own.

*What these proteins are.* The family and the usual location come from UniProt [7], and the pathways
from Reactome (release 99).

| Protein | Family and class | Pathway or role | Where it is usually found |
|---|---|---|---|
| **MPO**, myeloperoxidase | Peroxidase family; enzyme | [Neutrophil degranulation](https://reactome.org/content/detail/R-HSA-6798695); [ROS and RNS production in phagocytes](https://reactome.org/content/detail/R-HSA-1222556) | Neutrophils and monocytes |
| **ZAP70**, tyrosine-protein kinase ZAP-70 | Tyr protein kinase family, SYK/ZAP-70 subfamily; kinase | [TCR signaling](https://reactome.org/content/detail/R-HSA-202403); [B cell receptor signaling](https://reactome.org/content/detail/R-HSA-983705) | T and natural killer cells; early B-cell precursors |
| **UCHL1**, ubiquitin C-terminal hydrolase L1 | Peptidase C12 family; deubiquitinase | [Deubiquitination](https://reactome.org/content/detail/R-HSA-5688426); [UCH proteinases](https://reactome.org/content/detail/R-HSA-5689603) | Neurons and neuroendocrine cells |
| **CRYAB**, alpha-crystallin B chain | Small heat shock protein (HSP20) family; chaperone | [Cellular response to heat stress](https://reactome.org/content/detail/R-HSA-3371556) | Lens, heart muscle and other tissues |
| **MAP1A**, microtubule-associated protein 1A | MAP1 family; structural protein | Not in Reactome; links microtubules to other parts of the cytoskeleton (UniProt) | Brain |
| **GOLM1**, Golgi membrane protein 1 | GOLM family; membrane protein | [Post-translational protein phosphorylation](https://reactome.org/content/detail/R-HSA-8957275); function unknown according to UniProt | Widely expressed, mostly in epithelial cells |

The table gives biological context only. This pilot does not evaluate survival.

## Limits

- This is **one run from one patient**. No conclusions about survival or lymphoma subtypes can be
  drawn from it.
- A protein missing from the list is not proof that it is absent from the tissue.
- The agreement with Table S6 is a check of the workflow, not an independent validation: both
  results come from the same raw file.
- The 99% overlap is weak evidence on its own. A search can only find proteins that are in its
  library, and both searches probably used the same one: the authors deposited `phl004` with their
  data. The article does not say which library was used for the lymphoma samples.
- The extraction settings are suited to a TripleTOF 6600 (see "Are the settings right for this
  instrument?"), but they were not optimized for this particular file. Apart from the m/z window, no
  setting was varied.
- This is not a reproduction of the authors' pipeline. The differences and the reasons for them are
  listed in "What differs from the authors' pipeline, and why".
- The full export and the `.osw` files are not included because of their size.

## Plan for a second run with the authors' extraction tolerance

*Written on 2026-12-28, before looking at any result of the second run.*

The same file will be processed again with **one change**: the fragment ion extraction window goes
from 50 ppm (tool default) to **0.05 Th**, the tolerance that Zhu *et al.* report for their TripleTOF
data, read here as the full window width. At m/z 500, this is about twice as wide as before (50 ppm
is 0.025 Th there). Everything else
stays the same, including the library, the calibration peptides and the LDA classifier, so that any
difference can be traced to this setting.

The authors also report a 300 s retention time window. This pilot used 600 s as the full width,
which means 300 s to each side. The article does not say which of the two it means, so this setting
is not changed.

What will be compared, with the same filters as above:

1. proteins with at least one unique peptide, and those with two or more;
2. how many proteins are found in both runs, and in only one of them;
3. the correlation with `wlym3` in Table S6;
4. the number of unique peptides for the six candidate proteins.

More proteins will not automatically mean a better setting. The error-rate plots and the agreement
with `wlym3` will be considered together with the counts.

## Results of the second run

*Written on 2026-12-29. The plan above was not changed after the results were seen, except for its
title.*

**The wider window changed little.** It gave about 6% fewer proteins, and the two lists are mostly
the same.

**Identifications**

| | First run (50 ppm) | Second run (0.05 Th) | Change |
|---|---|---|---|
| **Proteins with at least one unique peptide** | **1,950** | **1,838** | **−5.7%** |
| Proteins with two or more unique peptides | 1,505 (77.2%) | 1,419 (77.2%) | −5.7% |
| Unique peptides | 10,891 | 10,241 | −6.0% |
| Peptide precursors, shared peptides included | 14,242 | 13,456 | −5.5% |
| pi0: peak groups / peptides / proteins | 0.756 / 0.747 / 0.691 | 0.755 / 0.749 / 0.701 | |
| Correlation with `wlym3` in Table S6 | 0.75 (1,190 precursors) | 0.78 (1,112 precursors) | |

**Overlap between the runs**

| Found in | Proteins | Share of all 2,032 | Share of the first run | Share of the second run | Based on a single peptide |
|---|---|---|---|---|---|
| **Both runs** | **1,756** | **86.4%** | **90.1%** | **95.5%** | 295 (16.8%) |
| First run only | 194 | 9.5% | 9.9% | | 115 (59.3%) |
| Second run only | 82 | 4.0% | | 4.5% | 54 (65.9%) |

For proteins found in both runs, "a single peptide" means one peptide in each run.

**Unique peptides per protein**

| | First run | Second run |
|---|---|---|
| Median (interquartile range) | 3 (2 to 7) | 3 (2 to 6) |
| Mean ± standard deviation | 5.6 ± 7.1 | 5.6 ± 7.0 |
| Maximum (MYH9) | 109 | 107 |
| 1 peptide | 445 (22.8%) | 419 (22.8%) |
| 2 to 5 peptides | 907 (46.5%) | 854 (46.5%) |
| 6 to 10 peptides | 338 (17.3%) | 325 (17.7%) |
| More than 10 peptides | 260 (13.3%) | 240 (13.1%) |

**Candidate proteins of this project (unique peptides)**

| | First run | Second run |
|---|---|---|
| MPO | 30 | 30 |
| CRYAB | 5 | 4 |
| UCHL1 | 4 | 2 |
| ZAP70, GOLM1, MAP1A | none | none |

- **More peptides, more stable.** Of the proteins with two or more peptides in the first run, 95%
  (1,426 of 1,505) were found again in the second. For proteins with one peptide, it was 74% (330 of
  445). A protein that rests on one peptide should be read with caution.
- **Agreement with the published matrix.** `wlym3` is the best match in both runs. The higher
  correlation of the second run is not an improvement: on the 1,054 precursors that both runs share
  with Table S6, the values are 0.794 and 0.796. The list of precursors changed, not the
  quantification.
- **Decision.** The first run (50 ppm) stays as the reference. The wider window brought no gain here.

### Which kinds of proteins were found?

![Functional groups in both runs and in the published list](protein_groups.png)

**Both runs show the same mix of protein groups:** no group differs by more than half a percentage
point. The largest named group is metabolism and energy (18% in both runs). Compared with the
published list, which combines 113 runs, this single run has a smaller share of chromatin, DNA and
transcription proteins (7% against 10%).

These are broad **functional groups, not evolutionary families**. The percentages count proteins;
they do not show how abundant each protein is. Each protein was placed in one group only: the first
group in the table below that shares a keyword with its UniProt entry [7]. About a third of the
proteins (33%) match more than one group, so the size of each group depends on this order. With the
order reversed, the two runs still differ by less than one percentage point in every group, but some of
the differences from the published list become much smaller.

<details>
<summary>Keywords used for each group, in order of priority</summary>

| Group | UniProt keywords |
|---|---|
| Translation and ribosome | Aminoacyl-tRNA synthetase, Elongation factor, Initiation factor, Protein biosynthesis, Ribosomal protein, Translation regulation |
| RNA processing | RNA-binding, Ribonucleoprotein, Ribosome biogenesis, Spliceosome, mRNA processing, mRNA splicing, mRNA transport, rRNA processing, tRNA processing |
| Protein folding and degradation | Chaperone, Proteasome, Ubl conjugation pathway |
| Immune defense and blood | Acute phase, Adaptive immunity, Antiviral defense, Blood coagulation, Complement pathway, Hemostasis, Immunity, Immunoglobulin, Immunoglobulin domain, Inflammatory response, Innate immunity, MHC I, MHC II, Oxygen transport |
| Chromatin, DNA and transcription | Chromatin regulator, DNA damage, DNA recombination, DNA repair, DNA replication, DNA-binding, Nucleosome core, Transcription, Transcription regulation |
| Signaling | GTP-binding, GTPase activation, Guanine-nucleotide releasing factor, Protein phosphatase, Receptor, Serine/threonine-protein kinase, Transducer, Tyrosine-protein kinase, Wnt signaling pathway |
| Metabolism and energy | ATP synthesis, Amino-acid biosynthesis, Carbohydrate metabolism, Electron transport, Fatty acid metabolism, Gluconeogenesis, Glycolysis, Hydrogen ion transport, Isomerase, Ligase, Lipid biosynthesis, Lipid metabolism, Lyase, Nucleotide metabolism, One-carbon metabolism, Oxidoreductase, Pentose shunt, Purine biosynthesis, Pyrimidine biosynthesis, Respiratory chain, Transferase, Tricarboxylic acid cycle |
| Cytoskeleton, adhesion and matrix | Actin-binding, Cell adhesion, Collagen, Cytoskeleton, Extracellular matrix, Intermediate filament, Keratin, Microtubule, Motor protein, Muscle protein |
| Transport and trafficking | ER-Golgi transport, Endocytosis, Exocytosis, Ion transport, Lipid transport, Protein transport, Transport |
| Other or unclassified | None of the above, or no current UniProt entry (10 of the 2,032 proteins) |

</details>

### Limits of this comparison

- Each setting was run once, on one file. Small differences should not be over-interpreted.
- It does not show that the authors' tolerance is wrong for their own pipeline, which used
  different software settings and 113 runs.

## Perspective: tumor cells or their surroundings?

Several of the six candidate proteins are typical of cells other than the lymphoma cell: neutrophils
and monocytes (MPO), T cells (ZAP70) and nerve tissue (UCHL1, MAP1A). Each sample is a piece of
tissue, so it mixes tumor cells with the cells around them. This raises a question for the next
stages of the project:

> **Do these candidates describe the lymphoma cells, or the microenvironment around them?**

One run cannot answer it. A first step could use the published matrix (Table S6, 113 runs): if a
candidate reflects a surrounding cell type, its level should rise and fall together with other
proteins of that cell type. For example, MPO could be compared with other neutrophil proteins, and
UCHL1 with other nerve tissue proteins. This would be a clue, not proof. Showing which cells carry the
protein needs a method that looks at the tissue itself, such as immunohistochemistry.

## Credits

Pilot run on Galaxy by [@shgutierrez](https://github.com/shgutierrez). Claude (Anthropic) helped
with troubleshooting, computed the counts and the comparisons above, made the figure of
functional groups, and drafted this page, which was reviewed by the author. The functional groups use
keywords from [UniProt](https://www.uniprot.org/) (CC BY 4.0), and the pathways come from
[Reactome](https://reactome.org/) (CC0), both read in December 2026.

1. Zhu Y, *et al.* (2019). *Mol Oncol* 13(11):2305–2328. [doi:10.1002/1878-0261.12570](https://doi.org/10.1002/1878-0261.12570)
2. Chambers MC, *et al.* (2012). *Nat Biotechnol* 30(10):918–920. [doi:10.1038/nbt.2377](https://doi.org/10.1038/nbt.2377)
3. Rosenberger G, *et al.* (2014). *Sci Data* 1:140031. [doi:10.1038/sdata.2014.31](https://doi.org/10.1038/sdata.2014.31)
4. Röst HL, *et al.* (2014). *Nat Biotechnol* 32(3):219–223. [doi:10.1038/nbt.2841](https://doi.org/10.1038/nbt.2841)
5. Teleman J, *et al.* (2015). *Bioinformatics* 31(4):555–562. [doi:10.1093/bioinformatics/btu686](https://doi.org/10.1093/bioinformatics/btu686)
6. Rosenberger G, *et al.* (2017). *Nat Methods* 14(9):921–927. [doi:10.1038/nmeth.4398](https://doi.org/10.1038/nmeth.4398)
7. UniProt Consortium (2025). *Nucleic Acids Res* 53(D1):D609–D617. [doi:10.1093/nar/gkae1010](https://doi.org/10.1093/nar/gkae1010)
