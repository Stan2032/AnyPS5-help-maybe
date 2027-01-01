#define main model_main
#include "model.cpp"
#undef main
#include <chrono>
// cost: large random mask programs; time of each LanesImply call
int main(int argc, char** argv) {
    setenv("MODEL_MASKS", "1", 1);
    const int seeds = argc > 1 ? std::atoi(argv[1]) : 50; const int count = argc > 2 ? std::atoi(argv[2]) : 30; const int per = argc > 3 ? std::atoi(argv[3]) : 30; const int span = argc > 4 ? std::atoi(argv[4]) : 3;
    std::vector<double> times; std::size_t yes = 0; double worst = 0; int worstSeed = 0;
    for (int seed = 1; seed <= seeds; ++seed) {
        Model model(static_cast<std::uint32_t>(seed), 1);
        model.wave = 32u; model.program.SetWaveSize(32u);
        model.before.resize(count); model.after.resize(count); model.phis.resize(count); model.code.resize(count);
        for (int index = 0; index < count; ++index) model.blocks.push_back(&model.program.CreateBlock());
        const auto edge = [&](int from, int to) { for (const int known : model.before[to]) if (known == from) return; model.before[to].push_back(from); model.after[from].push_back(to); };
        for (int index = 1; index < count; ++index) edge(index - 1, index);
        for (int index = 1; index < count; ++index) if (model.Pick(3u) == 0u) { const int back = std::max(1, index - 1 - static_cast<int>(model.Pick(static_cast<std::uint32_t>(span)))); edge(index, back); }
        for (int to = 0; to < count; ++to) for (const int from : model.before[to]) { model.blocks[to]->AddPredecessor(model.blocks[from]); model.blocks[from]->AddSuccessor(model.blocks[to]); }
        model.dominators.assign(count, 0u);
        struct Chain { };
        // a chain with back edges only: every earlier block dominates
        std::vector<IrValue*> masks, wordsLocal;
        model.lane = &model.program.CreateValue(IrOpcode::LaneId, IrType::U32); model.blocks[0]->AppendInstruction(model.lane); model.slot.emplace(model.lane, 0u);
        const auto recent = [&]() -> IrValue* { return masks.empty() ? &model.Flag(true) : masks[masks.size() - 1u - model.Pick(std::min<std::uint32_t>(static_cast<std::uint32_t>(masks.size()), 12u))]; };
        for (int block = 0; block < count; ++block) {
            for (int phi = 0; phi < (model.before[block].size() > 1u ? 6 : 0); ++phi) { auto& value = model.program.CreateValue(IrOpcode::Phi, IrType::Bool); model.blocks[block]->AppendInstruction(&value); model.phis[block].push_back(&value); masks.push_back(&value); }
            for (int step = 0; step < per; ++step) {
                IrValue* made = nullptr;
                switch (model.Pick(5u)) {
                    case 0: { auto& word = model.Emit(block, IrOpcode::UndefU32, {}, model.serial++); made = &model.Emit(block, IrOpcode::INotEqual32, {&word, &model.Constant(0u)}); break; }
                    case 1: made = &model.Emit(block, IrOpcode::LogicalAnd, {recent(), recent()}); break;
                    case 2: made = &model.Emit(block, IrOpcode::LogicalOr, {recent(), recent()}); break;
                    case 3: made = &model.Emit(block, IrOpcode::LogicalXor, {recent(), recent()}); break;
                    default: made = &model.Emit(block, IrOpcode::SelectU1, {recent(), recent(), recent()}); break;
                }
                masks.push_back(made);
            }
            model.after[block].size();
        }
        std::map<const IrValue*, int> home; for (int block = 0; block < count; ++block) { for (IrValue* v : model.phis[block]) home[v] = block; for (IrValue* v : model.code[block]) home[v] = block; }
        for (int block = 0; block < count; ++block) for (IrValue* phi : model.phis[block]) for (const int from : model.before[block]) { IrValue* pick = nullptr; for (int tries = 0; tries < 200 && pick == nullptr; ++tries) { IrValue* candidate = masks[model.Pick(static_cast<std::uint32_t>(masks.size()))]; if (home[candidate] <= from && home[candidate] + 3 >= from) pick = candidate; } phi->AddPhiOperand(model.blocks[from], pick != nullptr ? pick : &model.Flag(true)); }
        for (int query = 0; query < 20; ++query) {
            const IrValue* left = masks[masks.size() - 1u - model.Pick(30u)]; const IrValue* right = masks[masks.size() - 1u - model.Pick(30u)];
            const auto start = std::chrono::steady_clock::now();
            yes += LanesImply(model.program, *model.blocks[count - 1], *left, *right);
            const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count();
            times.push_back(ms); if (ms > worst) { worst = ms; worstSeed = seed; }
        }
    }
    std::ranges::sort(times);
    std::printf("blocks %d ops %d loops-span %d: calls %zu yes %zu median %.3f ms p90 %.3f ms p99 %.1f ms worst %.1f ms (seed %d)\n", count, per, span, times.size(), yes, times[times.size() / 2], times[times.size() * 9 / 10], times[times.size() * 99 / 100], worst, worstSeed);
}
