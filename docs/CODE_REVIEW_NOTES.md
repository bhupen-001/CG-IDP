# Static code-review notes

These notes describe issues observed in the supplied notebooks. They are not a substitute for testing on representative input systems.

## Distribution extraction and plotting
- The extraction notebook writes distribution files with `.txt` extensions; the AA/CG comparison notebook searches for `.xvg` files.
- The plotting notebook pairs sorted files. Confirm that each pair represents the same observable.
- The extraction notebook recreates output directories, so existing outputs in those directories may be deleted.

## Ligand topology editing
- The supplied topology-writing function appears to write the original line before also writing a modified matching line. This can duplicate matching entries.
- Substring matching of bead names should be checked for accidental partial matches.

## Path-based labels
- The `extract_details_from_path` helper in the contact, Kd, and residence-time notebooks maps both ligand names for a given protein using the same protein-only regular expression (for example, both AR ligands use `r"AR"`). Since the first matching rule wins, the second ligand label for that protein will not be selected as intended. Use distinct path patterns or explicit metadata for each ligand.

## Contact probability
- The main plotting function flattens the ligand-by-residue contact matrix before plotting it against the residue-number vector. For more than one ligand copy, the flattened array may not have the same length as the residue-number array. The separate-ligand plotting function handles the matrix as multiple curves.
- The reported quantity excludes contact events shorter than the residence-time threshold; it is a filtered contact fraction rather than an instantaneous contact probability.
- Verify frame interval units and the use of periodic boundary conditions in distance calculations.

## Kd estimation
- `KD_stimation.ipynb` uses `re.search` in its path-label helper but does not import `re` in the first cell.
- The occupancy logic should be checked carefully: the timer threshold is reached during a contact event, and the code's frame counting is not equivalent to retrospectively counting the full duration of every qualifying event.
- The final-frame correction can alter the bound/unbound frame sum.
- The reported `koff` is calculated from unbound-frame count divided by total scaled simulation time, not from an explicitly counted number of dissociation events.
- Validate the equations and assumptions before interpreting `kon`, `koff`, or `Kd` as physical kinetic/equilibrium constants.

## Residence time
- `total_bound_time` is incremented once per ligand copy per frame. Concurrently bound ligand copies can make the accumulated value exceed the trajectory time, so the printed aggregate bound/unbound fractions are not valid protein-level occupancy fractions in multi-ligand simulations.
- Events ongoing at the trajectory end are right-censored observations.
- Verify the physical basis and units of `aa_scaling`.

## General
- The notebooks contain hard-coded system paths, residue names, and parameter values.
- No end-to-end execution was possible because the input structures, trajectories, topology files, and index files were not supplied.
- Preserve original topology files and validate any generated topology with the relevant simulation software before use.
