import sys,os
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path[:0]=[S+'/wl']
import webfuzz as w
from gen import assemble
HEAD=['s_load_dword s16, s[0:1], 0x50','s_load_dwordx8 s[8:15], s[0:1], 0x0','s_load_dwordx4 s[20:23], s[0:1], 0x20','s_load_dwordx4 s[24:27], s[0:1], 0x40','s_waitcnt 0']
END=['v_mov_b32_e32 v10, 0x3fc00000','v_mov_b32_e32 v11, 0','image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_endpgm']
k=0
def prog(*loads):
    global k; L=list(HEAD)
    for bit,l in enumerate(loads): k+=1; L+=['s_bitcmp1_b32 s16, %d'%bit,'s_cbranch_scc0 Lx%d'%k,l,'s_waitcnt 0','Lx%d:'%k]
    return L+END
T=lambda s:'s_load_dwordx8 s[8:15], s[0:1], s%d'%s
Q=lambda s:'s_load_dwordx4 s[20:23], s[0:1], s%d'%s
P={'RegisterSameCode':prog(T(2),T(2)),'RegisterTwoCode':prog(T(2),T(3)),'RegisterSamplerCode':prog(Q(3),Q(3))}
codes=assemble([(32,p) for p in P.values()]); out=''; pcs=set()
for n,c in zip(P,codes):
    ws=[int(x) for x in c]; out+='alignas(256) constexpr std::array<std::uint32_t, %d> %s{\n'%(len(ws),n)+''.join('    '+', '.join('0x%08xu'%x for x in ws[i:i+8])+',\n' for i in range(0,len(ws),8))+'};\n\n'
    pcs|={4*i for i,x in enumerate(ws) if x>>16==0xf09c}; print(n,len(ws),[hex(p) for p in pcs])
assert len(pcs)==1; pc=pcs.pop()
p=S+'/ts/core/libs/prx/libSceAgcDriver/tests/execution/DescriptorWebFaults.cpp'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r("alignas(256) constexpr std::array<std::uint32_t, 24> WebCode{",out+"alignas(256) constexpr std::array<std::uint32_t, 24> WebCode{")
r("alignas(256) std::array<std::uint32_t, 4> Output{};\n","alignas(256) std::array<std::uint8_t, 256> RegisterTexture{};\nalignas(256) std::array<std::uint32_t, 4> Output{};\n")
r("constexpr std::uint32_t SecondTexel = 0x80u;\n","constexpr std::uint32_t SecondTexel = 0x80u;\nconstexpr std::uint32_t RegisterTexel = 0x40u;\nconstexpr std::uint32_t BorderTexel = 0u;\n")
r("void RunTests(AgcDriver::VulkanDevice& device) {\n","""Outcome RunRegisterLoads(AgcDriver::VulkanDevice& device, std::span<const std::uint32_t> code, std::uint32_t second, std::uint32_t selector, std::uint32_t otherDword) {
    constexpr std::uint32_t SecondDword = 24;
    constexpr std::uint32_t SamplerDword = 40;
    constexpr std::array<std::uint32_t, 4> BorderSampler{0x1b6u, 0u, 0u, 0u};
    Root = {};
    FillWeb(0u, second, selector);
    RegisterTexture.fill(static_cast<std::uint8_t>(RegisterTexel));
    const auto third = ImageDescriptor(RegisterTexture, Format8888UNorm);
    std::copy(third.begin(), third.end(), Root.begin() + ThirdDword);
    std::copy(BorderSampler.begin(), BorderSampler.end(), Root.begin() + SamplerDword);
    const auto root = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(Root.data()));
    const std::array<std::uint32_t, 4> userData{static_cast<std::uint32_t>(root), static_cast<std::uint32_t>(root >> 32u), SecondDword * 4u, otherDword * 4u};
    const ShaderRecompiler::ShaderComputeStageInfo compute{{Lanes, 1, 1}, 0u, {false, false, false}, false, 1};
    ShaderRecompiler::RecompileRequest request{
        {ShaderStage::Compute, reinterpret_cast<std::uintptr_t>(code.data()), code, 0, {}},
        {32, 0, userData, compute, std::nullopt, std::nullopt, {}},
        device.Target(),
        {0, 0, 0, 128}
    };
    AgcDriver::ShaderMemory memory({});
    const auto capture = memory.Capture(request);
    const auto regions = memory.Regions();
    request.context.memory = regions;
    const auto result = ShaderRecompiler::Recompile(request, *capture);
    Outcome outcome;
    StderrCapture log;
    try {
        device.Dispatch(*result, 1, 1, 1, {}, reinterpret_cast<std::uintptr_t>(code.data()));
        device.WaitIdle();
    } catch (...) {
        static_cast<void>(log.Finish());
        throw;
    }
    outcome.log = log.Finish();
    outcome.word = Output[0];
    return outcome;
}

void RunRegisterTests(AgcDriver::VulkanDevice& device) {
    constexpr std::uint32_t SamplePc = SAMPLEPCu;
    constexpr std::uint32_t Selectors = 4;
    struct Case {
        const char* name;
        std::span<const std::uint32_t> code;
        std::uint32_t otherDword;
        std::array<std::uint32_t, Selectors> texels;
    };
    const std::array<Case, 3> cases{{
        {"one T# on two branches", RegisterSameCode, ThirdDword, {FirstTexel, SecondTexel, SecondTexel, SecondTexel}},
        {"two T#s on two branches", RegisterTwoCode, ThirdDword, {FirstTexel, SecondTexel, RegisterTexel, RegisterTexel}},
        {"one S# on two branches", RegisterSamplerCode, SamplerDword, {FirstTexel, BorderTexel, BorderTexel, BorderTexel}},
    }};
    for (const auto& test : cases) {
        for (std::uint32_t selector = 0; selector < Selectors; selector++) {
            const auto outcome = RunRegisterLoads(device, test.code, Format8888UNorm, selector, test.otherDword);
            Require(Clean(outcome.log) && Reads(outcome.word, test.texels[selector]), "descriptor web faults: " + std::string(test.name) + " at a register offset faulted or read another descriptor, branches " + std::to_string(selector) + ":\\n" + outcome.log);
        }
    }
    const auto skipped = RunRegisterLoads(device, RegisterTwoCode, UndefinedFormat, 2u, ThirdDword);
    Require(Clean(skipped.log) && Reads(skipped.word, RegisterTexel), "descriptor web faults: an undefined T# at a register offset changed the read on another branch:\\n" + skipped.log);
    const auto taken = RunRegisterLoads(device, RegisterTwoCode, UndefinedFormat, 1u, ThirdDword);
    Require(Faulted(taken.log, SamplePc), "descriptor web faults: an undefined T# at a register offset did not fault at the read:\\n" + taken.log);
}

void RunTests(AgcDriver::VulkanDevice& device) {
""".replace('SAMPLEPC',hex(pc)))
r("        RunTests(*device);\n","        RunTests(*device);\n        RunRegisterTests(*device);\n")
r("constexpr std::uint32_t Type2D = 9;\n","constexpr std::uint32_t Type2D = 9;\nconstexpr std::uint32_t ThirdDword = 32;\nconstexpr std::uint32_t SamplerDword = 40;\n")
r("    constexpr std::uint32_t SamplerDword = 40;\n    constexpr std::array","    constexpr std::array")
if '#include <span>' not in s: print('no span include')
open(p,'w').write(s)
