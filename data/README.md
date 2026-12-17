# data/

No data is versioned here. Everything is downloaded by script from PRIDE/ProteomeXchange,
so anyone can rebuild this folder from scratch.

| Folder | Contents | Versioned? |
|---|---|---|
| `raw/` | files exactly as downloaded from PRIDE, untouched | no |
| `interim/` | intermediate steps (mapped IDs, filtered tables) | no |
| `processed/` | final harmonized matrix, ready for analysis | no |
| `metadata/` | accession table and data dictionaries | **yes** |

The list of accessions and the role of each one is in [`metadata/accessions.tsv`](metadata/accessions.tsv).

**Golden rule:** `raw/` is read-only. No script writes there after the download.
