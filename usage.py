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
    end = length
    to_find = [characters.index(i) for i in word]
    while index < end:
        char = data[index]
        if char > to_find[0]:
            return not_found()
        if char == to_find[0]:
            to_find.pop(0)
            offset = data[index + 1]
            if offset & 1 == 1:
                if offset & 2 == 2:
                    end = index + 5 + ((offset >> 2) | (data[index + 2] << 6) | (data[index + 3] << 14) | (data[index + 4] << 22))
                    index += 5
                else:
                    end = index + 4 + ((offset >> 2) | (data[index + 2] << 6) | (data[index + 3] << 14))
                    index += 4
            else:
                end = index + 3 + ((offset >> 1) | (data[index + 2] << 7))
                index += 3
            if len(to_find) == 0:
                while data[index] != 0: 
                    if BOOLEAN_MODE:
                        print("true")
                        return
                    print(f"\n{",".join([grammemes[data[index + 1 + i]] for i in range(data[index])])}")
                    for i in range(data[index]):
                        print(f"- {grammemes_names[data[index + 1 + i]]}")
                    index += data[index] + 1
                return
            while data[index] != 0: 
                index += data[index] + 1
            index += 1
            continue
        offset = data[index + 1]
        last = index
        if offset & 1 == 1:
            if offset & 2 == 2:
                index += 5 + ((offset >> 2) | (data[index + 2] << 6) | (data[index + 3] << 14) | (data[index + 4] << 22))
            else:
                index += 4 + ((offset >> 2) | (data[index + 2] << 6) | (data[index + 3] << 14))
        else:
            index += 3 + ((offset >> 1) | (data[index + 2] << 7))
    return not_found()

if ONLY_WORD is None:
    while True:
        find(input("\nEnter word: ").strip())
find(ONLY_WORD.strip())