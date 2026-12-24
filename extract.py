from sys import argv, exit

with open("characters.txt", "r", encoding="utf-8") as file:
    characters = file.read().strip()

with open("grammemes.txt", "r", encoding="utf-8") as file:
    grammemes = [line.strip() for line in file.readlines()]

PRINT = False

if "-h" in argv or "--help" in argv:
    print("extract.py [-h | --help] [-p | --print] [[-i | --input] INPUT_FILE] [[-o | --output] OUTPUT_FILE]")
    exit(0)

if "-p" in argv or "--print" in argv:
    PRINT = True

INPUT_FILE = None
OUTPUT_FILE = None


if "-i" in argv:
    ind = argv.index("-i")
    if len(argv) <= ind: 
        print("[INPUT_FILE] argument not found")
        exit(1)
    INPUT_FILE = argv[ind + 1]
elif "--input" in argv:
    ind = argv.index("--input")
    if len(argv) <= ind: 
        print("[INPUT_FILE] argument not found")
        exit(1)
    INPUT_FILE = argv[ind + 1]

if "-o" in argv:
    ind = argv.index("-o")
    if len(argv) <= ind: 
        print("[OUTPUT_FILE] argument not found")
        exit(1)
    OUTPUT_FILE = argv[ind + 1]
elif "--output" in argv:
    ind = argv.index("--output")
    if len(argv) <= ind: 
        print("[OUTPUT_FILE] argument not found")
        exit(1)
    OUTPUT_FILE = argv[ind + 1]

if INPUT_FILE is None:
    INPUT_FILE = input("Input File: ")

if OUTPUT_FILE is None and not PRINT:
    OUTPUT_FILE = "output.txt"

INPUT_FILE = INPUT_FILE.replace("\"", "").replace("'", "").strip()

OUTPUT = None
if not OUTPUT_FILE is None:
    OUTPUT = open(OUTPUT_FILE.replace("\"", "").replace("'", "").strip(), "w", encoding="utf-8")
    if PRINT:
        saved_print = print
        def print(line: str):
            saved_print(line)
            OUTPUT.write(line + "\n")
    else:
        def print(line: str):
            OUTPUT.write(line + "\n")

with open(INPUT_FILE, "rb") as file:
    word = ""
    pos = 0
    ends = []
    while True:
        char = file.read(1)
        if char == b"": break
        
        while len(ends) > 0 and ends[-1] <= pos + 1:
            ends.pop()
            word = word[:-1]

        offset = file.read(1)[0]
        if offset & 1 == 1:
            if offset & 2 == 2:
                offset = (offset >> 2) | (file.read(1)[0] << 6) | (file.read(1)[0] << 14) | (file.read(1)[0] << 22)
                pos += 5
                ends.append(pos + offset)
            else:
                offset = (offset >> 2) | (file.read(1)[0] << 6) | (file.read(1)[0] << 14)
                pos += 4
                ends.append(pos + offset)
        else:
            offset = (offset >> 1) | (file.read(1)[0] << 7)
            pos += 3
            ends.append(pos + offset)
        word += characters[char[0]]
        while True:
            size = file.read(1)[0]
            pos += size + 1
            if size == 0: 
                break
            flags = [grammemes[file.read(1)[0]] for i in range(size)]
            print(f"{word}\t{",".join(flags)}")
        