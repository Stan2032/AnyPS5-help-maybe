// Private model check of LanesImply: random programs, every lane simulated along random paths.
#include "Optimization/LaneImplication.hpp"
#include <array>
#include <bit>
#include <cstdio>
#include <cstdlib>
#include <iterator>
#include <map>
#include <random>
#include <string>
#include <vector>
using namespace ShaderRecompiler;

namespace {
using Bits = std::uint64_t;
using Words = std::array<std::uint32_t, 64>;
struct Cell { Bits bits = 0; Words words{}; std::array<Words, 2> pair{}; };
struct Item { IrValue* value; int block; };

struct Model {
    std::mt19937 random;
    std::uint32_t wave;
    IrProgram program;
    std::vector<IrBlock*> blocks;
    std::vector<std::vector<int>> before, after;
    std::vector<std::uint32_t> dominators;
    std::vector<std::vector<IrValue*>> phis, code;
    std::vector<Item> bools, words, ballots;
    std::map<const IrValue*, std::size_t> slot;
    std::vector<Cell> cells;
    IrValue* lane = nullptr;
    std::uint64_t serial = 1;
    bool masksOnly = std::getenv("MODEL_MASKS") != nullptr;
    int shape;

    explicit Model(std::uint32_t seed, int shape) : random(seed), shape(shape) {}
    std::uint32_t Pick(std::uint32_t count) { return std::uniform_int_distribution<std::uint32_t>(0, count - 1u)(random); }

    IrValue& Constant(std::uint32_t number) { auto& value = program.CreateValue(IrOpcode::Void, IrType::U32); value.SetImmediateU32(number); return value; }
    IrValue& Flag(bool set) { auto& value = program.CreateValue(IrOpcode::Void, IrType::Bool); value.SetImmediateBool(set); return value; }
    IrValue& Emit(int block, IrOpcode opcode, std::initializer_list<IrValue*> arguments, std::uint64_t flags = 0) {
        auto& value = program.CreateValue(opcode, IrOpcodeType(opcode));
        value.SetFlags(flags);
        for (IrValue* argument : arguments) value.AddArgument(argument);
        blocks[block]->AppendInstruction(&value);
        code[block].push_back(&value);
        slot.emplace(&value, slot.size());
        if (value.Type() == IrType::Bool) bools.push_back({&value, block});
        if (value.Type() == IrType::U32 && opcode != IrOpcode::LaneId) words.push_back({&value, block});
        if (opcode == IrOpcode::Ballot) ballots.push_back({&value, block});
        return value;
    }
    bool Dominates(int left, int right) const { return (dominators[right] >> left & 1u) != 0u; }
    IrValue* Any(const std::vector<Item>& from, int block) {
        std::vector<IrValue*> usable;
        for (const Item& item : from) if (item.block == block || Dominates(item.block, block)) usable.push_back(item.value);
        if (usable.empty()) return nullptr;
        const std::uint32_t recent = std::min<std::uint32_t>(static_cast<std::uint32_t>(usable.size()), 5u);
        return Pick(3u) != 0u ? usable[usable.size() - 1u - Pick(recent)] : usable[Pick(static_cast<std::uint32_t>(usable.size()))];
    }
    IrValue* Bool(int block) { if (Pick(12u) == 0u) return &Flag(Pick(2u) != 0u); IrValue* value = Any(bools, block); return value != nullptr ? value : &Flag(Pick(2u) != 0u); }
    IrValue* Word(int block) {
        const auto roll = Pick(10u);
        if (roll == 0u) return &Constant(0u);
        if (roll == 1u) return &Constant(0xffffffffu);
        if (roll == 2u) return &Constant(Pick(4u));
        IrValue* value = Any(words, block);
        return value != nullptr ? value : &Constant(0u);
    }
    IrValue* OwnBit(int block, IrValue* word) {
        const auto odd = Pick(14u);
        auto& bit = Emit(block, IrOpcode::BitwiseAnd32, {odd == 0u ? Word(block) : lane, &Constant(odd == 1u ? 15u : 31u)}); words.pop_back();
        auto& shifted = Emit(block, IrOpcode::ShiftRightLogical32, {word, &bit}); words.pop_back();
        auto& one = Emit(block, IrOpcode::BitwiseAnd32, {&shifted, &Constant(odd == 2u ? 3u : 1u)}); words.pop_back();
        return &Emit(block, odd == 3u ? IrOpcode::IEqual32 : IrOpcode::INotEqual32, {&one, &Constant(odd == 4u ? 1u : 0u)});
    }
    void Masks(int block) {
        switch (Pick(14u)) {
            case 0: case 1: case 2: { auto& word = Emit(block, IrOpcode::UndefU32, {}, serial++); words.pop_back(); Emit(block, IrOpcode::INotEqual32, {&word, &Constant(0u)}); break; }
            case 3: Emit(block, IrOpcode::LogicalNot, {Bool(block)}); break;
            case 4: case 5: Emit(block, IrOpcode::LogicalAnd, {Bool(block), Bool(block)}); break;
            case 6: Emit(block, IrOpcode::LogicalOr, {Bool(block), Bool(block)}); break;
            case 7: Emit(block, IrOpcode::LogicalXor, {Bool(block), Bool(block)}); break;
            case 8: Emit(block, IrOpcode::SelectU1, {Bool(block), Bool(block), Bool(block)}); break;
            case 9: case 10: case 11: {
                auto& ballot = Emit(block, IrOpcode::Ballot, {Bool(block)});
                IrValue* word = &Emit(block, IrOpcode::CompositeExtractU32x4, {&ballot, &Constant(0u)});
                if (wave == 64u) {
                    words.pop_back();
                    auto& high = Emit(block, IrOpcode::CompositeExtractU32x4, {&ballot, &Constant(1u)}); words.pop_back();
                    auto& first = Emit(block, IrOpcode::ULessThan32, {lane, &Constant(32u)}); bools.pop_back();
                    word = &Emit(block, IrOpcode::SelectU32, {&first, word, &high});
                }
                break;
            }
            case 12: {
                IrValue* left = MaskWord(block); IrValue* right = MaskWord(block);
                const auto roll = Pick(5u);
                if (roll == 0u) Emit(block, IrOpcode::BitwiseNot32, {left});
                else if (roll == 1u) Emit(block, IrOpcode::SelectU32, {Bool(block), left, right});
                else Emit(block, roll == 2u ? IrOpcode::BitwiseAnd32 : roll == 3u ? IrOpcode::BitwiseOr32 : IrOpcode::BitwiseXor32, {left, right});
                break;
            }
            default: {
                auto& bit = Emit(block, IrOpcode::BitwiseAnd32, {lane, &Constant(31u)}); words.pop_back();
                auto& shifted = Emit(block, IrOpcode::ShiftRightLogical32, {MaskWord(block), &bit}); words.pop_back();
                auto& one = Emit(block, IrOpcode::BitwiseAnd32, {&shifted, &Constant(1u)}); words.pop_back();
                Emit(block, IrOpcode::INotEqual32, {&one, &Constant(0u)});
            }
        }
    }
    IrValue* MaskWord(int block) {
        const auto roll = Pick(8u);
        IrValue* value = roll < 2u ? nullptr : Any(words, block);
        return value != nullptr ? value : &Constant(roll == 0u ? 0xffffffffu : 0u);
    }
    void Random(int block) {
        if (masksOnly) return Masks(block);
        switch (Pick(19u)) {
            case 0: case 1: Emit(block, IrOpcode::UndefU32, {}, serial++); break;
            case 2: Emit(block, IrOpcode::LogicalNot, {Bool(block)}); break;
            case 3: case 4: Emit(block, IrOpcode::LogicalAnd, {Bool(block), Bool(block)}); break;
            case 5: Emit(block, IrOpcode::LogicalOr, {Bool(block), Bool(block)}); break;
            case 6: Emit(block, IrOpcode::LogicalXor, {Bool(block), Bool(block)}); break;
            case 7: Emit(block, IrOpcode::SelectU1, {Bool(block), Bool(block), Bool(block)}); break;
            case 8: case 9: {
                auto& ballot = Emit(block, IrOpcode::Ballot, {Bool(block)});
                if (wave == 32u || Pick(4u) == 0u) { Emit(block, IrOpcode::CompositeExtractU32x4, {&ballot, &Constant(Pick(6u) == 0u ? 1u : wave == 64u ? Pick(2u) : 0u)}); break; }
                auto& low = Emit(block, IrOpcode::CompositeExtractU32x4, {&ballot, &Constant(0u)});
                auto& high = Emit(block, IrOpcode::CompositeExtractU32x4, {&ballot, &Constant(1u)});
                auto& first = Emit(block, IrOpcode::ULessThan32, {lane, &Constant(Pick(8u) == 0u ? 16u : 32u)});
                OwnBit(block, &Emit(block, IrOpcode::SelectU32, {&first, &low, &high}));
                break;
            }
            case 10: case 11: OwnBit(block, Word(block)); break;
            case 12: Emit(block, Pick(2u) ? IrOpcode::IEqual32 : IrOpcode::INotEqual32, {Word(block), Word(block)}); break;
            case 13: Emit(block, IrOpcode::BitwiseAnd32, {Word(block), Word(block)}); break;
            case 14: Emit(block, IrOpcode::BitwiseOr32, {Word(block), Word(block)}); break;
            case 15: Emit(block, IrOpcode::BitwiseXor32, {Word(block), Word(block)}); break;
            case 16: Emit(block, IrOpcode::BitwiseNot32, {Word(block)}); break;
            case 17: Emit(block, IrOpcode::SelectU32, {Bool(block), Word(block), Word(block)}); break;
            default: Emit(block, IrOpcode::ReadFirstLane, {Word(block), Bool(block)}); break;
        }
    }
    void Build() {
        wave = Pick(2u) ? 32u : 64u;
        program.SetWaveSize(wave);
        const int count = shape == 0 ? 1 + static_cast<int>(Pick(3u)) : 2 + static_cast<int>(Pick(6u));
        before.resize(count); after.resize(count); phis.resize(count); code.resize(count);
        for (int index = 0; index < count; ++index) blocks.push_back(&program.CreateBlock());
        const std::vector<IrBlock*> stored = blocks;
        if (count > 2 && Pick(2u)) std::shuffle(std::next(blocks.begin()), blocks.end(), random);
        program.SetEntryBlock(*blocks[0]);
        const auto edge = [&](int from, int to) {
            for (const int known : before[to]) if (known == from) return;
            before[to].push_back(from); after[from].push_back(to);
        };
        for (int index = 1; index < count; ++index) edge(static_cast<int>(Pick(static_cast<std::uint32_t>(index))), index);
        for (int extra = static_cast<int>(Pick(static_cast<std::uint32_t>(count) + 1u)); extra > 0 && count > 1; --extra) edge(static_cast<int>(Pick(count)), 1 + static_cast<int>(Pick(count - 1)));
        for (int to = 0; to < count; ++to) for (const int from : before[to]) { blocks[to]->AddPredecessor(blocks[from]); blocks[from]->AddSuccessor(blocks[to]); }
        const std::uint32_t all = (1u << count) - 1u;
        dominators.assign(count, all); dominators[0] = 1u;
        for (bool changed = true; changed;) {
            changed = false;
            for (int index = 1; index < count; ++index) {
                std::uint32_t meet = all;
                for (const int from : before[index]) meet &= dominators[from];
                meet |= 1u << index;
                changed = changed || meet != dominators[index]; dominators[index] = meet;
            }
        }
        std::vector<int> order(count);
        for (int index = 0; index < count; ++index) order[index] = index;
        std::ranges::stable_sort(order, {}, [&](int index) { return std::popcount(dominators[index]); });
        for (const int block : order) {
            if (block == 0) { lane = &program.CreateValue(IrOpcode::LaneId, IrType::U32); blocks[0]->AppendInstruction(lane); code[0].push_back(lane); slot.emplace(lane, slot.size()); }
            for (std::uint32_t phi = before[block].empty() ? 0u : Pick(4u); phi > 0u; --phi) {
                auto& value = program.CreateValue(IrOpcode::Phi, Pick(3u) ? IrType::Bool : IrType::U32);
                blocks[block]->AppendInstruction(&value); phis[block].push_back(&value); slot.emplace(&value, slot.size());
                (value.Type() == IrType::Bool ? bools : words).push_back({&value, block});
            }
            for (std::uint32_t step = 1u + Pick(shape == 0 ? 9u : 5u); step > 0u; --step) Random(block);
        }
        for (int block = 0; block < count; ++block) for (IrValue* phi : phis[block]) for (const int from : before[block]) phi->AddPhiOperand(blocks[from], phi->Type() == IrType::Bool ? Bool(from) : masksOnly ? MaskWord(from) : Word(from));
        program.BlockOrder() = stored;
        program.Metadata().blockInfo.resize(stored.size());
        const auto position = [&](const IrBlock* block) { return static_cast<std::uint32_t>(std::ranges::find(stored, block) - stored.begin()); };
        for (int block = 0; block < count; ++block) {
            auto& info = program.Metadata().blockInfo[position(blocks[block])];
            info.id = position(blocks[block]);
            info.terminator.kind = after[block].empty() ? TerminatorKind::Return : after[block].size() == 1u ? TerminatorKind::Branch : TerminatorKind::IndirectBranch;
            if (after[block].size() == 1u) info.terminator.trueBlock = position(blocks[after[block][0]]);
            if (after[block].size() > 1u) { info.indirectTarget = &Constant(0u); for (const int to : after[block]) info.terminator.indirectTargets.push_back(position(blocks[to])); }
        }
        cells.resize(slot.size());
    }
    Cell Read(const IrValue* value) const {
        if (!value->HasImmediate()) return cells[slot.at(value)];
        Cell cell;
        if (value->Type() == IrType::Bool) cell.bits = value->ImmediateBool() ? ~Bits{0} : 0u; else cell.words.fill(value->ImmediateU32());
        return cell;
    }
    Cell Run(const IrValue& value) {
        Cell result;
        std::array<Cell, 3> in;
        for (std::size_t index = 0; index < value.ArgumentCount(); ++index) in[index] = Read(value.Argument(index));
        const auto each = [&](auto operation) { for (std::uint32_t index = 0; index < wave; ++index) result.words[index] = operation(index); };
        const auto test = [&](auto operation) { for (std::uint32_t index = 0; index < wave; ++index) result.bits |= Bits{operation(index)} << index; };
        switch (value.Opcode()) {
            case IrOpcode::LaneId: each([](std::uint32_t index) { return index; }); break;
            case IrOpcode::UndefU32: {
                const auto style = Pick(4u); const std::uint32_t shared = Pick(3u) ? Pick(3u) : static_cast<std::uint32_t>(random());
                each([&](std::uint32_t) { return style == 0u ? shared : style == 1u ? Pick(2u) * 0xffffffffu : style == 2u ? Pick(3u) : static_cast<std::uint32_t>(random()); });
                break;
            }
            case IrOpcode::LogicalNot: result.bits = ~in[0].bits; break;
            case IrOpcode::LogicalAnd: result.bits = in[0].bits & in[1].bits; break;
            case IrOpcode::LogicalOr: result.bits = in[0].bits | in[1].bits; break;
            case IrOpcode::LogicalXor: result.bits = in[0].bits ^ in[1].bits; break;
            case IrOpcode::SelectU1: result.bits = (in[0].bits & in[1].bits) | (~in[0].bits & in[2].bits); break;
            case IrOpcode::Ballot: result.pair[0].fill(static_cast<std::uint32_t>(in[0].bits)); result.pair[1].fill(wave == 64u ? static_cast<std::uint32_t>(in[0].bits >> 32u) : 0u); break;
            case IrOpcode::CompositeExtractU32x4: result.words = in[0].pair[in[1].words[0]]; break;
            case IrOpcode::BitwiseAnd32: each([&](std::uint32_t index) { return in[0].words[index] & in[1].words[index]; }); break;
            case IrOpcode::BitwiseOr32: each([&](std::uint32_t index) { return in[0].words[index] | in[1].words[index]; }); break;
            case IrOpcode::BitwiseXor32: each([&](std::uint32_t index) { return in[0].words[index] ^ in[1].words[index]; }); break;
            case IrOpcode::BitwiseNot32: each([&](std::uint32_t index) { return ~in[0].words[index]; }); break;
            case IrOpcode::ShiftRightLogical32: each([&](std::uint32_t index) { return in[0].words[index] >> (in[1].words[index] & 31u); }); break;
            case IrOpcode::SelectU32: each([&](std::uint32_t index) { return (in[0].bits >> index & 1u) != 0u ? in[1].words[index] : in[2].words[index]; }); break;
            case IrOpcode::IEqual32: test([&](std::uint32_t index) { return in[0].words[index] == in[1].words[index]; }); break;
            case IrOpcode::INotEqual32: test([&](std::uint32_t index) { return in[0].words[index] != in[1].words[index]; }); break;
            case IrOpcode::ULessThan32: test([&](std::uint32_t index) { return in[0].words[index] < in[1].words[index]; }); break;
            case IrOpcode::ReadFirstLane: {
                const Bits on = wave == 32u ? in[1].bits & 0xffffffffu : in[1].bits;
                result.words.fill(in[0].words[on == 0u ? 0 : std::countr_zero(on)]);
                break;
            }
            default: std::fprintf(stderr, "no model for %s\n", std::string(IrOpcodeName(value.Opcode())).c_str()); std::abort();
        }
        return result;
    }
};
}

int main(int argc, char** argv) {
    const std::uint32_t first = argc > 1 ? static_cast<std::uint32_t>(std::atoi(argv[1])) : 1u, count = argc > 2 ? static_cast<std::uint32_t>(std::atoi(argv[2])) : 1000u;
    const int walks = argc > 3 ? std::atoi(argv[3]) : 300; const bool show = argc > 4;
    std::size_t yes = 0, no = 0, careful = 0, unsound = 0, programs = 0, shown = 0;
    for (std::uint32_t seed = first; seed < first + count; ++seed) {
        Model model(seed, static_cast<int>(seed % 3u == 0u ? 0 : 1));
        model.Build();
        try { ValidateProgram(model.program, true); } catch (const std::exception& error) { std::printf("seed %u invalid program: %s\n", seed, error.what()); return 2; }
        ++programs;
        struct Claim { int block; std::size_t condition, consequence; bool broken = false; };
        std::vector<Claim> claims;
        for (int block = 0; block < static_cast<int>(model.blocks.size()); ++block) for (std::size_t left = 0; left < model.bools.size(); ++left) for (std::size_t right = 0; right < model.bools.size(); ++right) {
            if (left != right && model.Dominates(model.bools[left].block, block) && model.Dominates(model.bools[right].block, block)) claims.push_back({block, left, right});
        }
        std::shuffle(claims.begin(), claims.end(), model.random);
        if (claims.size() > 400u) claims.resize(400u);
        const Bits lanes = model.wave == 64u ? ~Bits{0} : 0xffffffffu;
        for (int walk = 0; walk < walks; ++walk) {
            int block = 0, from = -1;
            for (auto& cell : model.cells) cell = {};
            for (int step = 0; step < 24; ++step) {
                std::vector<Cell> incoming;
                for (const IrValue* phi : model.phis[block]) for (std::size_t index = 0; index < phi->PhiBlockCount(); ++index) if (phi->PhiBlock(index) == model.blocks[from]) incoming.push_back(model.Read(phi->Argument(index)));
                for (std::size_t index = 0; index < incoming.size(); ++index) model.cells[model.slot.at(model.phis[block][index])] = incoming[index];
                for (const IrValue* value : model.code[block]) model.cells[model.slot.at(value)] = model.Run(*value);
                for (Claim& claim : claims) if (claim.block == block && !claim.broken) claim.broken = (model.Read(model.bools[claim.condition].value).bits & ~model.Read(model.bools[claim.consequence].value).bits & lanes) != 0u;
                if (model.after[block].empty()) break;
                from = block; block = model.after[block][model.Pick(static_cast<std::uint32_t>(model.after[block].size()))];
            }
        }
        for (const Claim& claim : claims) {
            const IrValue& condition = *model.bools[claim.condition].value; const IrValue& consequence = *model.bools[claim.consequence].value;
            const bool proven = LanesImply(model.program, *model.blocks[claim.block], condition, consequence);
            if (proven) { ++yes; if (claim.broken) { ++unsound; if (unsound <= 3u) std::printf("UNSOUND seed %u wave%u block %u value %u => %u\n%s\n", seed, model.wave, model.blocks[claim.block]->Id(), condition.Id(), consequence.Id(), ProgramToString(model.program).c_str()); } }
            else if (claim.broken) ++no;
            else { ++careful; if (show && shown < 6u) { ++shown; std::printf("CAREFUL seed %u wave%u block %u value %u => %u\n%s\n", seed, model.wave, model.blocks[claim.block]->Id(), condition.Id(), consequence.Id(), ProgramToString(model.program).c_str()); } }
        }
    }
    std::printf("programs %zu claims %zu proven %zu (wrong %zu) refused-and-false %zu refused-but-never-broken %zu\n", programs, yes + no + careful, yes, unsound, no, careful);
    return unsound != 0u;
}
