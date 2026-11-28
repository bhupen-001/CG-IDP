# MARTINI 3 Topology Modification and Structural Distribution Analysis

Python scripts and Jupyter notebooks for selected MARTINI coarse-grained (CG) topology-editing and structural-analysis tasks. The supplied workflows cover:

1. Extracting time series and distributions of CG bond lengths, angles, and dihedral angles from a trajectory using MDAnalysis.
2. Plotting individual distributions and comparing mapped all-atom (AA) and CG distributions.
3. Identifying ligand/protein bead-type overlaps and modifying MARTINI topology bead-type labels.
4. Rescaling protein–water nonbonded interaction parameters in a MARTINI `.itp` topology file.

This repository contains **code and documentation only**. It does not contain molecular structures, trajectories, topology files, index files, or generated results.

> **Important:** These are research scripts prepared for particular input layouts and MARTINI topology conventions. Review the input assumptions and inspect all generated topology files before using them in a production simulation. Always retain an unmodified copy of your original topology.

## Repository layout

```text
Martini3-Topology-and-Structural-Analysis/
├── README.md
├── requirements.txt
├── environment.yml
├── .gitignore
├── CITATION.cff
├── notebooks/
│   ├── 01_extract_cg_bond_angle_dihedral_distributions.ipynb
│   ├── 02_plot_and_compare_aa_cg_distributions.ipynb
│   ├── 03_modify_martini_topology_for_ligand_beads.ipynb
│   └── 04_rescale_protein_water_interactions_walkthrough.ipynb
├── scripts/
│   └── rescale_martini_itp.py
└── docs/
    └── INPUT_FILES.md
```

## Contents and functionality

### 1. Extract CG bond, angle, and dihedral distributions

**Notebook:** `notebooks/01_extract_cg_bond_angle_dihedral_distributions.ipynb`

The notebook uses MDAnalysis to read a coordinate structure and trajectory, then reads a GROMACS-style `.ndx` file containing bead groups such as `B1`, `B2`, etc. For each configured bead-group combination, it calculates:

- Bond distances between group centres of geometry (COGs), converted from Å to nm.
- Angles formed by three group COGs, in degrees.
- Dihedral angles formed by four group COGs, in degrees.

For each observable it writes a time series and a 100-bin probability-density histogram. Output directories are created as:

- `bonds_mapped/`
- `angles_mapped/`
- `dihedrals_mapped/`

The notebook currently has specific input filenames and predefined bond/angle/dihedral combinations in its first code cell. Edit these for your own system.

**Input assumptions in the supplied notebook**
- Structure file: `fasudil.pdb`
- Trajectory file: `../no_pbc.xtc`
- Index file: `cgbuilder.ndx`
- The index file contains groups named `B1`, `B2`, and so on.
- Atom indices in the `.ndx` file are treated as 1-based and converted to 0-based Python indices.
- The calculation uses the mean Cartesian position of the atoms in each group as its COG.

**Important implementation note:** The notebook deletes and recreates the three output directories at the start. Back up any existing results in those directories before running it. The current dihedral loop checks only the first three group names before indexing the fourth; ensure all four groups exist in the index file.

### 2. Plot distributions and compare AA and CG data

**Notebook:** `notebooks/02_plot_and_compare_aa_cg_distributions.ipynb`

The notebook contains plotting workflows for bond, angle, and dihedral distributions.

It includes:
- Plotting distributions from `bonds_mapped`, `angles_mapped`, and `dihedrals_mapped`.
- Reading `.ndx` mapping files (`bonds.ndx`, `angles.ndx`, `dihedrals.ndx`) to label plots.
- Creating paginated multi-panel PDF figures.
- Using common axis limits to facilitate visual comparison.
- Calculating and displaying mean and standard deviation of the x-coordinate values.
- Comparing AA and CG distributions from corresponding folders.

**Input assumptions**
- Distribution folders contain files named like `distr_*.xvg`.
- Mapping files are named `bonds.ndx`, `angles.ndx`, and `dihedrals.ndx`.
- The AA and CG distribution folders contain corresponding files with matching/sort-compatible names.

**Important compatibility note:** Notebook 1 writes distribution files with a `.txt` extension, whereas the plotting notebook searches for `.xvg` files. If you use Notebook 1 outputs directly, either change the plotting notebook's file filter to `.txt` or adapt the extraction output naming. The AA-vs-CG plotting cell pairs sorted filenames by position and uses the smaller file count; verify that each AA file is paired with its intended CG counterpart. The final output path in the supplied comparison cell is hard-coded and should be changed to a valid directory on your computer.

### 3. Identify bead types and modify MARTINI topology files

**Notebook:** `notebooks/03_modify_martini_topology_for_ligand_beads.ipynb`

This notebook contains a sequence of operations to:
- Read a ligand bead list and identify unique ligand bead types.
- Extract unique protein bead types from the `[ atoms ]` section of a protein `.itp` file.
- Determine bead types common to the ligand and protein lists.
- Add an `L` prefix to selected bead-type labels in a topology file.
- Generate a topology in which selected ligand-associated bead–water interaction parameters are set to a chosen scaling convention, including the notebook's `Lambda=1.0` and `Lambda=0.9` stages.

The notebook uses hard-coded paths and filenames such as `ligand_beads_list.txt`, `martini_v3.0.0_p_resc.itp`, and files under `itps_modification/`. Edit these paths to match your working directory.

**Important review notes**
- The topology-editing function writes each original line before it checks whether a modified line should also be written. Consequently, matching lines can appear in both original and modified form in the output. Inspect this behaviour and the generated `.itp` file carefully before simulation use.
- The supplied notebook uses a ligand bead-list file in more than one stage. Confirm that the intended list (unique ligand beads versus common ligand/protein beads) is being supplied for your system.
- The bead matching in the water-interaction stage uses substring checks on complete text lines. Review matches to avoid unintended bead-name matches.
- Run the workflow on copies of topology files, never on the only copy of a force-field or molecule topology.

### 4. Rescale protein–water nonbonded interactions

**Notebook:** `notebooks/04_rescale_protein_water_interactions_walkthrough.ipynb`  
**Command-line script:** `scripts/rescale_martini_itp.py`

The Python script is a command-line utility that:
1. Reads a protein topology (`.itp`) and extracts bead types from the molecule named `Protein`.
2. Reads a MARTINI topology containing `[ nonbond_params ]`.
3. Finds nonbonded parameter lines pairing a protein bead type with the water bead type `W`.
4. Multiplies the fifth field (epsilon parameter) by a user-provided scaling factor.
5. Writes a new topology file and reports the number of matched and modified lines.

Example command:

```bash
python scripts/rescale_martini_itp.py \
    -i path/to/martini_v3.0.0.itp \
    -p path/to/protein.itp \
    -l 0.90 \
    -np 1 \
    -o output/martini_v3.0.0_protein_water_scaled.itp
```

Arguments:

| Argument | Meaning |
|---|---|
| `-i`, `--martini_input` | MARTINI topology containing nonbonded parameters |
| `-p`, `--protein_input` | Protein molecule topology containing bead information |
| `-l`, `--lambda_factor` | Multiplicative scaling factor applied to epsilon |
| `-np`, `--num_proteins` | Number of protein molecules to extract (default: 1) |
| `-o`, `--output` | Output topology filename |

For example, `-l 0.90` multiplies the selected epsilon values by 0.90. `-l 1.10` multiplies them by 1.10.

**Assumptions and limitations of the supplied script**
- The protein molecule type is expected to be named `Protein`.
- The parser expects a conventional `[ atoms ]` section and extracts the second whitespace-separated field as the bead type.
- Water is matched using the exact bead label `W`; other water bead labels are not included by this script.
- The script begins processing after `[ nonbond_params ]` and continues through the remainder of the file. Confirm the structure of your topology and review every changed line.
- The parser is intentionally simple and should be tested against the exact MARTINI topology version and formatting used in your project.

The `.ipynb` file is a walkthrough/duplicate implementation; the `.py` file is the standalone command-line version.

## Installation

### Option A: Conda (recommended)

```bash
conda env create -f environment.yml
conda activate martini3-analysis
```

### Option B: pip

```bash
python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows

python -m pip install -r requirements.txt
```

The topology-rescaling command-line script uses only the Python standard library. MDAnalysis is required for trajectory analysis; NumPy and Matplotlib are used in the notebooks.

## Running the notebooks

Start Jupyter from the repository root:

```bash
jupyter lab
```

Open the notebooks in the `notebooks/` directory. Before running, update the filenames, paths, index groups, bead combinations, and AA/CG folder names to match your local input data.

## Expected local input layout (example)

The following is an example only; the files are not included in this repository:

```text
project/
├── fasudil.pdb
├── no_pbc.xtc
├── cgbuilder.ndx
├── bonds.ndx
├── angles.ndx
├── dihedrals.ndx
├── ligand_beads_list.txt
├── martini_v3.0.0.itp
├── protein.itp
├── bonds_mapped/
├── angles_mapped/
└── dihedrals_mapped/
```

See [`docs/INPUT_FILES.md`](docs/INPUT_FILES.md) for details.

## Reproducibility and safety

- Keep original topology files unchanged and write modifications to new output files.
- Check the output `.itp` diff and validate the topology with GROMACS preprocessing before using it in MD.
- Record the MARTINI version, scaling factor, bead definitions, and exact input files used.
- Do not upload trajectories, structures, unpublished data, or collaborator-owned files unless you have permission.
- Remove machine-specific paths and private information from notebooks before making the repository public.
- Clear notebook outputs if they contain private structures, paths, or unpublished results.

## Citation

Please cite the software and methods you use, including MDAnalysis, GROMACS, and the MARTINI force field. If you use or adapt this repository, cite the repository URL and include the relevant software/method references in your work. See `CITATION.cff` for repository citation metadata.

## Current status

This repository is a documented collection of research scripts and notebooks. It is not yet a packaged Python library, and the scripts have not been generalized to arbitrary MARTINI systems. Input parsing, topology editing, and plotting assumptions should be validated for each new system before scientific use.
