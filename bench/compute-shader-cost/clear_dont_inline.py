import struct, sys
data = open(sys.argv[1], "rb").read()
words = list(struct.unpack("<%dI" % (len(data) // 4), data))
at, cleared = 5, 0
while at < len(words):
    count, opcode = words[at] >> 16, words[at] & 0xffff
    if opcode == 54 and words[at + 3] & 2:
        words[at + 3] &= ~2
        cleared += 1
    at += count
open(sys.argv[2], "wb").write(struct.pack("<%dI" % len(words), *words))
print("cleared DontInline on", cleared, "functions")
