# Input files referenced by the notebooks

No molecular data are included in this repository.

| Input | Used in | Purpose |
|---|---|---|
| `fasudil.pdb` | CG distribution extraction | Structure/topology |
| `no_pbc.xtc` | CG distribution extraction | Trajectory |
| `cgbuilder.ndx` | CG distribution extraction | CG bead groups such as `[ B1 ]` |
| `bonds.ndx`, `angles.ndx`, `dihedrals.ndx` | Distribution plotting | Mapping/labels |
| AA and CG distribution folders | Distribution comparison | Numeric distributions to overlay |
| Ligand bead-list text file | Ligand topology modification | Ligand bead types |
| Protein `.itp` | Topology modification/scaling | Protein molecule and bead definitions |
| MARTINI `.itp` | Topology modification/scaling | Nonbonded parameters |
| Topology + trajectory | Contact probability, Kd, residence time | Protein/ligand coordinates over time |

## Notebook-specific assumptions

- The structural-distribution notebook refers to `fasudil.pdb`, `../no_pbc.xtc`, and `cgbuilder.ndx`; index groups are named `B1`, `B2`, etc.
- The plotting notebook expects mapped distribution folders and `.ndx` mapping files. Its AA/CG comparison section searches for `.xvg` files, whereas the extraction notebook writes `.txt` files by default.
- The contact-probability notebook expects an MDAnalysis-recognized `protein` selection and a ligand residue name (default `LIG`). The distance cutoff is applied to MDAnalysis coordinates, typically Å.
- The Kd and residence-time notebooks use a protein selection of `protein`, ligand selection by residue name (default `LIG`), and a default contact cutoff of 7.0 coordinate units.
- The topology-rescaling script expects a protein molecule type named `Protein` and a water bead named `W`.

Edit hard-coded paths, residue selections, and parameter values before running. Do not upload private or unpublished data without permission.
