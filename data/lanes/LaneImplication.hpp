#ifndef CORE_SHADER_RECOMPILIER_OPTIMIZATION_INCLUDE_OPTIMIZATION_LANEIMPLICATION_HPP
#define CORE_SHADER_RECOMPILIER_OPTIMIZATION_INCLUDE_OPTIMIZATION_LANEIMPLICATION_HPP

#include "IntermediateRepresentation/IrProgram.hpp"

namespace ShaderRecompiler {

[[nodiscard]] bool LanesImply(const IrProgram& program, const IrBlock& block, const IrValue& condition, const IrValue& consequence);

}

#endif
