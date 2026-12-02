import sys
p = sys.argv[1]
s = open(p).read()
if "--bench-table-stores" in s:
    print("already applied"); sys.exit(0)
fn = r'''
int benchTableStores(std::uint32_t count, bool distinct) {
    using namespace ShaderRecompiler;
    static TableTexture texture;
    alignas(4096) static TableGuest guest;
    std::fill(guest.heap.begin(), guest.heap.end(), std::array<std::uint32_t, 8>{});
    guest.heap[0] = TableT(texture.bytes.data(), TableFormat32UInt, TableType2D);
    guest.heap[1] = TableT(texture.bytes.data(), TableFormat8888UNorm, TableType2D);
    FillTableSrt(guest, guest.heap.data(), 32u, 4u);
    const auto userData = TableUserData(guest);
    std::vector<std::uint32_t> code{0xf4080100u, 0xfa000000u, 0xf4080700u, 0xfa000030u, 0x7e200500u, 0x8f108510u, 0xf42c0502u, 0x20000000u};
    for (std::uint32_t index = 0; index < count; ++index) {
        const std::uint32_t vdata = distinct ? 2u + 4u * (index % 8u) : 2u;
        code.push_back(0xf0200f08u);
        code.push_back(0x00050000u | (vdata << 8u));
    }
    code.push_back(0xbf810000u);
    const auto start = std::chrono::steady_clock::now();
    const auto compiled = CompileTable(TableRequest(code, userData));
    const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count();
    const auto* table = TableBinding(*compiled.result, DescriptorRole::ImageStorageTable);
    if (const char* out = std::getenv("APS5_BENCH_SPV"); out != nullptr) {
        std::ofstream file(out, std::ios::binary);
        file.write(reinterpret_cast<const char*>(compiled.result->spirv.data()), static_cast<std::streamsize>(compiled.result->spirv.size() * 4u));
    }
    std::cout << "stores=" << count << " distinct=" << distinct << " spirv_words=" << compiled.result->spirv.size() << " recompile_ms=" << ms << " storage_table=" << (table != nullptr ? table->count : 0u) << "\n";
    return 0;
}

int main(int argc, char** argv) {'''
assert s.count("\nint main(int argc, char** argv) {") == 1
s = s.replace("\nint main(int argc, char** argv) {", fn, 1)
hook = '''        using namespace ShaderRecompiler;
        if (argc == 4 && std::string_view(argv[1]) == "--bench-table-stores") return benchTableStores(static_cast<std::uint32_t>(std::stoul(argv[2])), std::string_view(argv[3]) == "1");
'''
anchor = "        using namespace ShaderRecompiler;\n        if (argc == 2 && std::string_view(argv[1]) == \"--table-keep\") {"
assert s.count(anchor) == 1
s = s.replace(anchor, hook + anchor[len("        using namespace ShaderRecompiler;\n"):], 1)
for header in ("<chrono>", "<fstream>", "<cstdlib>"):
    if "#include " + header not in s:
        s = "#include " + header + "\n" + s
open(p, "w").write(s)
print("applied")
