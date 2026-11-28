import sys
import os
import re

COMP_TABLE = {
    "0":   "0101010", "1":   "0111111", "-1":  "0111010",
    "D":   "0001100", "A":   "0110000", "!D":  "0001101",
    "!A":  "0110001", "-D":  "0001111", "-A":  "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M":   "1110000", "!M":  "1110001", "-M":  "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101"
}

DEST_TABLE = {
    "":    "000", "M":   "001", "D":   "010", "MD":  "011",
    "A":   "100", "AM":  "101", "AD":  "110", "AMD": "111"
}

JUMP_TABLE = {
    "":    "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"
}

def get_default_symbols():
    symbols = {
        "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
        "SCREEN": 16384, "KBD": 24576
    }
    for i in range(16):
        symbols[f"R{i}"] = i
    return symbols

def is_valid_symbol(name):
    return bool(re.match(r'^[A-Za-z_.$:][A-Za-z0-9_.$:]*$', name))

def assemble(input_path):
    if not os.path.exists(input_path):
        print(f"Error: File '{input_path}' not found.")
        sys.exit(1)

    with open(input_path, 'r', encoding='utf-8') as f:
        raw_lines = f.readlines()

    symbols = get_default_symbols()
    cleaned_instructions = []
    rom_address = 0
    has_errors = False

    # Pass 1: Strip comments/whitespace, validate labels, and map ROM addresses
    for line_num, raw_line in enumerate(raw_lines, start=1):
        line = raw_line.split("//")[0].strip()
        if not line:
            continue

        if line.startswith("(") or line.endswith(")"):
            if not (line.startswith("(") and line.endswith(")")):
                print(f"Line {line_num}: invalid label syntax '{line}'")
                has_errors = True
                continue
            label_name = line[1:-1].strip()
            if not is_valid_symbol(label_name):
                print(f"Line {line_num}: invalid label name '{label_name}'")
                has_errors = True
                continue
            symbols[label_name] = rom_address
        else:
            cleaned_instructions.append((line_num, line))
            rom_address += 1

    # Pass 2: Translate A and C instructions into 16-bit binary
    next_ram_address = 16
    binary_output = []

    for line_num, inst in cleaned_instructions:
        if inst.startswith("@"):
            symbol = inst[1:]
            if not symbol:
                print(f"Line {line_num}: invalid A-instruction (missing address/symbol)")
                has_errors = True
                continue

            if symbol.isdigit():
                val = int(symbol)
                if val < 0 or val > 32767:
                    print(f"Line {line_num}: address out of bounds ({val})")
                    has_errors = True
                    continue
                binary_output.append(f"0{val:015b}")
            else:
                if not is_valid_symbol(symbol):
                    print(f"Line {line_num}: invalid symbol '{symbol}'")
                    has_errors = True
                    continue
                if symbol not in symbols:
                    symbols[symbol] = next_ram_address
                    next_ram_address += 1
                binary_output.append(f"0{symbols[symbol]:015b}")
        else:
            dest_part = ""
            jump_part = ""
            comp_part = inst

            if "=" in comp_part:
                parts = comp_part.split("=")
                if len(parts) != 2 or not parts[0].strip():
                    print(f"Line {line_num}: invalid assignment syntax '{inst}'")
                    has_errors = True
                    continue
                dest_part = parts[0].strip()
                comp_part = parts[1].strip()

            if ";" in comp_part:
                parts = comp_part.split(";")
                if len(parts) != 2 or not parts[1].strip():
                    print(f"Line {line_num}: invalid jump syntax '{inst}'")
                    has_errors = True
                    continue
                comp_part = parts[0].strip()
                jump_part = parts[1].strip()

            comp_part = comp_part.replace(" ", "")
            dest_part = dest_part.replace(" ", "")
            jump_part = jump_part.replace(" ", "")

            if dest_part not in DEST_TABLE or comp_part not in COMP_TABLE or jump_part not in JUMP_TABLE:
                print(f"Line {line_num}: invalid instruction '{inst}'")
                has_errors = True
                continue

            c_bits = COMP_TABLE[comp_part]
            d_bits = DEST_TABLE[dest_part]
            j_bits = JUMP_TABLE[jump_part]
            binary_output.append(f"111{c_bits}{d_bits}{j_bits}")

    if has_errors:
        print("Assembly aborted due to syntax errors.")
        sys.exit(1)

    output_path = os.path.splitext(input_path)[0] + ".hack"
    with open(output_path, 'w', encoding='utf-8') as f:
        for code in binary_output:
            f.write(code + "\n")

    print(f"Successfully assembled '{input_path}' -> '{output_path}' ({len(binary_output)} instructions).")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py <filename.asm>")
        sys.exit(1)
    assemble(sys.argv[1])
