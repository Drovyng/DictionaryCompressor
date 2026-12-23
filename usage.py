from sys import argv, exit

with open("characters.txt", "r", encoding="utf-8") as file:
    characters = file.read().strip()

with open("grammemes.txt", "r", encoding="utf-8") as file:
    grammemes = [line.strip() for line in file.readlines()]

with open("grammemes_names.txt", "r", encoding="utf-8") as file:
    grammemes_names = [line.strip() for line in file.readlines()]
    
INPUT_FILE = None
BOOLEAN_MODE = "-b" in argv or "--boolean" in argv

if "-h" in argv or "--help" in argv:
    print("usage.py [-h | --help] [[-i | --input] INPUT_FILE] [[-w | --word WORD]] [-b | --boolean]")
    exit(0)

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

ONLY_WORD = None

if "-w" in argv:
    ind = argv.index("-w")
    if len(argv) <= ind: 
        print("[WORD] argument not found")
        exit(1)
    ONLY_WORD = argv[ind + 1]
elif "--word" in argv:
    ind = argv.index("--word")
    if len(argv) <= ind: 
        print("[WORD] argument not found")
        exit(1)
    ONLY_WORD = argv[ind + 1]

if INPUT_FILE is None:
    INPUT_FILE = input("Input File: ")

INPUT_FILE = INPUT_FILE.replace("\"", "").replace("'", "").strip()
with open(INPUT_FILE, "rb") as file:
    data = file.read()
length = len(data)

def not_found():
    if BOOLEAN_MODE: 
        print("false")
        return
    print("Word not found")

def find(word: str):
    for i in word:
        if not i in characters:
            if BOOLEAN_MODE:
                print("false")
                return
            print(f"Character '{i}' not found")
            return
    index: int = 0
    char_find = [characters.index(i) for i in word]
    to_skip = 0
    while index < length:
        if to_skip == 0:
            char = data[index]
            if char > char_find[0]: return not_found()
            if char == char_find[0]:
                char_find.pop(0)
                if len(char_find) == 0:
                    while data[index + 1] != 0: 
                        if BOOLEAN_MODE:
                            print("true")
                            return
                        print(f"Found: {",".join([grammemes[data[index + 2 + i]] for i in range(data[index + 1])])}")
                        for i in range(data[index + 1]):
                            print(f"- {grammemes_names[data[index + 2 + i]]}")
                        index += data[index + 1] + 1
                    return
                continue
        while data[index + 1] != 0: 
            index += data[index + 1] + 1
        to_skip += data[index + 2]
        index += 3
    return not_found()

if ONLY_WORD is None:
    while True:
        find(input("\nEnter word: ").strip())
find(ONLY_WORD.strip())