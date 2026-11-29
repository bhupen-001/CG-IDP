# MARTINI 3 IDP-Ligand Binding Dynamics: Topology Modification, Ligand building, Contact Analysis, Binding Kinetics, and Residence times

A collection of Python scripts and Jupyter notebooks for selected MARTINI 3 coarse-grained molecular-dynamics workflows. The repository includes force-field topology editing, structural distribution analysis, all-atom/coarse-grained distribution comparison, residue-wise protein–ligand contacts, ligand residence-time analysis, and protein-centric binding metrics.

**Code only:** this repository does not include molecular structures, trajectories, topology files, index files, or generated simulation results. The notebooks contain project-specific input paths and assumptions that must be adapted before use.

## Repository structure

```text
Martini3-Topology-and-Structural-Analysis/
├── README.md
├── requirements.txt
├── environment.yml
├── .gitignore
├── CITATION.cff
├── LICENSE_NOT_INCLUDED.txt
├── docs/
│   ├── INPUT_FILES.md
│   └── CODE_REVIEW_NOTES.md
├── notebooks/
│   ├── 01_extract_cg_bond_angle_dihedral_distributions.ipynb
│   ├── 02_plot_and_compare_aa_cg_distributions.ipynb
│   ├── 03_modify_martini_topology_for_ligand_beads.ipynb
│   ├── 04_rescale_protein_water_interactions_walkthrough.ipynb
│   ├── 05_residue_ligand_contact_probability.ipynb
│   ├── 06_protein_centric_kd_estimation.ipynb
│   └── 07_ligand_residence_time_analysis.ipynb
└── scripts/
    └── rescale_martini_itp.py
```

## Workflows and notebooks

### 1. Extract coarse-grained bond, angle, and dihedral distributions

**Notebook:** `notebooks/01_extract_cg_bond_angle_dihedral_distributions.ipynb`

Uses MDAnalysis to read a structure and trajectory, and a GROMACS-style `.ndx` file to define coarse-grained bead groups. For selected bead-group combinations, it calculates:

- Distances between group centres of geometry (COGs), converted from Å to nm.
- Angles between three selected group COGs, in degrees.
- Dihedral angles between four selected group COGs, in degrees.
- Time series and 100-bin probability-density histograms.

Outputs are written to `bonds_mapped/`, `angles_mapped/`, and `dihedrals_mapped/`.

The supplied notebook refers to `fasudil.pdb`, `../no_pbc.xtc`, and `cgbuilder.ndx`; index groups are expected to be named `B1`, `B2`, etc. The notebook interprets index-file atom indices as one-based and converts them to zero-based Python indices.

**Caution:** The notebook deletes and recreates its three output directories before writing. Back up existing results before running. Check that all four groups required for each dihedral exist.

### 2. Plot and compare all-atom (AA) and coarse-grained (CG) distributions

**Notebook:** `notebooks/02_plot_and_compare_aa_cg_distributions.ipynb`

Provides plotting routines for bond, angle, and dihedral distributions:

- Individual distribution plots.
- Paginated multi-panel PDF figures.
- Shared/global axis ranges for visual comparison.
- AA versus CG distribution overlays.
- Mean and standard-deviation calculations for plotted distributions.

The notebook expects mapped distribution folders and files such as `bonds.ndx`, `angles.ndx`, and `dihedrals.ndx`. Its AA/CG comparison section searches for `.xvg` files and pairs sorted filenames.

**Compatibility note:** Notebook 1 writes distribution files with `.txt` extensions, while the comparison notebook's AA/CG section searches for `.xvg` files. Change the output extension or input filter before chaining the notebooks. Verify AA/CG file pairing manually; sorted filename order does not guarantee matching observables. Replace machine-specific output paths.

### 3. Identify and modify ligand-associated MARTINI bead types

**Notebook:** `notebooks/03_modify_martini_topology_for_ligand_beads.ipynb`

Contains code cells to:

- Read and count unique ligand bead types.
- Read and count unique protein bead types from a protein topology.
- Identify bead types common to ligand and protein.
- Modify selected bead labels in an `.itp` topology, including adding an `L` prefix according to the notebook's naming convention.
- Edit selected epsilon parameters for ligand-associated bead types, including `Lambda=1.0` and `Lambda=0.9` stages.

Update hard-coded filenames and paths, and confirm which bead list is passed to each operation.

**Important code-review warning:** In the supplied topology-writing function, the original line is written before the code checks whether a modified version should also be written. Matching lines may therefore be duplicated. Inspect and correct this behaviour before relying on generated topology files. Review substring-based bead matching to avoid unintended matches.

### 4. Rescale protein–water nonbonded interactions

**Notebook:** `notebooks/04_rescale_protein_water_interactions_walkthrough.ipynb`  
**Standalone command-line script:** `scripts/rescale_martini_itp.py`

The standalone script:

1. Reads a protein `.itp` and extracts bead types from a molecule type expected to be named `Protein`.
2. Reads a MARTINI topology containing `[ nonbond_params ]`.
3. Finds parameter lines pairing a protein bead type with water bead label `W`.
4. Multiplies the fifth whitespace-separated field (epsilon) by a user-specified factor.
5. Writes a separate output topology and reports matched and modified line counts.

Example:

```bash
python scripts/rescale_martini_itp.py \
    -i path/to/martini_v3.0.0.itp \
    -p path/to/protein.itp \
    -l 0.90 \
    -np 1 \
    -o output/martini_protein_water_scaled.itp
```

| Option | Description |
|---|---|
| `-i`, `--martini_input` | MARTINI topology containing nonbonded parameters |
| `-p`, `--protein_input` | Protein molecule topology |
| `-l`, `--lambda_factor` | Multiplicative factor applied to epsilon |
| `-np`, `--num_proteins` | Number of protein molecules to extract (default: 1) |
| `-o`, `--output` | Output topology filename |

A factor of `0.90` multiplies selected epsilon values by 0.90.

**Assumptions/limitations:** The parser expects a molecule type named `Protein`, a conventional `[ atoms ]` section, and water bead type `W`. It begins processing after `[ nonbond_params ]` and continues to the end of the file. Confirm that these assumptions match the topology format you use. Test on copies and validate edited topologies with GROMACS preprocessing.

### 5. Residue-wise protein–ligand contact probability

**Notebook:** `notebooks/05_residue_ligand_contact_probability.ipynb`

Uses MDAnalysis to calculate residue-wise contacts between ligand atoms and protein residues over trajectory frames. The main routine:

- Loads a topology and trajectory with `MDAnalysis.Universe`.
- Selects protein atoms using the `protein` selection and ligand atoms using a configurable residue name (default `LIG`).
- Calculates the minimum ligand–residue atom distance for each ligand/residue pair per frame.
- Defines a contact when the minimum distance is below a configurable cutoff (default `7.0`, typically Å for standard MD coordinate files).
- Tracks consecutive contact durations and retains contact episodes meeting a minimum residence-time threshold (default `0.40`).
- Normalizes retained contact-frame counts by the total number of trajectory frames.
- Uses Joblib parallel processing for multiple topology/trajectory pairs.
- Plots contact probability against protein residue number, with grouped or separate ligand plots.

Key parameters:

| Parameter | Default | Meaning |
|---|---:|---|
| `resname` | `LIG` | Ligand residue name in the topology |
| `cutoff` | `7.0` | Minimum atom–atom distance threshold |
| `frame_interval` | `0.200` | Time represented by one saved frame |
| `min_residence_time` | `0.40` | Minimum continuous contact duration retained |
| `n_cpus` | `14` | Number of parallel workers |

`frame_interval` and `min_residence_time` must use the same time unit. The notebook prints simulation time with an `ns` label; verify the actual saved-frame spacing and units for your trajectory.

**Interpretation note:** This is a residence-time-filtered contact fraction, not an unfiltered instantaneous contact probability: contact episodes shorter than `min_residence_time` are excluded before normalization. In the combined plotting function, the contact matrix is flattened before plotting against residue numbers; this is only dimensionally appropriate for a single ligand residue/copy. For multiple ligand residues, use the separate-ligand plotting function or revise the aggregation logic.

### 6. Protein-centric dissociation constant (Kd) estimation

**Notebook:** `notebooks/06_protein_centric_kd_estimation.ipynb`

Implements a protein-centric occupancy-based estimate using MDAnalysis. It:

- Selects protein atoms with the `protein` selection and ligand copies by a configurable residue name (default `LIG`).
- Calculates the minimum ligand-to-protein distance in each trajectory frame.
- Defines ligand–protein contact using a distance cutoff (default `7.0`).
- Uses a minimum residence-time criterion (default `0.40`) when determining whether the protein is considered occupied.
- Calculates bound and unbound frame fractions (`Pb` and `Pu`).
- Estimates ligand concentration from the number of ligand copies and a cubic box size (default `18.10 nm`).
- Computes reported `Kd`, `koff`, and `kon` values using the equations implemented in the notebook.
- Processes multiple topology/trajectory pairs in parallel with Joblib and plots grouped Kd bar charts in mM.

Key parameters include `cutoff`, `box_size`, `frame_interval`, `min_residence_time`, `aa_scaling`, and `n_cpus`.

**Scientific and implementation caution:** Treat these outputs as estimates from the notebook's stated occupancy model, not automatically as rigorous equilibrium or kinetic constants. The code's current residence-time bookkeeping counts frames only after the threshold has been reached and resets a contact timer when contact ends; inspect whether that matches the intended definition of bound occupancy. The final-frame adjustment may also affect the `Pb + Pu` sum. The implemented `koff` expression is based on unbound-frame count divided by total scaled simulation time, rather than an explicitly counted dissociation-event rate. Validate the estimator against a clearly defined kinetic model and independent reference data before interpreting or publishing `kon`, `koff`, or `Kd`.

**Code issue:** The first cell calls `re.search` in `extract_details_from_path` but does not import the `re` module. Add `import re` before using that helper. The plotting cell also relies on definitions from the first cell having been executed. The path-based ligand-name mapping also uses duplicate protein-only patterns for two ligand names per protein, so the first matching name can be returned for both systems; revise the patterns to uniquely identify each ligand.

### 7. Ligand residence-time analysis

**Notebook:** `notebooks/07_ligand_residence_time_analysis.ipynb`

Uses MDAnalysis to identify ligand–protein contact events and analyze ligand residence times. It:

- Loads topology/trajectory pairs and selects protein and ligand atoms.
- Calculates the minimum ligand-to-protein distance per frame.
- Defines contact using a distance cutoff (default `7.0`).
- Tracks continuous contact episodes separately for each ligand copy.
- Records all contact events and retains events at or above a minimum residence-time threshold (default `0.40`).
- Calculates average retained residence times.
- Processes multiple trajectories in parallel with Joblib.
- Plots residence-time histograms, including a combined plot that groups ligand copies by ligand identity.
- Applies an `aa_scaling` factor (default `3.0`) to display scaled residence times.

Key parameters include `cutoff`, `frame_interval`, `min_residence_time`, `aa_scaling`, `n_cpus`, and histogram bin width.

**Interpretation and implementation cautions:**

- The notebook increments `total_bound_time` separately for every ligand copy. If multiple ligand copies are simultaneously bound, this sum can exceed the total trajectory time, making the printed `Pb`/`Pu` fractions invalid as protein-level occupancy fractions. The residence-event lists are tracked per ligand and are distinct from this aggregate-time calculation.
- Events still in contact at the final frame are included, but these are right-censored by the trajectory end; they are not necessarily complete residence events.
- The `aa_scaling` factor is applied to event durations for plotting. Its physical justification and units should be stated for the force field and comparison being used.
- The notebook prints simulation time with an `ns` label; ensure `frame_interval` is actually expressed in ns and matches the saved trajectory interval.

## Installation

### Conda (recommended)

```bash
conda env create -f environment.yml
conda activate martini3-analysis
```

### pip / virtual environment

```bash
python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows
python -m pip install -r requirements.txt
```

The topology-rescaling script uses the Python standard library. The notebooks require MDAnalysis, NumPy, Matplotlib, and JupyterLab. The contact, Kd, and residence-time notebooks additionally use Joblib; the residence-time notebook uses tqdm.

## Running the notebooks and script

Start JupyterLab from the repository root:

```bash
jupyter lab
```

Open the required notebook in `notebooks/`, update paths and system-specific selections, then execute the cells in order.

For command-line help:

```bash
python scripts/rescale_martini_itp.py --help
```

## Input data

No input data are included. Depending on the workflow, you may need structure/topology files (PDB/GRO), trajectories (XTC/TRR), GROMACS index files (`.ndx`), protein and MARTINI topology files (`.itp`), ligand bead-list text files, and AA/CG distribution folders. See [`docs/INPUT_FILES.md`](docs/INPUT_FILES.md).

## Reproducibility and safe use

- Keep pristine copies of force-field and molecule topology files.
- Write modified topologies to new files; do not overwrite original force-field files.
- Inspect topology diffs and check for duplicate or unintended parameter lines.
- Validate edited topologies with GROMACS preprocessing before simulation.
- Confirm atom selections, residue numbering, units, periodic-boundary handling, and trajectory frame spacing.
- Verify AA/CG distribution correspondence before interpreting overlays.
- Validate the contact, residence-time, and Kd definitions before assigning physical meaning to reported quantities.
- Record MARTINI version, input files, bead definitions, scaling factors, contact cutoff, frame interval, residence-time filter, and any time-scaling factor.
- Do not publish private trajectories, unpublished results, collaborator data, or machine-specific paths without permission.
- Review notebook outputs before making the repository public.

## Citation and license

Cite the software and methods used, including MARTINI, GROMACS, and MDAnalysis, as appropriate. If you use this repository, cite its GitHub URL and identify the notebook or script used.

No open-source license is included. Public visibility does not itself grant permission to reuse, modify, or redistribute code. Add a license only after confirming ownership and any institutional or collaborator requirements.

## Scope and status

This is a collection of research scripts, not a packaged or universally validated software library. The notebooks contain project-specific paths and assumptions and should be adapted, tested, and validated for each new system and scientific question. The scripts have been statically reviewed, but they have not been run end-to-end because the required simulation inputs were not supplied.
