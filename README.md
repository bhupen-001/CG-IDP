# MARTINI 3 IDP-Ligand Binding Dynamics: FF Modification, Contact Analysis, Binding Kinetics, and Residence times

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


### Rescale protein–water nonbonded interactions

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


## Citation and license

Cite the software and methods used, including MARTINI, GROMACS, and MDAnalysis, as appropriate. If you use this repository, cite its GitHub URL and identify the notebook or script used.

No open-source license is included. Public visibility does not itself grant permission to reuse, modify, or redistribute code. Add a license only after confirming ownership and any institutional or collaborator requirements.

## Scope and status

This is a collection of research scripts, not a packaged or universally validated software library. The notebooks contain project-specific paths and assumptions and should be adapted, tested, and validated for each new system and scientific question. The scripts have been statically reviewed, but they have not been run end-to-end because the required simulation inputs were not supplied.
