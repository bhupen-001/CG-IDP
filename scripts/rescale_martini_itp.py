import sys
import re
import argparse
import rlcompleter


## You can simulate the command line arguments here
#sys.argv = ['rescale_martini_itp.py',
#            '-i', 'path_to_martini_file.itp',
#            '-p', 'path_to_protein_file.itp',
#            '-l', '1.1',
#            '-np', '1',
#            '-o', 'output_file.itp']


def parse_arguments():
    """
    Parse command-line arguments and provide help for the script.
    """
    # Create the argument parser
    parser = argparse.ArgumentParser(
        description='This script rescales protein-water interactions in Martini force field topology files.'
    )

    # Define the command-line arguments
    parser.add_argument('-i', '--martini_input', type=str, required=True,
                        help='Path to the Martini topology file (.itp) containing the system interactions.')
    parser.add_argument('-p', '--protein_input', type=str, required=True,
                        help='Path to the protein topology file (.itp) containing protein bead information.')
    parser.add_argument('-l', '--lambda_factor', type=float, required=True,
                        help='Lambda scaling factor to rescale protein-water interactions (e.g., 1.1 or 0.9).')
    parser.add_argument('-np', '--num_proteins', type=int, default=1,
                        help='Number of proteins in the system (default: 1).')
    parser.add_argument('-o', '--output', type=str, required=True,
                        help='Path to the output topology file where rescaled interactions will be written.')

    # Parse the arguments
    args = parser.parse_args()
    
    return args

def extract_protein_beads(protein_file, num_proteins):
    """
    Extract protein beads from the protein topology file.
    """
    protein_beads = []
    protein_found = False

    with open(protein_file, 'r') as file:
        lines = file.readlines()

        for i, line in enumerate(lines):
            if '[ moleculetype ]' in line and 'Protein' in lines[i+1]:
                protein_start_line = i + 1
                protein_found = True
                break

        assert protein_found, 'Protein molecule not found in topology. Ensure it is named "Protein".'

        for i in range(protein_start_line, len(lines)):
            if '[ atoms ]' in lines[i]:
                beads_start_line = i + 1
                break

        # Extract protein beads
        for i in range(beads_start_line, len(lines)):
            protein_beads.append(lines[i].split()[1])  # Store bead names (second column)
            if '[' in lines[i + 1] or not lines[i + 1].strip():
                break

        # If multiple proteins, repeat extraction
        if num_proteins > 1:
            for protein in range(num_proteins - 1):
                for i in range(beads_start_line, len(lines)):
                    if '[ moleculetype ]' in lines[i]:
                        if 'Protein' in lines[i + 1]:
                            protein_start_line = i + 1
                            break
                for i in range(protein_start_line, len(lines)):
                    if '[ atoms ]' in lines[i]:
                        beads_start_line = i + 1
                        break
                for i in range(beads_start_line, len(lines)):
                    protein_beads.append(lines[i].split()[1])  # Append beads
                    if '[' in lines[i + 1] or not lines[i + 1].strip():
                        break

    return protein_beads

def modify_nonbonded_line(columns, fifth_col_value, scaling_factor):
    """
    Modify the fifth column (epsilon value) using the scaling factor.
    """
    new_value = fifth_col_value * scaling_factor
    return f"{columns[0]} {columns[1]} {columns[2]} {columns[3]} {new_value:.6f} ; Lambda={scaling_factor}, Original epsilon={columns[4]}"

def process_nonbonded_lines(martini_file, protein_beads, scaling_factor, output_file):
    """
    Process the nonbonded parameter lines and rescale interactions involving protein and water beads.
    """
    modified_lines_count = 0
    total_lines = 0  # Total number of lines processed

    unique_protein_beads = set(protein_beads)  # Get unique protein beads to reduce loop size

    with open(martini_file, 'r') as infile, open(output_file, 'w') as outfile:
        lines = infile.readlines()

        modification_active = False  # Initiate the variable outside the loop

        for line in lines:

            # Look for nonbonded interactions with water (W) and protein beads
            if '[ nonbond_params ]' in line:
                modification_active = True

            if modification_active:
                columns = line.split()
                if len(columns) >= 5:
                    # Check if the line contains water and protein beads
                    if ('W' in columns[0] and columns[1] in unique_protein_beads) or (columns[0] in unique_protein_beads and 'W' in columns[1]):

                        total_lines += 1
                        
                        try:
                            epsilon_value = float(columns[4])  # Original epsilon value
                            modified_line = modify_nonbonded_line(columns, epsilon_value, scaling_factor)
                            # Print the modified line for visual inspection
                            print(modified_line.strip())

                            outfile.write(modified_line + '\n')
                            modified_lines_count += 1
                        except ValueError:
                            print(f"Error converting {columns[4]} to float in line: {line}")
                            outfile.write(line)  # Write original if error occurs
                    else:
                        outfile.write(line)
                else:
                    outfile.write(line)
            else:
                outfile.write(line)

    return modified_lines_count, total_lines

def main():
    # Step 1: Parse arguments using argparse
    args = parse_arguments()

    # Step 2: Extract protein beads
    protein_beads = extract_protein_beads(args.protein_input, args.num_proteins)
    print(f"Total protein beads: {len(protein_beads)}")
    
    # Get unique protein beads and print them
    unique_protein_beads = set(protein_beads)
    print(f"Unique protein beads count: {len(unique_protein_beads)}")
    print(f"Unique protein beads: {unique_protein_beads}")

    # Step 3: Rescale interactions in martini topology
    modified_lines_count, total_lines = process_nonbonded_lines(args.martini_input, list(unique_protein_beads), args.lambda_factor, args.output)

    # Step 4: Print stats
    print(f"\nTotal lines found for modification: {total_lines}")
    print(f"Total modified lines: {modified_lines_count}")
    print(f"Modification completed and written to '{args.output}'.")

if __name__ == "__main__":
    main()

