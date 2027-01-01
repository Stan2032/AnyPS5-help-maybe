"""Replace #28866's LanesEntail/LanesImply with one refutation prover over a single lane's mask bits."""
import sys
p=sys.argv[1]; s=open(p).read()
a=s.index('    struct LaneProof {'); b=s.index('    bool TryMakeLaneTableColumn(')
new='''    struct LaneFact {
        const IrValue* value = nullptr;
        bool set = false;
        bool opaque = false;
    };

    using LaneFacts = std::vector<LaneFact>;

    struct LaneProof {
        std::uint32_t half = 0;
        std::uint32_t steps = 0;
        std::unordered_map<const IrBlock*, std::size_t> order;
        std::vector<LaneFacts> claims;
    };

    static bool SameLaneFact(const LaneFact& left, const LaneFact& right) {
        return left.value == right.value && left.set == right.set;
    }

    static std::optional<bool> KnownLaneBit(const IrValue& value, std::uint32_t half) {
        if (value.HasImmediate()) {
            if (value.Type() == IrType::Bool) return value.ImmediateBool();
            if (value.Type() == IrType::U32 && (value.ImmediateU32() == 0u || value.ImmediateU32() == std::numeric_limits<std::uint32_t>::max())) return value.ImmediateU32() != 0u;
        }
        std::uint32_t limit = 0;
        if (value.Opcode() == IrOpcode::ULessThan32 && value.ArgumentCount() == 2u && value.Argument(0)->Resolve()->Opcode() == IrOpcode::LaneId && immediateU32(value.Argument(1), limit) && limit == 32u) return half == 0u;
        return std::nullopt;
    }

    bool AddLaneFact(LaneFacts& facts, const IrValue* value, bool set, const LaneProof& proof) const {
        value = value->Resolve();
        if (const auto known = KnownLaneBit(*value, proof.half)) return *known == set;
        for (const LaneFact& fact : facts) {
            if (fact.value == value || EquivalentValue(m_program.Resources(), fact.value, value)) {
                if (fact.set != set) return false;
                if (fact.value == value) return true;
            }
        }
        facts.push_back({value, set, false});
        return true;
    }

    bool NoLaneHolds(LaneFacts facts, LaneProof& proof) const {
        using Terms = std::vector<std::pair<const IrValue*, bool>>;
        const auto depth = [&](const LaneFact& fact) {
            const auto found = proof.order.find(fact.value->Parent());
            return std::pair(found == proof.order.end() ? std::size_t {0} : found->second, !fact.value->IsPhi());
        };
        while (true) {
            if (++proof.steps > 16384u) return false;
            LaneFact* deepest = nullptr;
            for (LaneFact& fact : facts) {
                if (!fact.opaque && (deepest == nullptr || depth(*deepest) < depth(fact))) deepest = &fact;
            }
            if (deepest == nullptr) return false;
            const IrValue& value = *deepest->value;
            const bool set = deepest->set;
            const bool word = value.Type() == IrType::U32;
            const auto op = value.Opcode();
            const auto argument = [&](std::size_t index) { return value.Argument(index)->Resolve(); };
            std::vector<Terms> ways;
            if (value.IsPhi()) {
                if (std::ranges::any_of(proof.claims, [&](const LaneFacts& claim) {
                    return std::ranges::all_of(claim, [&](const LaneFact& fact) { return std::ranges::any_of(facts, [&](const LaneFact& held) { return SameLaneFact(fact, held); }); });
                })) return true;
                const IrBlock* block = value.Parent();
                std::erase_if(facts, [&](const LaneFact& fact) {
                    return fact.value->Parent() == block ? !fact.value->IsPhi() : fact.value->Parent() != nullptr && !Dominates(fact.value->Parent(), block);
                });
                proof.claims.push_back(facts);
                for (std::size_t edge = 0; edge < value.ArgumentCount(); edge++) {
                    LaneFacts incoming;
                    bool possible = true;
                    for (const LaneFact& fact : facts) {
                        const IrValue* carried = fact.value->Parent() == block ? PhiIncoming(*fact.value, value.PhiBlock(edge)) : fact.value;
                        possible = possible && (carried == nullptr || AddLaneFact(incoming, carried, fact.set, proof));
                    }
                    if (possible && !NoLaneHolds(std::move(incoming), proof)) return false;
                }
                return true;
            }
            std::uint32_t component = 0;
            if (op == IrOpcode::LogicalNot || op == IrOpcode::BitwiseNot32) {
                ways = {{{argument(0), !set}}};
            } else if (op == IrOpcode::LogicalAnd || op == IrOpcode::BitwiseAnd32 || op == IrOpcode::LogicalOr || op == IrOpcode::BitwiseOr32) {
                const bool both = (op == IrOpcode::LogicalAnd || op == IrOpcode::BitwiseAnd32) == set;
                if (both) ways = {{{argument(0), set}, {argument(1), set}}};
                else ways = {{{argument(0), set}}, {{argument(1), set}}};
            } else if (op == IrOpcode::LogicalXor || op == IrOpcode::BitwiseXor32) {
                ways = {{{argument(0), true}, {argument(1), !set}}, {{argument(0), false}, {argument(1), set}}};
            } else if (op == IrOpcode::SelectU1 || (word && op == IrOpcode::SelectU32)) {
                ways = {{{argument(0), true}, {argument(1), set}}, {{argument(0), false}, {argument(2), set}}};
            } else if (const IrValue* bitWord = word ? nullptr : LaneBitWord(&value)) {
                ways = {{{bitWord, set}}};
            } else if (word && op == IrOpcode::CompositeExtractU32x4 && argument(0)->Opcode() == IrOpcode::Ballot && immediateU32(value.Argument(1), component) && component == proof.half) {
                ways = {{{argument(0)->Argument(0), set}}};
            } else {
                deepest->opaque = true;
                continue;
            }
            facts.erase(facts.begin() + (deepest - facts.data()));
            std::vector<LaneFacts> branches;
            for (const Terms& terms : ways) {
                LaneFacts branch = facts;
                if (std::ranges::all_of(terms, [&](const auto& term) { return AddLaneFact(branch, term.first, term.second, proof); })) branches.push_back(std::move(branch));
            }
            if (branches.empty()) return true;
            for (std::size_t index = 1; index < branches.size(); index++) {
                if (!NoLaneHolds(std::move(branches[index]), proof)) return false;
            }
            facts = std::move(branches.front());
        }
    }

    bool ObservedLanesLoaded(const IrValue* observed, const IrValue* written) const {
        if (observed == nullptr || written == nullptr) return false;
        LaneProof proof;
        for (const IrBlock* block : m_program.BlockOrder()) proof.order.emplace(block, proof.order.size());
        for (; proof.half * 32u < m_program.WaveSize(); proof.half++) {
            proof.claims.clear();
            LaneFacts facts;
            if (AddLaneFact(facts, observed, true, proof) && AddLaneFact(facts, written, false, proof) && !NoLaneHolds(std::move(facts), proof)) return false;
        }
        return true;
    }

'''
s=s[:a]+new+s[b:]
open(p,'w').write(s); print('ok',p)
