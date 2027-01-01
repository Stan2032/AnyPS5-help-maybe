#include "Optimization/LaneImplication.hpp"
#include "IntermediateRepresentation/IdMap.hpp"
#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <limits>
#include <map>
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

namespace ShaderRecompiler {
namespace {

using Mask = std::uint32_t;

constexpr Mask Never = 0u;
constexpr Mask Always = 1u;
constexpr std::size_t StepLimit = std::size_t{1} << 16u;
constexpr std::uint32_t HeightLimit = 128u;

bool isImmediate(const IrValue* value, std::uint32_t immediate) {
    return value->HasImmediate() && value->Type() == IrType::U32 && value->ImmediateU32() == immediate;
}

const IrValue* argumentBeside(const IrValue* value, IrOpcode opcode, std::uint32_t immediate) {
    if (value->Opcode() != opcode || value->ArgumentCount() != 2u || !isImmediate(value->Argument(1)->Resolve(), immediate)) return nullptr;
    return value->Argument(0)->Resolve();
}

const IrValue* ownBitWord(const IrValue* value) {
    const IrValue* bit = argumentBeside(value, IrOpcode::INotEqual32, 0u);
    const IrValue* shifted = bit == nullptr ? nullptr : argumentBeside(bit, IrOpcode::BitwiseAnd32, 1u);
    if (shifted == nullptr || shifted->Opcode() != IrOpcode::ShiftRightLogical32) return nullptr;
    const IrValue* lane = argumentBeside(shifted->Argument(1)->Resolve(), IrOpcode::BitwiseAnd32, 31u);
    return lane != nullptr && lane->Opcode() == IrOpcode::LaneId ? shifted->Argument(0)->Resolve() : nullptr;
}

const IrValue* incomingFrom(const IrValue& phi, const IrBlock* predecessor) {
    for (std::size_t index = 0; index < phi.PhiBlockCount(); ++index) {
        if (phi.PhiBlock(index) == predecessor) return phi.Argument(index)->Resolve();
    }
    return nullptr;
}

class LaneMasks {
public:
    LaneMasks(const IrProgram& program, std::uint32_t half) : program(program), half(half), nodes(2u) {}

    [[nodiscard]] bool GaveUp() const { return gaveUp; }

    void Step() { gaveUp = gaveUp || ++steps > StepLimit; }

    Mask Not(Mask mask) { return Choose(mask, Never, Always); }
    Mask Both(Mask left, Mask right) { return Choose(left, right, Never); }
    Mask Either(Mask left, Mask right) { return Choose(left, Always, right); }

    Mask Of(const IrValue* root) {
        std::vector<const IrValue*> pending{root->Resolve()};
        while (!pending.empty()) {
            const IrValue* value = pending.back();
            if (known.contains(value)) {
                pending.pop_back();
                continue;
            }
            const Shape shape = shapeOf(*value);
            bool complete = true;
            for (const IrValue* input : shape.inputs) {
                if (input == nullptr || known.contains(input)) continue;
                pending.push_back(input);
                complete = false;
            }
            if (!complete) continue;
            known.emplace(value, maskOf(*value, shape));
            pending.pop_back();
        }
        return known.at(root->Resolve());
    }

    Mask WithEqualAtoms(Mask mask) {
        const auto used = atomsOf(mask);
        for (auto left = used.begin(); left != used.end(); ++left) {
            for (auto right = std::next(left); right != used.end() && !gaveUp; ++right) {
                if (equalAtoms(*left, *right)) mask = Both(mask, Choose(atomMask(*left), atomMask(*right), Not(atomMask(*right))));
            }
        }
        return mask;
    }

    Mask Before(Mask mask, const IrBlock& block, const IrBlock& predecessor) {
        std::unordered_map<Mask, Mask> rewritten;
        return before(mask, block, predecessor, rewritten);
    }

private:
    enum class Kind : std::uint8_t { Atom, Constant, Same, Not, And, Or, Xor, Select };

    struct Shape {
        Kind kind = Kind::Atom;
        std::array<const IrValue*, 3> inputs{};
        bool constant = false;
    };

    struct Node {
        std::uint32_t atom = std::numeric_limits<std::uint32_t>::max();
        Mask low = Never;
        Mask high = Never;
        std::uint32_t height = 0;
    };

    Shape shapeOf(const IrValue& value) const {
        const auto argument = [&](std::size_t index) { return value.Argument(index)->Resolve(); };
        if (value.HasImmediate()) {
            if (value.Type() == IrType::Bool) return {Kind::Constant, {}, value.ImmediateBool()};
            if (isImmediate(&value, 0u)) return {Kind::Constant, {}, false};
            if (isImmediate(&value, std::numeric_limits<std::uint32_t>::max())) return {Kind::Constant, {}, true};
            return {};
        }
        switch (value.Opcode()) {
            case IrOpcode::LogicalNot:
            case IrOpcode::BitwiseNot32:
                return {Kind::Not, {argument(0)}};
            case IrOpcode::LogicalAnd:
            case IrOpcode::BitwiseAnd32:
                return {Kind::And, {argument(0), argument(1)}};
            case IrOpcode::LogicalOr:
            case IrOpcode::BitwiseOr32:
                return {Kind::Or, {argument(0), argument(1)}};
            case IrOpcode::LogicalXor:
            case IrOpcode::BitwiseXor32:
                return {Kind::Xor, {argument(0), argument(1)}};
            case IrOpcode::SelectU1:
            case IrOpcode::SelectU32:
                return {Kind::Select, {argument(0), argument(1), argument(2)}};
            case IrOpcode::INotEqual32:
                if (const IrValue* word = ownBitWord(&value)) return {Kind::Same, {word}};
                return {};
            case IrOpcode::ULessThan32:
                if (const IrValue* lane = argumentBeside(&value, IrOpcode::ULessThan32, 32u); lane != nullptr && lane->Opcode() == IrOpcode::LaneId) return {Kind::Constant, {}, half == 0u};
                return {};
            case IrOpcode::CompositeExtractU32x4:
                if (argument(0)->Opcode() == IrOpcode::Ballot && isImmediate(argument(1), half)) return {Kind::Same, {argument(0)->Argument(0)->Resolve()}};
                return {};
            default:
                return {};
        }
    }

    Mask maskOf(const IrValue& value, const Shape& shape) {
        const auto input = [&](std::size_t index) { return known.at(shape.inputs[index]); };
        switch (shape.kind) {
            case Kind::Constant: return shape.constant ? Always : Never;
            case Kind::Same: return input(0);
            case Kind::Not: return Not(input(0));
            case Kind::And: return Both(input(0), input(1));
            case Kind::Or: return Either(input(0), input(1));
            case Kind::Xor: return Choose(input(0), Not(input(1)), input(1));
            case Kind::Select: return Choose(input(0), input(1), input(2));
            case Kind::Atom: break;
        }
        atoms.push_back(&value);
        return atomMask(static_cast<std::uint32_t>(atoms.size() - 1u));
    }

    Mask atomMask(std::uint32_t atom) { return node(atom, Never, Always); }

    Mask node(std::uint32_t atom, Mask low, Mask high) {
        if (low == high) return low;
        const auto [entry, added] = unique.try_emplace({atom, low, high}, static_cast<Mask>(nodes.size()));
        if (added) {
            const std::uint32_t height = std::max(nodes[low].height, nodes[high].height) + 1u;
            gaveUp = gaveUp || height > HeightLimit;
            nodes.push_back({atom, low, high, height});
        }
        return entry->second;
    }

    Mask Choose(Mask condition, Mask yes, Mask no) {
        if (condition == Always) return yes;
        if (condition == Never || gaveUp) return no;
        if (yes == no) return yes;
        if (yes == Always && no == Never) return condition;
        const std::array<Mask, 3> key{condition, yes, no};
        if (const auto found = choices.find(key); found != choices.end()) return found->second;
        Step();
        const std::uint32_t atom = std::min({nodes[condition].atom, nodes[yes].atom, nodes[no].atom});
        const auto side = [&](Mask mask, bool set) { return nodes[mask].atom != atom ? mask : set ? nodes[mask].high : nodes[mask].low; };
        const Mask low = Choose(side(condition, false), side(yes, false), side(no, false));
        const Mask high = Choose(side(condition, true), side(yes, true), side(no, true));
        const Mask result = node(atom, low, high);
        choices.emplace(key, result);
        return result;
    }

    Mask before(Mask mask, const IrBlock& block, const IrBlock& predecessor, std::unordered_map<Mask, Mask>& rewritten) {
        if (mask <= Always || gaveUp) return mask;
        if (const auto found = rewritten.find(mask); found != rewritten.end()) return found->second;
        Step();
        const Node entry = nodes[mask];
        const Mask low = before(entry.low, block, predecessor, rewritten);
        const Mask high = before(entry.high, block, predecessor, rewritten);
        const IrValue* value = atoms[entry.atom];
        const IrValue* incoming = value->Parent() == &block && value->IsPhi() ? incomingFrom(*value, &predecessor) : nullptr;
        Mask result = Never;
        if (incoming != nullptr) {
            result = Choose(Of(incoming), high, low);
        } else if (value->Parent() == &block) {
            result = Either(low, high);
        } else {
            result = Choose(atomMask(entry.atom), high, low);
        }
        rewritten.emplace(mask, result);
        return result;
    }

    std::set<std::uint32_t> atomsOf(Mask mask) const {
        std::set<std::uint32_t> used;
        std::vector<Mask> pending{mask};
        std::unordered_set<Mask> seen;
        while (!pending.empty()) {
            const Mask current = pending.back();
            pending.pop_back();
            if (current <= Always || !seen.insert(current).second) continue;
            used.insert(nodes[current].atom);
            pending.push_back(nodes[current].low);
            pending.push_back(nodes[current].high);
        }
        return used;
    }

    bool equalAtoms(std::uint32_t left, std::uint32_t right) {
        Step();
        const auto [entry, added] = equal.try_emplace({left, right}, false);
        if (added) entry->second = EquivalentValue(program.Resources(), atoms[left], atoms[right], RuntimeReadComparison::SameInstruction);
        return entry->second;
    }

    const IrProgram& program;
    std::uint32_t half;
    bool gaveUp = false;
    std::size_t steps = 0;
    std::vector<Node> nodes;
    std::vector<const IrValue*> atoms;
    std::map<std::array<std::uint32_t, 3>, Mask> unique;
    std::map<std::array<Mask, 3>, Mask> choices;
    std::map<std::pair<std::uint32_t, std::uint32_t>, bool> equal;
    std::unordered_map<const IrValue*, Mask> known;
};

bool NoLaneReaches(const IrProgram& program, LaneMasks& masks, const IrBlock& block, Mask wanted) {
    const auto& order = program.BlockOrder();
    IdMap<IrBlock, std::size_t> positions;
    for (std::size_t position = 0; position < order.size(); ++position) positions.Emplace(order[position], position);
    if (!positions.Contains(&block)) return false;
    std::vector<Mask> covered(order.size(), Never);
    std::map<std::size_t, Mask, std::greater<>> pending{{positions.At(&block), wanted}};
    while (!pending.empty()) {
        const auto [position, arriving] = *pending.begin();
        pending.erase(pending.begin());
        masks.Step();
        const Mask fresh = masks.WithEqualAtoms(masks.Both(arriving, masks.Not(covered[position])));
        if (masks.GaveUp()) return false;
        if (fresh == Never) continue;
        if (position == 0u) return false;
        covered[position] = masks.Either(covered[position], fresh);
        for (const IrBlock* predecessor : order[position]->Predecessors()) {
            Mask& waiting = pending.try_emplace(positions.At(predecessor), Never).first->second;
            waiting = masks.Either(waiting, masks.Before(fresh, *order[position], *predecessor));
        }
    }
    return true;
}

}

bool LanesImply(const IrProgram& program, const IrBlock& block, const IrValue& condition, const IrValue& consequence) {
    for (std::uint32_t half = 0; half * 32u < program.WaveSize(); ++half) {
        LaneMasks masks(program, half);
        if (!NoLaneReaches(program, masks, block, masks.Both(masks.Of(&condition), masks.Not(masks.Of(&consequence))))) return false;
    }
    return true;
}

}
