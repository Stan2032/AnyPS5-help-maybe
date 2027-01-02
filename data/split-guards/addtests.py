import sys,re
W=sys.argv[1]
p=W+'/core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp'; s=open(p).read()
a='''    expectFailure([&] { static_cast<void>(compileStore(0u)); }, "incompatible with the static runtime image interface", "guarded images: a store of the wrong dimension behind a taken branch was accepted");
}
'''
assert s.count(a)==1
new=a[:-2]+'''
    std::vector<std::uint32_t> featureCode(300u, 0xbec60380u);
    featureCode.insert(featureCode.end(), {0xf4080700u, 0xfa000050u, 0xf40c0200u, 0xfa000000u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xbf8c0000u, 0xbf06801cu, 0xbf850014u, 0xf4040080u, 0xfa000070u, 0xbf8c0000u, 0xf4080501u, 0xfa000000u, 0xbf06801du, 0xbf850006u, 0xf4040080u, 0xfa000068u, 0xbf8c0000u, 0xf40c0201u, 0xfa000000u, 0xbf820002u, 0x7d88001eu, 0xbf87000du, 0xf4040080u, 0xfa000060u, 0xbf8c0000u, 0xf40c0201u, 0xfa000000u, 0xbf8c0000u, 0x7e140280u, 0x7e160280u, 0xf09c0f08u, 0x00a2000au, 0xbf8c0000u, 0xe0700000u, 0x80060000u, 0xbf810000u});
    auto featureRequest = request;
    featureRequest.shader = {ShaderStage::Compute, 0x2a000u, featureCode, 0, {}};
    const auto featurePlan = GetResourcePlan(featureRequest);
    require(featurePlan->info.images.size() > 1u, "skipped sources: the image read was not copied onto the paths that reach it");
    const auto setPointer = [&](std::uint32_t word, const auto* target) {
        const auto address = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(target));
        srt[word] = static_cast<std::uint32_t>(address);
        srt[word + 1u] = static_cast<std::uint32_t>(address >> 32u);
    };
    const auto captureFeature = [&](std::uint32_t feature, const std::uint32_t* image, const std::uint32_t* featureSampler) {
        fill(valid, feature);
        setPointer(24u, image);
        setPointer(26u, image);
        setPointer(28u, featureSampler);
        AgcDriver::ShaderMemory memory({});
        return memory.Capture(featureRequest);
    };
    auto featureImage = valid;
    featureImage[3] = 0xfacu ^ 0x208u ^ (Type2D << 28u);
    const auto holds = [](const ResourceCapture& capture, const std::array<std::uint32_t, 8>& image) {
        return std::ranges::any_of(capture.snapshot.images, [&](const DescriptorValue& value) { return std::equal(image.begin(), image.end(), value.dwords.begin()); });
    };
    const auto skippedFeature = captureFeature(0u, featureImage.data(), nullptr);
    require(skippedFeature->snapshot.srtPoison.empty() && holds(*skippedFeature, valid), "skipped sources: a null sampler pointer behind a skipped branch was reported, or the default T# was not read");
    const auto takenFeature = captureFeature(1u, featureImage.data(), sampler.data());
    require(takenFeature->snapshot.srtPoison.empty() && holds(*takenFeature, featureImage), "skipped sources: the T# behind a taken branch was not read");
    const auto faultingFeature = captureFeature(1u, featureImage.data(), nullptr);
    require(std::ranges::any_of(faultingFeature->snapshot.srtPoison, [](const SrtReadPoison& entry) { return entry.address == 0u; }), "skipped sources: a null sampler pointer behind a taken branch was not recorded");
}
'''
s=s.replace(a,new)
open(p,'w').write(s)
p=W+'/core/libs/prx/libSceAgcDriver/tests/SrtFailedValues.cpp'; s=open(p).read()
s=s.replace('#include "IntermediateRepresentation/IrProgram.hpp"\n#include "Optimization/SrtWalker/SrtEvaluator.hpp"\n','#include "IntermediateRepresentation/IrProgram.hpp"\n#include "Optimization/SrtWalker/SrtDescriptorEvaluation.hpp"\n#include "Optimization/SrtWalker/SrtEvaluator.hpp"\n',1)
b='''}

int main() {
    try {
'''
assert s.count(b)==1
s=s.replace(b,'''void SkippedReadIsNotMissed() {
    for (const bool taken : {false, true}) {
        for (const bool recorded : {false, true}) {
            Plan program;
            auto& plan = program.plan;
            auto* read = program.Read(program.Read(program.Word(PointerAddress)));
            plan.srtReads = {{read, 0u}};
            plan.srtPlanComplete = true;
            plan.descriptorSources.resize(1);
            plan.descriptorSources[0].dwordCount = 1u;
            plan.descriptorSources[0].dwords[0] = recorded ? read : program.Read(program.Read(program.Word(PointerAddress + 4u)));
            plan.controlFlow.resize(3);
            plan.controlFlow[0].condition = program.Emit(IrOpcode::IEqual32, IrType::Bool, {program.Word(taken ? 1u : 0u), program.Word(1u)});
            plan.controlFlow[0].successors = {1u, 2u};
            plan.controlFlow[1].flatSlots = {0u};
            plan.controlFlow[1].successors = {2u};
            plan.controlFlow[2].sources = {0u};
            Guest guest;
            guest.mapped = false;
            auto runtime = RuntimeOf(guest);
            runtime.readSpecializationMemory = &ReadWord;
            const std::vector<std::uint32_t> sources {0u};
            std::vector<DescriptorValue> results;
            std::vector<std::uint32_t> flat;
            std::vector<std::uint8_t> active;
            std::vector<SrtReadPoison> poison;
            const bool evaluated = Detail::EvaluateRuntimeSourcesImpl(plan, sources, runtime, results, flat, true, {}, active, &poison);
            const auto which = std::string(taken ? "a taken" : "a skipped") + " block's read, " + (recorded ? "recorded" : "not recorded") + " by the descriptor's slot";
            Require(evaluated == recorded, which + ": " + (evaluated ? "the capture was accepted" : Detail::RuntimeSourceFailureReason()));
            if (!evaluated) {
                Require(Detail::RuntimeSourceFailureReason().ends_with("which no flat SRT slot records"), which + ": " + Detail::RuntimeSourceFailureReason());
                continue;
            }
            Require(results.size() == 1u && results[0].dwords[0] == 0u && flat.size() == 1u && flat[0] == 0u, which + ": the words are not zero");
            Require(poison == (taken ? std::vector<SrtReadPoison>{{0u, ReadPc, PointerWord & ~3u}} : std::vector<SrtReadPoison>{}), which + ": " + std::to_string(poison.size()) + " faults");
        }
    }
}

'''+b,1)
s=s.replace('        LaneMasksAreWalkedOnce();\n    } catch','        LaneMasksAreWalkedOnce();\n        SkippedReadIsNotMissed();\n    } catch',1)
open(p,'w').write(s)
