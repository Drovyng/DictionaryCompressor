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
    childs_len = [999]
    while True:
        char = file.read(1)
        if char == b"": break
        word += characters[char[0]]
        while True:
            size = file.read(1)[0]
            if size == 0: 
                break
            flags = [grammemes[file.read(1)[0]] for i in range(size)]
            print(f"{word}\t{",".join(flags)}")
        childs_len[-1] -= 1
        childs = file.read(1)[0]
        if childs > 0:
            childs_len.append(childs)
        else:
            word = word[:-1]
            while childs_len[-1] == 0:
                childs_len.pop()
                word = word[:-1]