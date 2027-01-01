import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
rep("""    struct LaneProof {
        const IrValue* condition = nullptr;
        const IrValue* consequence = nullptr;
        bool word = false;
        bool operator==(const LaneProof&) const = default;
    };

    struct LaneSearch {
        std::vector<LaneProof> assumed;
        std::vector<LaneProof> refuted;
        std::uint32_t steps = 0;
    };

    bool LanesEntail(const IrValue* condition, const IrValue* consequence, bool word, LaneSearch& search) const {
        condition = condition->Resolve();
        if (++search.steps > 16384u) return false;
        if (!word && (condition == consequence || EquivalentValue(m_program.Resources(), condition, consequence))) return true;
        const LaneProof proof{condition, consequence, word};
        if (std::ranges::find(search.assumed, proof) != search.assumed.end()) return true;
        if (std::ranges::find(search.refuted, proof) != search.refuted.end()) return false;
        const auto op = condition->Opcode();
        const IrValue* bitWord = word ? nullptr : LaneBitWord(condition);
        bool entailed = false;
        if (!word && op == IrOpcode::LogicalAnd && condition->ArgumentCount() == 2u) {
            entailed = LanesEntail(condition->Argument(0), consequence, false, search) || LanesEntail(condition->Argument(1), consequence, false, search);
        } else if (word && op == IrOpcode::BitwiseAnd32 && condition->ArgumentCount() == 2u) {
            entailed = LanesEntail(condition->Argument(0), consequence, true, search) || LanesEntail(condition->Argument(1), consequence, true, search);
        } else if (bitWord != nullptr) {
            entailed = LanesEntail(bitWord, consequence, true, search);
        } else if (word && op == IrOpcode::CompositeExtractU32x4 && condition->ArgumentCount() == 2u && condition->Argument(0)->Resolve()->Opcode() == IrOpcode::Ballot) {
            std::uint32_t component = 0;
            const IrValue* ballot = condition->Argument(0)->Resolve();
            entailed = immediateU32(condition->Argument(1), component) && component == 0u && ballot->ArgumentCount() == 1u && LanesImply(ballot->Argument(0), consequence, search);
        } else if (condition->IsPhi() && condition->Parent() != nullptr && consequence->Parent() != nullptr && consequence->Parent() != condition->Parent() && Dominates(consequence->Parent(), condition->Parent())) {
            search.assumed.push_back(proof);
            entailed = condition->ArgumentCount() != 0u;
            for (std::size_t edge = 0; entailed && edge < condition->ArgumentCount(); edge++) {
                entailed = LanesEntail(condition->Argument(edge), consequence, word, search);
            }
            search.assumed.pop_back();
        }
        if (!entailed) search.refuted.push_back(proof);
        return entailed;
    }
""","""    enum class LaneMask : std::uint8_t { Lane, LowWord, HighWord };

    struct LaneProof {
        const IrValue* condition = nullptr;
        const IrValue* consequence = nullptr;
        LaneMask mask = LaneMask::Lane;
        bool operator==(const LaneProof&) const = default;
    };

    struct LaneSearch {
        std::vector<LaneProof> assumed;
        std::vector<LaneProof> proven;
        std::vector<LaneProof> refuted;
        std::uint32_t steps = 0;
    };

    bool LanesEntail(const IrValue* condition, const IrValue* consequence, LaneMask mask, LaneSearch& search) const {
        condition = condition->Resolve();
        if (++search.steps > 16384u) return false;
        const bool word = mask != LaneMask::Lane;
        if (!word && (condition == consequence || EquivalentValue(m_program.Resources(), condition, consequence))) return true;
        if (condition->HasImmediate()) return word ? condition->Type() == IrType::U32 && condition->ImmediateU32() == 0u : condition->Type() == IrType::Bool && !condition->ImmediateBool();
        const LaneProof proof{condition, consequence, mask};
        if (std::ranges::find(search.assumed, proof) != search.assumed.end() || std::ranges::find(search.proven, proof) != search.proven.end()) return true;
        if (std::ranges::find(search.refuted, proof) != search.refuted.end()) return false;
        const auto op = condition->Opcode();
        const IrValue* bitWord = word ? nullptr : LaneBitWord(condition);
        IrValue* low = nullptr;
        IrValue* high = nullptr;
        const std::size_t provenBefore = search.proven.size();
        bool entailed = false;
        if (op == (word ? IrOpcode::BitwiseAnd32 : IrOpcode::LogicalAnd) && condition->ArgumentCount() == 2u) {
            entailed = LanesEntail(condition->Argument(0), consequence, mask, search) || LanesEntail(condition->Argument(1), consequence, mask, search);
        } else if ((op == (word ? IrOpcode::BitwiseOr32 : IrOpcode::LogicalOr) || op == (word ? IrOpcode::BitwiseXor32 : IrOpcode::LogicalXor)) && condition->ArgumentCount() == 2u) {
            entailed = LanesEntail(condition->Argument(0), consequence, mask, search) && LanesEntail(condition->Argument(1), consequence, mask, search);
        } else if (bitWord != nullptr) {
            entailed = LanesEntail(bitWord, consequence, LaneMask::LowWord, search) && (m_program.WaveSize() == 32u || LanesEntail(bitWord, consequence, LaneMask::HighWord, search));
        } else if (word && WaveHalfSelect(condition, low, high)) {
            entailed = LanesEntail(mask == LaneMask::LowWord ? low : high, consequence, mask, search);
        } else if (word && op == IrOpcode::CompositeExtractU32x4 && condition->ArgumentCount() == 2u && condition->Argument(0)->Resolve()->Opcode() == IrOpcode::Ballot) {
            std::uint32_t component = 0;
            const IrValue* ballot = condition->Argument(0)->Resolve();
            entailed = immediateU32(condition->Argument(1), component) && component == (mask == LaneMask::LowWord ? 0u : 1u) && ballot->ArgumentCount() == 1u && LanesImply(ballot->Argument(0), consequence, search);
        } else if (condition->IsPhi() && condition->Parent() != nullptr && consequence->Parent() != nullptr && consequence->Parent() != condition->Parent() && Dominates(consequence->Parent(), condition->Parent())) {
            search.assumed.push_back(proof);
            entailed = condition->ArgumentCount() != 0u;
            for (std::size_t edge = 0; entailed && edge < condition->ArgumentCount(); edge++) {
                entailed = LanesEntail(condition->Argument(edge), consequence, mask, search);
            }
            search.assumed.pop_back();
            if (!entailed) search.proven.resize(provenBefore);
        }
        (entailed ? search.proven : search.refuted).push_back(proof);
        return entailed;
    }
""")
rep("""        if (LanesEntail(condition, consequence, false, search)) return true;
""","""        if (LanesEntail(condition, consequence, LaneMask::Lane, search)) return true;
""")
rep("""        if (observed == nullptr || written == nullptr || m_program.WaveSize() != 32u) return false;
""","""        if (observed == nullptr || written == nullptr) return false;
""")
open(p,'w').write(s); print('ok',p)
