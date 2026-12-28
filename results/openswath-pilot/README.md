# OpenSWATH pilot: one run, from raw file to protein list

This folder holds the quality-control plots and the protein list from a pilot reprocessing of
**one** SWATH-MS run of [PXD014943](https://www.ebi.ac.uk/pride/archive/projects/PXD014943)
(Zhu *et al.*, 2019 [1]). The goal was to test whether the raw data can be reprocessed with free,
open tools on a public server, and whether the result agrees with the published one.

**At a glance**

| | |
|---|---|
| Proteins identified at 1% FDR | **1,950** |
| Of these, also in the published list | 99% (1,935 of 1,950); a high value is expected, because both searches probably used the same library |
| Share of the published list seen in this single run | **34%** (1,935 of 5,769, from 113 runs) |
| Published run that agrees best with the pilot | **the same sample**, out of 113 (closely followed by another region of the same tumor) |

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

| Count | This pilot (1 run) | Zhu 2019, Table S6 (113 runs) |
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

## Limits

- This is **one run from one patient**. It says nothing about survival or lymphoma subtypes.
- A protein missing from the list is not proof that it is absent from the tissue.
- The agreement with Table S6 is a check of the workflow, not an independent validation: both
  results come from the same raw file.
- The 99% overlap is weak evidence on its own. A search can only find proteins that are in its
  library, and both searches probably used the same one: the authors deposited `phl004` with their
  data. The article does not say which library was used for the lymphoma samples.
- Most OpenSwathWorkflow settings were left at their defaults, and the extraction was not tuned for
  the TripleTOF 6600.
- The full export and the `.osw` files are not included because of their size.

## Next step: a second run with the authors' extraction tolerance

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

## Credits

Pilot run on Galaxy by [@shgutierrez](https://github.com/shgutierrez). Claude (Anthropic) helped
with troubleshooting, computed the counts and the comparison above, and drafted this page, which
was reviewed by the author.

1. Zhu Y, *et al.* (2019). *Mol Oncol* 13(11):2305–2328. [doi:10.1002/1878-0261.12570](https://doi.org/10.1002/1878-0261.12570)
2. Chambers MC, *et al.* (2012). *Nat Biotechnol* 30(10):918–920. [doi:10.1038/nbt.2377](https://doi.org/10.1038/nbt.2377)
3. Rosenberger G, *et al.* (2014). *Sci Data* 1:140031. [doi:10.1038/sdata.2014.31](https://doi.org/10.1038/sdata.2014.31)
4. Röst HL, *et al.* (2014). *Nat Biotechnol* 32(3):219–223. [doi:10.1038/nbt.2841](https://doi.org/10.1038/nbt.2841)
5. Teleman J, *et al.* (2015). *Bioinformatics* 31(4):555–562. [doi:10.1093/bioinformatics/btu686](https://doi.org/10.1093/bioinformatics/btu686)
6. Rosenberger G, *et al.* (2017). *Nat Methods* 14(9):921–927. [doi:10.1038/nmeth.4398](https://doi.org/10.1038/nmeth.4398)
