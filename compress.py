from threading import Thread
from time import sleep
from sys import argv, exit

def resizable_number(num: int) -> bytes:
    if num > 1_073_741_823:
        raise ValueError("Number is too large!")
    if num > 4_194_303:
        return bytes([(num << 2) & 255 | 3, (num >> 6) & 255, (num >> 14) & 255, num >> 22])
    if num > 32_767:
        return bytes([(num << 2) & 255 | 1, (num >> 6) & 255, (num >> 14) & 255])
    return bytes([(num << 1) & 255, num >> 7])

FLAGS = list[int]
TREE = dict[str, FLAGS]

with open("characters.txt", "r", encoding="utf-8") as file:
    characters = file.read().strip()

with open("grammemes.txt", "r", encoding="utf-8") as file:
    grammemes = [line.strip() for line in file.readlines()]

PARSER_CHUNK_SIZE = 250_000

SILENT = False

if "-h" in argv or "--help" in argv:
    print("compress.py [-h | --help] [-s | --silent] [[-i | --input] INPUT_FILE] [[-o | --output] OUTPUT_FILE]")
    exit(0)

if "-s" in argv or "--silent" in argv:
    SILENT = True
    def print(*arg, **kvarg): pass

INPUT_FILE = None
OUTPUT_FILE = "output.cdict"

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
    INPUT_FILE = input("" if SILENT else "Input File: ")


INPUT_FILE = INPUT_FILE.replace("\"", "").replace("'", "").strip()
OUTPUT_FILE = OUTPUT_FILE.replace("\"", "").replace("'", "").strip()


with open(INPUT_FILE, "r", encoding="utf-8") as file:
    print("Loading...", end="", flush=True)
    lines = file.read().replace("\t", ",").split("\n")
print("\rLoaded.   ")


threads: list[Thread] = []
status: list[int] = []
trees: list[TREE] = []


print("Parsing...", end="", flush=True)

def parse(tree: TREE, line: str):
    parts = line.strip().replace(" ", ",").split(",")
    if len(parts) < 2 or len(parts[0]) < 2: return
    flags: FLAGS = []
    word = None
    for i in parts:
        if word is None: 
            for ch in i:
                if not ch in characters:
                    return
            word = i
            continue
        if i in grammemes:
            id = grammemes.index(i)
            flags.append(id)
            continue
        print(f"Grammeme \"{i}\" not found")
    if len(flags) < 2: return
    flags.insert(0, len(flags))
    if word in tree:
        if tree[word] is None:
            tree[word] = flags
            return
        tree[word] += flags
        return
    tree[word] = flags
    while word != "":
        word = word[:-1]
        if word in tree: 
            return
        tree[word] = None

def parser_thread(tree: TREE, lines: list[str], index: int, status: list[int]):
    i = 0
    cap = min(PARSER_CHUNK_SIZE, len(lines) - index * PARSER_CHUNK_SIZE)
    status[index*2 + 1] = cap
    while i < cap:
        parse(tree, lines[i + index * PARSER_CHUNK_SIZE])
        i += 1
        status[index*2] = i

for i in range(len(lines) // PARSER_CHUNK_SIZE + 1):
    trees.append({})
    status.append(0)
    status.append(1)
    thread = Thread(target=parser_thread, args=(trees[-1], lines, i, status))
    thread.start()
    threads.append(thread)
if not SILENT:
    while True:
        total = 0
        count = 0
        for i in range(0, len(status), 2):
            count += status[i]
            total += status[i+1]
        if count >= total:
            break
        print(f"\rParsing... ({count} / {total}) ({count * 100 // total}%)                               ", end="", flush=True)
        sleep(0.1)
for i in threads:
    i.join()
print("\rParsed.                                                                                 ")


print("Merging...", end="", flush=True)

def merge_trees(tree1: TREE, tree2: TREE):
    for i in tree2:
        if tree1.get(i) is None:
            tree1[i] = tree2[i]
            continue
        if not tree2[i] is None:
            tree1[i] += tree2[i]

merge_count = len(trees) & 1
merge_c = len(trees) - merge_count
while merge_c > 1:
    merge_c >>= 1
    merge_count += 1
merge_c = 0
print(f"\rMerging... (0 / {merge_count})                        ", end="", flush=True)
while len(trees) > 1:
    threads = []
    new_trees: list[TREE] = []
    for i in range(len(trees) // 2):
        t1, t2 = trees.pop(), trees.pop()
        new_trees.append(t1)

        thread = Thread(target=merge_trees, args=(t1, t2))
        thread.start()
        threads.append(thread)
        
    if len(trees) != 0: new_trees.append(trees[0])
    trees = new_trees
    for i in threads:
        i.join()
    merge_c += 1
    print(f"\rMerging... ({merge_c} / {merge_count})                        ", end="", flush=True)
print("\rMerged.                                                                        ")


tree = trees[0]
trees = []
print("Tree Size:", len(tree), flush=True)


print("Compressing...", end="", flush=True)
status = [0 for _ in characters]
results: list[bool | None | bytes] = [False for _ in characters]

def compress(word: str, character: int, index: int) -> bytes | None:
    if not word in tree: 
        return None
    status[index] += 1
    flags = tree[word]
    result = bytes([0] if flags is None else flags + [0])
    size = len(result)
    datas: list[bytes] = [bytes([character]), bytes(), result]
    for i in range(len(characters)):
        data = compress(word + characters[i], i, index)
        if not data is None:
            datas.append(data)
            size += len(data)
    datas[1] = resizable_number(size)
    return b"".join(datas) 

def compress_thread(index: int):
    results[index] = compress(characters[index], index, index)

threads = []
for i in range(len(characters)):
    thread = Thread(target=compress_thread,args=(i,))
    thread.start()
    threads.append(thread)
if not SILENT:
    while True:
        flag = True
        count = 0
        for i in range(len(characters)):
            if results[i] == False:
                flag = False
            count += status[i]
        if flag: 
            break
        print(f"\rCompressing... ({count})", end="", flush=True)
        sleep(0.1)
for i in threads:
    i.join()
print("\rCompressed.                                       ")

print(f"Writing output...", end="", flush=True)
size = 0
with open(OUTPUT_FILE, "wb") as file:
    for res in results:
        if res is None: continue
        file.write(res)
        size += len(res)
print(f"\rDone. | Output File Size: {size >> 20}MB {size >> 10 & 1023}KB {size & 1023}B")