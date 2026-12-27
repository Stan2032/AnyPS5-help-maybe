# the contract: the page-table header is checked in the entry function, never in a function the lookups call
p='core/libs/prx/libSceAgcDriver/tests/BdaContracts.cpp'; s=open(p).read()
a='''    AgcDriver::Graphics::Require(countOpArrayLength(MakeBdaTestShader(0x1000, 32)) == 1u, "every BDA lookup function validated the page-table header again");
'''
assert s.count(a)==1
b=a+'''    const auto checksHeaderInHelper = [](std::span<const std::uint32_t> module) {
        std::uint32_t entry = 0u;
        std::uint32_t function = 0u;
        for (std::size_t at = 5u; at < module.size(); at += module[at] >> 16u) {
            const auto opcode = module[at] & 0xffffu;
            if (opcode == spv::OpEntryPoint) entry = module[at + 2u];
            if (opcode == spv::OpFunction) function = module[at + 2u];
            if (opcode == spv::OpArrayLength && function != entry) return true;
        }
        return false;
    };
    AgcDriver::Graphics::Require(!checksHeaderInHelper(MakeBdaTestShader(0x1000, 32)) && !checksHeaderInHelper(MakeBdaStoreTestShader(0x1000, 7, 32, false)), "a function called by the BDA lookups checks the page-table header, so a driver that inlines it repeats the check at every lookup");
'''
open(p,'w').write(s.replace(a,b))
