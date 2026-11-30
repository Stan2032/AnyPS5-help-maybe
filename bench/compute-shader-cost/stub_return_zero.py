import struct, sys
data = open(sys.argv[1], "rb").read()
words = list(struct.unpack("<%dI" % (len(data) // 4), data))
targets = set(sys.argv[3].split(","))
names, types, consts, at = {}, {}, {}, 5
while at < len(words):
    count, opcode = words[at] >> 16, words[at] & 0xffff
    if opcode == 5:
        names[words[at + 1]] = struct.pack("<%dI" % (count - 2), *words[at + 2:at + count]).split(b"\0", 1)[0].decode()
    if opcode == 21:
        types[words[at + 1]] = ("int", words[at + 2])
    if opcode == 43 and count == 5 and words[at + 3] == 0 and words[at + 4] == 0:
        consts[words[at + 1]] = words[at + 2]
    at += count
out, at, stubbed = words[:5], 5, []
while at < len(words):
    count, opcode = words[at] >> 16, words[at] & 0xffff
    if opcode == 54 and names.get(words[at + 2]) in targets and types.get(words[at + 1]) == ("int", 64):
        zero = consts.get(words[at + 1])
        assert zero is not None, "no 64-bit zero constant"
        stubbed.append(names[words[at + 2]])
        out += words[at:at + count]; at += count
        label = None
        while True:
            count, opcode = words[at] >> 16, words[at] & 0xffff
            if opcode == 55: out += words[at:at + count]
            elif opcode == 248 and label is None:
                label = words[at + 1]; out += words[at:at + count]
            elif opcode == 56:
                out += [(2 << 16) | 254, zero, (1 << 16) | 56]; at += count; break
            at += count
        continue
    out += words[at:at + count]; at += count
open(sys.argv[2], "wb").write(struct.pack("<%dI" % len(out), *out))
print("stubbed", stubbed)
