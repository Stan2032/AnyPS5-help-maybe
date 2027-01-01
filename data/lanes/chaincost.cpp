#include "Optimization/LaneImplication.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <initializer_list>
#include <iterator>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

using namespace ShaderRecompiler;

namespace {

void Require(bool condition, const std::string& what) {
    if (!condition) throw std::runtime_error(what);
}

class Graph {
public:
    using Edges = std::vector<std::pair<std::size_t, std::size_t>>;

    Graph(std::uint32_t waveSize, std::size_t count, const Edges& edges) {
        program.SetWaveSize(waveSize);
        for (std::size_t index = 0; index < count; ++index) blocks.push_back(&program.CreateBlock());
        program.SetEntryBlock(*blocks.front());
        program.BlockOrder() = blocks;
        for (const auto& [from, to] : edges) {
            blocks[to]->AddPredecessor(blocks[from]);
            blocks[from]->AddSuccessor(blocks[to]);
        }
        lane = &Emit(0u, IrOpcode::LaneId, {});
    }

    IrValue& Number(std::uint32_t number) {
        auto& value = program.CreateValue(IrOpcode::Void, IrType::U32);
        value.SetImmediateU32(number);
        return value;
    }

    IrValue& Constant(bool set) {
        auto& value = program.CreateValue(IrOpcode::Void, IrType::Bool);
        value.SetImmediateBool(set);
        return value;
    }

    IrValue& Emit(std::size_t block, IrOpcode opcode, std::initializer_list<IrValue*> arguments, std::uint64_t flags = 0) {
        auto& value = program.CreateValue(opcode, IrOpcodeType(opcode));
        value.SetFlags(flags);
        for (IrValue* argument : arguments) value.AddArgument(argument);
        blocks[block]->AppendInstruction(&value);
        return value;
    }

    IrValue& Phi(std::size_t block, IrType type = IrType::Bool) {
        auto& value = program.CreateValue(IrOpcode::Phi, type);
        blocks[block]->AppendInstruction(&value);
        return value;
    }

    IrValue& Unknown(std::size_t block) { return Emit(block, IrOpcode::UndefU32, {}, ++unknowns); }
    IrValue& UnknownMask(std::size_t block) { return Emit(block, IrOpcode::INotEqual32, {&Unknown(block), &Number(0u)}); }
    IrValue& Not(std::size_t block, IrValue& mask) { return Emit(block, IrOpcode::LogicalNot, {&mask}); }
    IrValue& And(std::size_t block, IrValue& left, IrValue& right) { return Emit(block, IrOpcode::LogicalAnd, {&left, &right}); }
    IrValue& Or(std::size_t block, IrValue& left, IrValue& right) { return Emit(block, IrOpcode::LogicalOr, {&left, &right}); }
    IrValue& Xor(std::size_t block, IrValue& left, IrValue& right) { return Emit(block, IrOpcode::LogicalXor, {&left, &right}); }

    IrValue& BallotWord(std::size_t block, IrValue& mask, std::uint32_t component) {
        return Emit(block, IrOpcode::CompositeExtractU32x4, {&Emit(block, IrOpcode::Ballot, {&mask}), &Number(component)});
    }

    IrValue& HalfWord(std::size_t block, IrValue& low, IrValue& high, std::uint32_t bound = 32u) {
        return Emit(block, IrOpcode::SelectU32, {&Emit(block, IrOpcode::ULessThan32, {lane, &Number(bound)}), &low, &high});
    }

    IrValue& Word(std::size_t block, IrValue& mask) {
        if (program.WaveSize() == 32u) return BallotWord(block, mask, 0u);
        return HalfWord(block, BallotWord(block, mask, 0u), BallotWord(block, mask, 1u));
    }

    IrValue& LaneBit(std::size_t block, IrValue& word, IrValue* of = nullptr, std::uint32_t wrap = 31u, std::uint32_t bits = 1u) {
        auto& index = Emit(block, IrOpcode::BitwiseAnd32, {of == nullptr ? lane : of, &Number(wrap)});
        auto& shifted = Emit(block, IrOpcode::ShiftRightLogical32, {&word, &index});
        return Emit(block, IrOpcode::INotEqual32, {&Emit(block, IrOpcode::BitwiseAnd32, {&shifted, &Number(bits)}), &Number(0u)});
    }

    void Validate() {
        auto& info = program.Metadata().blockInfo;
        info.assign(blocks.size(), {});
        for (std::size_t index = 0; index < blocks.size(); ++index) {
            auto& terminator = info[index].terminator;
            info[index].id = static_cast<std::uint32_t>(index);
            std::vector<std::uint32_t> targets;
            for (const IrBlock* successor : blocks[index]->Successors()) targets.push_back(static_cast<std::uint32_t>(std::ranges::find(blocks, successor) - blocks.begin()));
            terminator.kind = targets.empty() ? TerminatorKind::Return : targets.size() == 1u ? TerminatorKind::Branch : TerminatorKind::IndirectBranch;
            if (targets.size() == 1u) terminator.trueBlock = targets.front();
            if (targets.size() < 2u) continue;
            info[index].indirectTarget = &Number(0u);
            terminator.indirectTargets = targets;
        }
        ValidateProgram(program, true);
    }

    [[nodiscard]] bool Implies(std::size_t block, const IrValue& condition, const IrValue& consequence) const {
        return LanesImply(program, *blocks[block], condition, consequence);
    }

    IrProgram program;
    std::vector<IrBlock*> blocks;
    IrValue* lane = nullptr;

private:
    std::uint64_t unknowns = 0;
};

enum class Update { AndNot, Xor, WordXor, Widened };

void NarrowedLoops(std::uint32_t waveSize) {
    const std::string wave = " at wave" + std::to_string(waveSize);
    for (const Update update : {Update::AndNot, Update::Xor, Update::WordXor, Update::Widened}) {
        Graph graph(waveSize, 3u, {{0u, 1u}, {1u, 1u}, {1u, 2u}});
        auto& loaded = graph.UnknownMask(0u);
        auto& active = graph.Phi(1u);
        auto& picked = graph.And(1u, active, graph.UnknownMask(1u));
        IrValue* remaining = nullptr;
        switch (update) {
            case Update::AndNot: remaining = &graph.And(1u, active, graph.Not(1u, picked)); break;
            case Update::Xor: remaining = &graph.Xor(1u, active, picked); break;
            case Update::WordXor: remaining = &graph.LaneBit(1u, graph.Emit(1u, IrOpcode::BitwiseXor32, {&graph.Word(1u, active), &graph.Word(1u, picked)})); break;
            case Update::Widened: remaining = &graph.Or(1u, active, graph.UnknownMask(1u)); break;
        }
        active.AddPhiOperand(graph.blocks[0], &loaded);
        active.AddPhiOperand(graph.blocks[1], remaining);
        graph.Validate();
        const bool expected = update != Update::Widened;
        Require(graph.Implies(1u, picked, loaded) == expected, "the lanes a loop picks: form " + std::to_string(static_cast<int>(update)) + wave);
        Require(graph.Implies(2u, *remaining, loaded) == expected, "the lanes a loop leaves: form " + std::to_string(static_cast<int>(update)) + wave);
        Require(graph.Implies(1u, loaded, active) != expected, "the lanes a loop keeps: form " + std::to_string(static_cast<int>(update)) + wave);
    }
}

void Joins(std::uint32_t waveSize, std::size_t count) {
    Graph graph(waveSize, 1u, {});
    auto& whole = graph.UnknownMask(0u);
    IrValue* joined = &whole;
    IrValue* taken = nullptr;
    for (std::size_t join = 0; join < count; ++join) {
        taken = &graph.LaneBit(0u, graph.Word(0u, graph.And(0u, *joined, graph.UnknownMask(0u))));
        auto& other = graph.LaneBit(0u, graph.Emit(0u, IrOpcode::BitwiseXor32, {&graph.Word(0u, *joined), &graph.Word(0u, *taken)}));
        joined = &graph.LaneBit(0u, graph.Emit(0u, IrOpcode::BitwiseOr32, {&graph.Word(0u, *taken), &graph.Word(0u, other)}));
    }
    graph.Validate();
    const std::string what = std::to_string(count) + " joins at wave" + std::to_string(waveSize);
    Require(graph.Implies(0u, *joined, whole), "a lane runs after " + what + " but not before");
    Require(graph.Implies(0u, whole, *joined), "a lane is lost after " + what);
    Require(!graph.Implies(0u, whole, *taken), "every lane takes the last branch of " + what);
}

void SwappedMasks() {
    Graph graph(32u, 2u, {{0u, 1u}, {1u, 1u}});
    auto& start = graph.UnknownMask(0u);
    auto& rest = graph.Not(0u, start);
    auto& first = graph.Phi(1u);
    auto& second = graph.Phi(1u);
    first.AddPhiOperand(graph.blocks[0], &start);
    first.AddPhiOperand(graph.blocks[1], &second);
    second.AddPhiOperand(graph.blocks[0], &rest);
    second.AddPhiOperand(graph.blocks[1], &first);
    graph.Validate();
    Require(graph.Implies(1u, first, graph.Not(1u, second)), "two masks that swap every iteration overlap");
    Require(!graph.Implies(1u, first, start), "a mask that swaps every iteration keeps its first value");
}

void WaveHalves() {
    Graph graph(64u, 1u, {});
    auto& mask = graph.UnknownMask(0u);
    auto& low = graph.BallotWord(0u, mask, 0u);
    auto& high = graph.BallotWord(0u, mask, 1u);
    graph.Validate();
    Require(graph.Implies(0u, graph.LaneBit(0u, graph.HalfWord(0u, low, high)), mask), "a lane's bit in its own half of the ballot");
    Require(!graph.Implies(0u, graph.LaneBit(0u, graph.HalfWord(0u, high, low)), mask), "a lane's bit in the other half of the ballot");
    Require(!graph.Implies(0u, graph.LaneBit(0u, graph.HalfWord(0u, low, high, 16u)), mask), "a ballot split at another lane");
    Require(!graph.Implies(0u, graph.LaneBit(0u, low), mask), "the low half of the ballot read by every lane");
}

void OtherBits() {
    Graph graph(32u, 1u, {});
    auto& mask = graph.UnknownMask(0u);
    auto& word = graph.BallotWord(0u, mask, 0u);
    graph.Validate();
    Require(graph.Implies(0u, graph.LaneBit(0u, word), mask), "a lane's bit in the ballot");
    Require(!graph.Implies(0u, graph.LaneBit(0u, graph.BallotWord(0u, mask, 1u)), mask), "the unused ballot word of a 32-lane wave");
    Require(!graph.Implies(0u, graph.LaneBit(0u, word, &graph.Unknown(0u)), mask), "another lane's bit in the ballot");
    Require(!graph.Implies(0u, graph.LaneBit(0u, word, nullptr, 15u), mask), "a lane index wrapped at 16");
    Require(!graph.Implies(0u, graph.LaneBit(0u, word, nullptr, 31u, 3u), mask), "two bits of the ballot");
    Require(!graph.Implies(0u, graph.LaneBit(0u, graph.Number(6u)), graph.Constant(false)), "a word with some bits set");
}

void RepeatedCompare() {
    Graph graph(32u, 3u, {{0u, 1u}, {1u, 1u}, {1u, 2u}});
    auto& key = graph.Unknown(0u);
    auto& loaded = graph.Emit(0u, IrOpcode::INotEqual32, {&key, &graph.Number(0u)});
    auto& changing = graph.Phi(1u, IrType::U32);
    auto& same = graph.Emit(1u, IrOpcode::INotEqual32, {&key, &graph.Number(0u)});
    auto& changed = graph.Emit(1u, IrOpcode::INotEqual32, {&changing, &graph.Number(0u)});
    changing.AddPhiOperand(graph.blocks[0], &key);
    changing.AddPhiOperand(graph.blocks[1], &graph.Unknown(1u));
    graph.Validate();
    Require(graph.Implies(2u, same, loaded), "the same compare of the same value in a loop");
    Require(!graph.Implies(2u, changed, loaded), "the same compare of a value the loop replaces");
}

void RepeatedReads() {
    Graph graph(32u, 1u, {});
    MemoryInfo memory;
    memory.kind = ResourceKind::ScalarBuffer;
    memory.dataBits = 32u;
    memory.dataDwords = 1u;
    memory.componentCount = 1u;
    graph.program.Resources().memoryInfo.push_back(memory);
    auto& buffer = graph.Emit(0u, IrOpcode::GetBufferResource, {&graph.Number(0u), &graph.Number(0u), &graph.Number(0u), &graph.Number(0u)});
    const auto read = [&](std::uint32_t pc) -> IrValue& {
        auto& word = graph.Emit(0u, IrOpcode::ReadConstBuffer, {&buffer, &graph.Number(0u)});
        word.SetFlags(MemoryFlags{0u, pc});
        return graph.Emit(0u, IrOpcode::INotEqual32, {&word, &graph.Number(0u)});
    };
    auto& before = read(0u);
    auto& after = read(8u);
    graph.Validate();
    Require(graph.Implies(0u, before, before), "a mask implies itself");
    Require(!graph.Implies(0u, after, before), "two reads of one address return the same word");
}

void HugeMask() {
    Graph graph(32u, 1u, {});
    std::vector<IrValue*> left;
    std::vector<IrValue*> right;
    for (std::uint32_t pair = 0; pair < 20u; ++pair) {
        left.push_back(&graph.UnknownMask(0u));
        right.push_back(&graph.UnknownMask(0u));
    }
    IrValue* every = left.front();
    for (IrValue* mask : left) every = &graph.And(0u, *every, *mask);
    IrValue* any = &graph.Constant(false);
    for (std::size_t pair = 0; pair < left.size(); ++pair) any = &graph.Or(0u, *any, graph.And(0u, *left[pair], *right[pair]));
    auto& huge = graph.Or(0u, *any, *every);
    graph.Validate();
    Require(graph.Implies(0u, *every, *left.back()), "a long conjunction");
    Require(!graph.Implies(0u, graph.And(0u, huge, *left.front()), graph.And(0u, huge, *left.front())), "a mask past the step limit is accepted");
}

void DeepMask(bool outward) {
    Graph graph(32u, 2u, {{0u, 1u}});
    auto& other = graph.UnknownMask(0u);
    IrValue* every = &graph.UnknownMask(0u);
    for (std::uint32_t count = 0; count < 100000u; ++count) {
        auto& mask = graph.UnknownMask(0u);
        every = outward ? &graph.And(0u, mask, *every) : &graph.And(0u, *every, mask);
    }
    Require(!graph.Implies(1u, *every, other), "100000 nested masks imply an unrelated one");
}

class RandomMasks {
public:
    RandomMasks(std::uint32_t seed, bool oddities) : random(seed), oddities(oddities), count(1u + Pick(7u)), graph(Pick(2u) == 0u ? 32u : 64u, count, Connect()) {
        slots.emplace(graph.lane, 0u);
        code.resize(count);
        code[0].push_back(graph.lane);
        phis.resize(count);
        std::vector<std::size_t> order(count);
        for (std::size_t block = 0; block < count; ++block) order[block] = block;
        std::ranges::stable_sort(order, {}, [&](std::size_t block) { return std::popcount(dominators[block]); });
        for (const std::size_t block : order) Fill(block);
        for (std::size_t block = 0; block < count; ++block) {
            for (IrValue* phi : phis[block]) {
                for (const IrBlock* predecessor : graph.blocks[block]->Predecessors()) {
                    const auto from = Position(predecessor);
                    phi->AddPhiOperand(graph.blocks[from], phi->Type() == IrType::Bool ? &Mask(from) : &Word(from));
                }
            }
        }
        graph.Validate();
        cells.resize(slots.size());
    }

    void Check(std::size_t walks, const std::string& name) {
        std::vector<Claim> claims;
        for (std::size_t block = 0; block < count; ++block) {
            for (const Value& condition : masks) {
                for (const Value& consequence : masks) {
                    if (condition.value != consequence.value && Dominates(condition.block, block) && Dominates(consequence.block, block)) claims.push_back({block, condition.value, consequence.value});
                }
            }
        }
        while (claims.size() > 200u) {
            claims[Pick(static_cast<std::uint32_t>(claims.size()))] = claims.back();
            claims.pop_back();
        }
        for (std::size_t walk = 0; walk < walks; ++walk) Walk(claims);
        for (const Claim& claim : claims) {
            const bool implied = graph.Implies(claim.block, *claim.condition, *claim.consequence);
            const auto which = [&] { return name + " block " + std::to_string(claim.block) + " %" + std::to_string(claim.condition->Id()) + " => %" + std::to_string(claim.consequence->Id()) + "\n" + ProgramToString(graph.program); };
            if (implied && claim.broken) throw std::runtime_error("a lane breaks an accepted implication: " + which());
            if (!implied && !claim.broken && !oddities) throw std::runtime_error("no lane breaks a refused implication: " + which());
        }
    }

private:
    struct Value {
        IrValue* value;
        std::size_t block;
    };
    struct Claim {
        std::size_t block;
        const IrValue* condition;
        const IrValue* consequence;
        bool broken = false;
    };
    struct Cell {
        std::uint64_t mask = 0;
        std::array<std::uint32_t, 64> words{};
    };

    std::uint32_t Pick(std::uint32_t limit) { return static_cast<std::uint32_t>(random() % limit); }
    std::size_t Position(const IrBlock* block) const { return static_cast<std::size_t>(std::ranges::find(graph.blocks, block) - graph.blocks.begin()); }
    bool Dominates(std::size_t definition, std::size_t use) const { return (dominators[use] >> definition & 1u) != 0u; }

    Graph::Edges Connect() {
        std::vector<std::size_t> names(count);
        for (std::size_t block = 0; block < count; ++block) names[block] = block;
        for (std::size_t block = count; Pick(2u) == 0u && block > 2u; --block) std::swap(names[block - 1u], names[1u + Pick(static_cast<std::uint32_t>(block) - 1u)]);
        Graph::Edges edges;
        const auto connect = [&](std::size_t from, std::size_t to) {
            const std::pair edge{names[from], names[to]};
            if (std::ranges::find(edges, edge) == edges.end()) edges.push_back(edge);
        };
        for (std::uint32_t block = 1; block < count; ++block) connect(Pick(block), block);
        for (std::uint32_t extra = Pick(count + 1u); count > 1u && extra > 0u; --extra) {
            const auto from = Pick(count);
            connect(from, 1u + Pick(count - 1u));
        }
        const std::uint32_t all = (1u << count) - 1u;
        dominators.assign(count, all);
        dominators[0] = 1u;
        for (bool changed = true; changed;) {
            changed = false;
            for (std::uint32_t block = 1; block < count; ++block) {
                std::uint32_t shared = all;
                for (const auto& [from, to] : edges) {
                    if (to == block) shared &= dominators[from];
                }
                shared |= 1u << block;
                changed = changed || shared != dominators[block];
                dominators[block] = shared;
            }
        }
        return edges;
    }

    void Record(std::size_t block, IrValue& value) {
        slots.emplace(&value, slots.size());
        (value.IsPhi() ? phis : code)[block].push_back(&value);
    }

    IrValue& Keep(std::size_t block, IrValue& value) {
        for (IrValue* instruction : graph.blocks[block]->Instructions()) {
            if (!slots.contains(instruction)) Record(block, *instruction);
        }
        if (value.Type() == IrType::Bool) masks.push_back({&value, block});
        if (value.Type() == IrType::U32) words.push_back({&value, block});
        return value;
    }

    IrValue* Earlier(const std::vector<Value>& values, std::size_t block) {
        std::vector<IrValue*> usable;
        for (const Value& value : values) {
            if (Dominates(value.block, block)) usable.push_back(value.value);
        }
        if (usable.empty()) return nullptr;
        const auto size = static_cast<std::uint32_t>(usable.size());
        return usable[size - 1u - Pick(Pick(3u) == 0u ? size : std::min(size, 5u))];
    }

    IrValue& Mask(std::size_t block) {
        IrValue* value = Pick(12u) == 0u ? nullptr : Earlier(masks, block);
        return value != nullptr ? *value : graph.Constant(Pick(2u) == 0u);
    }

    IrValue& Word(std::size_t block) {
        const auto roll = Pick(8u);
        IrValue* value = roll < 2u ? nullptr : Earlier(words, block);
        return value != nullptr ? *value : graph.Number(oddities && roll == 1u ? Pick(7u) : roll == 0u ? 0xffffffffu : 0u);
    }

    void Fill(std::size_t block) {
        for (std::uint32_t phi = graph.blocks[block]->Predecessors().empty() ? 0u : Pick(4u); phi > 0u; --phi) Keep(block, graph.Phi(block, Pick(3u) == 0u ? IrType::U32 : IrType::Bool));
        for (std::uint32_t step = 2u + Pick(6u); step > 0u; --step) {
            switch (Pick(oddities ? 15u : 11u)) {
                case 0:
                case 1: Keep(block, graph.UnknownMask(block)); break;
                case 2: Keep(block, graph.Not(block, Mask(block))); break;
                case 3: Keep(block, graph.And(block, Mask(block), Mask(block))); break;
                case 4: Keep(block, graph.Or(block, Mask(block), Mask(block))); break;
                case 5: Keep(block, graph.Xor(block, Mask(block), Mask(block))); break;
                case 6: Keep(block, graph.Emit(block, IrOpcode::SelectU1, {&Mask(block), &Mask(block), &Mask(block)})); break;
                case 7:
                case 8: Keep(block, graph.Word(block, Mask(block))); break;
                case 9: Keep(block, graph.LaneBit(block, Word(block))); break;
                case 10: {
                    constexpr std::array operations{IrOpcode::BitwiseAnd32, IrOpcode::BitwiseOr32, IrOpcode::BitwiseXor32};
                    Keep(block, graph.Emit(block, operations[Pick(3u)], {&Word(block), &Word(block)}));
                    break;
                }
                case 11: Keep(block, graph.LaneBit(block, Word(block), Pick(2u) == 0u ? &Word(block) : nullptr, Pick(2u) == 0u ? 15u : 31u, 1u + Pick(3u))); break;
                case 12: Keep(block, graph.BallotWord(block, Mask(block), Pick(2u))); break;
                case 13: Keep(block, graph.Emit(block, Pick(2u) == 0u ? IrOpcode::IEqual32 : IrOpcode::INotEqual32, {&Word(block), &Word(block)})); break;
                default: Keep(block, graph.Emit(block, IrOpcode::ReadFirstLane, {&Word(block), &Mask(block)})); break;
            }
        }
    }

    Cell Read(const IrValue* value) const {
        if (!value->HasImmediate()) return cells[slots.at(value)];
        Cell cell;
        if (value->Type() == IrType::Bool) cell.mask = value->ImmediateBool() ? ~std::uint64_t{0} : 0u;
        else cell.words.fill(value->ImmediateU32());
        return cell;
    }

    Cell Evaluate(const IrValue& value) {
        std::array<Cell, 3> inputs;
        for (std::size_t index = 0; index < value.ArgumentCount(); ++index) inputs[index] = Read(value.Argument(index));
        const auto& [first, second, third] = inputs;
        const auto lanes = graph.program.WaveSize();
        Cell result;
        const auto words = [&](auto operation) {
            for (std::uint32_t lane = 0; lane < lanes; ++lane) result.words[lane] = operation(lane);
        };
        const auto compare = [&](auto operation) {
            for (std::uint32_t lane = 0; lane < lanes; ++lane) result.mask |= std::uint64_t{operation(lane)} << lane;
        };
        switch (value.Opcode()) {
            case IrOpcode::LaneId: words([](std::uint32_t lane) { return lane; }); break;
            case IrOpcode::UndefU32: {
                const auto style = Pick(4u);
                const auto shared = Pick(3u);
                words([&](std::uint32_t) { return style == 0u ? shared : style == 1u ? Pick(2u) * 0xffffffffu : style == 2u ? Pick(3u) : static_cast<std::uint32_t>(random()); });
                break;
            }
            case IrOpcode::LogicalNot: result.mask = ~first.mask; break;
            case IrOpcode::LogicalAnd: result.mask = first.mask & second.mask; break;
            case IrOpcode::LogicalOr: result.mask = first.mask | second.mask; break;
            case IrOpcode::LogicalXor: result.mask = first.mask ^ second.mask; break;
            case IrOpcode::SelectU1: result.mask = (first.mask & second.mask) | (~first.mask & third.mask); break;
            case IrOpcode::SelectU32: words([&](std::uint32_t lane) { return (first.mask >> lane & 1u) != 0u ? second.words[lane] : third.words[lane]; }); break;
            case IrOpcode::Ballot: result.mask = lanes == 32u ? first.mask & 0xffffffffu : first.mask; break;
            case IrOpcode::CompositeExtractU32x4: result.words.fill(static_cast<std::uint32_t>(first.mask >> (32u * second.words[0]))); break;
            case IrOpcode::BitwiseAnd32: words([&](std::uint32_t lane) { return first.words[lane] & second.words[lane]; }); break;
            case IrOpcode::BitwiseOr32: words([&](std::uint32_t lane) { return first.words[lane] | second.words[lane]; }); break;
            case IrOpcode::BitwiseXor32: words([&](std::uint32_t lane) { return first.words[lane] ^ second.words[lane]; }); break;
            case IrOpcode::ShiftRightLogical32: words([&](std::uint32_t lane) { return first.words[lane] >> second.words[lane]; }); break;
            case IrOpcode::IEqual32: compare([&](std::uint32_t lane) { return first.words[lane] == second.words[lane]; }); break;
            case IrOpcode::INotEqual32: compare([&](std::uint32_t lane) { return first.words[lane] != second.words[lane]; }); break;
            case IrOpcode::ULessThan32: compare([&](std::uint32_t lane) { return first.words[lane] < second.words[lane]; }); break;
            case IrOpcode::ReadFirstLane: {
                const auto active = lanes == 32u ? second.mask & 0xffffffffu : second.mask;
                result.words.fill(first.words[active == 0u ? 0u : static_cast<std::size_t>(std::countr_zero(active))]);
                break;
            }
            default: throw std::logic_error("the simulation has no " + std::string(IrOpcodeName(value.Opcode())));
        }
        return result;
    }

    void Walk(std::vector<Claim>& claims) {
        const auto lanes = graph.program.WaveSize() == 32u ? std::uint64_t{0xffffffffu} : ~std::uint64_t{0};
        std::size_t block = 0;
        const IrBlock* previous = nullptr;
        for (std::uint32_t step = 0; step < 24u; ++step) {
            std::vector<Cell> incoming;
            for (const IrValue* phi : phis[block]) {
                for (std::size_t edge = 0; edge < phi->PhiBlockCount(); ++edge) {
                    if (phi->PhiBlock(edge) == previous) incoming.push_back(Read(phi->Argument(edge)));
                }
            }
            for (std::size_t index = 0; index < incoming.size(); ++index) cells[slots.at(phis[block][index])] = incoming[index];
            for (const IrValue* value : code[block]) cells[slots.at(value)] = Evaluate(*value);
            for (Claim& claim : claims) {
                if (claim.block == block && !claim.broken) claim.broken = (Read(claim.condition).mask & ~Read(claim.consequence).mask & lanes) != 0u;
            }
            const auto& successors = graph.blocks[block]->Successors();
            if (successors.empty()) return;
            previous = graph.blocks[block];
            block = Position(successors[Pick(static_cast<std::uint32_t>(successors.size()))]);
        }
    }

    std::mt19937 random;
    bool oddities;
    std::uint32_t count;
    std::vector<std::uint32_t> dominators;
    Graph graph;
    std::vector<std::vector<IrValue*>> phis;
    std::vector<std::vector<IrValue*>> code;
    std::vector<Value> masks;
    std::vector<Value> words;
    std::unordered_map<const IrValue*, std::size_t> slots;
    std::vector<Cell> cells;
};

}


#include <chrono>
void ElseIfs(std::uint32_t waveSize, std::size_t count) {
    Graph graph(waveSize, 3u, {{0u, 1u}, {1u, 1u}, {1u, 2u}});
    IrValue* exec = &graph.UnknownMask(0u);
    for (std::size_t branch = 0; branch < count; ++branch) {
        auto& taken = graph.And(0u, *exec, graph.UnknownMask(0u));
        exec = &graph.LaneBit(0u, graph.Emit(0u, IrOpcode::BitwiseXor32, {&graph.Word(0u, *exec), &graph.Word(0u, taken)}));
    }
    auto& active = graph.Phi(1u);
    auto& picked = graph.And(1u, active, graph.UnknownMask(1u));
    auto& remaining = graph.And(1u, active, graph.Not(1u, picked));
    active.AddPhiOperand(graph.blocks[0], exec);
    active.AddPhiOperand(graph.blocks[1], &remaining);
    const auto start = std::chrono::steady_clock::now();
    const bool one = graph.Implies(1u, picked, *exec);
    const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count();
    std::printf("wave%u else-ifs %zu: picked=>loaded %d  %.2f ms\n", waveSize, count, int(one), ms);
}
void JoinCost(std::uint32_t waveSize, std::size_t count) { const auto start = std::chrono::steady_clock::now(); try { Joins(waveSize, count); std::printf("joins ok "); } catch (const std::exception& e) { std::printf("joins refused "); } std::printf("wave%u %zu: %.2f ms (3 questions, with building)\n", waveSize, count, std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count()); }
int main() { for (std::uint32_t w : {32u, 64u}) for (std::size_t n : {1u, 10u, 50u, 100u, 127u, 150u, 200u, 300u}) ElseIfs(w, n); for (std::size_t n : {200u, 1000u, 3000u}) JoinCost(64u, n); }
