# Input files and formats

The repository does not include any molecular data. The following inputs are referenced by the supplied notebooks/scripts.

| Input | Used by | Purpose |
|---|---|---|
| `fasudil.pdb` | Distribution extraction notebook | Structure/topology loaded by MDAnalysis |
| `no_pbc.xtc` | Distribution extraction notebook | Trajectory |
| `cgbuilder.ndx` | Distribution extraction notebook | Bead groups such as `[ B1 ]`, `[ B2 ]` |
| `bonds.ndx` | Plotting notebook | Labels for bond distribution panels |
| `angles.ndx` | Plotting notebook | Labels for angle distribution panels |
| `dihedrals.ndx` | Plotting notebook | Labels for dihedral distribution panels |
| `ligand_beads_list.txt` | Topology modification notebook | Ligand bead types |
| Protein `.itp` | Topology modification and rescaling | Protein molecule/bead definitions |
| MARTINI `.itp` | Topology modification and rescaling | Force-field nonbonded parameters |
| AA/CG distribution folders | Plotting notebook | Paired distributions for comparison |

## Important format assumptions

- The extraction notebook expects index group labels `B1`, `B2`, etc., and interprets atom indices as one-based.
- The plotting notebook reads two numeric columns from distribution files and expects `.xvg` extensions in its AA/CG comparison section.
- The extraction notebook writes distribution data with `.txt` extensions. Change one side of this interface before chaining those two notebooks.
- The standalone rescaling script expects the protein molecule type name `Protein` and uses the exact water bead name `W`.
- Keep all local input files outside the public repository unless you have permission to distribute them.
