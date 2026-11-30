import struct, sys
data = open(sys.argv[1], "rb").read()
words = list(struct.unpack("<%dI" % (len(data) // 4), data))
targets = set(sys.argv[3].split(","))
names, at = {}, 5
while at < len(words):
    count, opcode = words[at] >> 16, words[at] & 0xffff
    if opcode == 5:
        raw = struct.pack("<%dI" % (count - 2), *words[at + 2:at + count])
        names[words[at + 1]] = raw.split(b"\0", 1)[0].decode()
    at += count
out, at, stubbed = words[:5], 5, []
void_types = set()
while at < len(words):
    count, opcode = words[at] >> 16, words[at] & 0xffff
    if opcode == 19:
        void_types.add(words[at + 1])
    if opcode == 54 and names.get(words[at + 2]) in targets and words[at + 1] in void_types:
        stubbed.append(names[words[at + 2]])
        out += words[at:at + count]
        at += count
        label = None
        while True:
            count, opcode = words[at] >> 16, words[at] & 0xffff
            if opcode == 55:
                out += words[at:at + count]
            elif opcode == 248 and label is None:
                label = words[at + 1]
                out += words[at:at + count]
            elif opcode == 56:
                out += [(1 << 16) | 253, (1 << 16) | 56]
                at += count
                break
            at += count
        continue
    out += words[at:at + count]
    at += count
open(sys.argv[2], "wb").write(struct.pack("<%dI" % len(out), *out))
print("stubbed", stubbed)
