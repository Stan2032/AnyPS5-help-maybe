#version 450
layout(std430, binding = 0) buffer Data {
    uint inputs[8];
    uint encoded[8];
    uint unused[8];
};
uint roundedShift(uint value, uint scale, uint shift) {
    if (shift >= 41u) return 0u;
    uint high = 0u;
    uint low = 0u;
    umulExtended(value, scale, high, low);
    uint quotient = 0u;
    bool round = false;
    bool sticky = false;
    if (shift == 0u) {
        quotient = low;
        round = false;
        sticky = high != 0u;
    } else if (shift < 32u) {
        quotient = (low >> shift) | (high << (32u - shift));
        round = ((low >> (shift - 1u)) & 1u) != 0u;
        sticky = (low & ((1u << (shift - 1u)) - 1u)) != 0u;
    } else if (shift == 32u) {
        quotient = high;
        round = (low & 0x80000000u) != 0u;
        sticky = (low & 0x7fffffffu) != 0u;
    } else {
        quotient = high >> (shift - 32u);
        round = ((high >> (shift - 33u)) & 1u) != 0u;
        sticky = (high & ((1u << (shift - 33u)) - 1u)) != 0u || low != 0u;
    }
    if (round && (sticky || (quotient & 1u) != 0u)) ++quotient;
    return quotient;
}
uint d16ToD24(uint value) {
    const uint bits = floatBitsToUint(float(value) * uintBitsToFloat(0x37800080u));
    if (bits == 0u) return 0u;
    if ((bits >> 23u) >= 127u) return 0xffffffu;
    return roundedShift(0x800000u | (bits & 0x7fffffu), 0xffffffu, 150u - (bits >> 23u));
}
void main() {
    const uint i = uint(gl_FragCoord.x);
    encoded[i] = d16ToD24(inputs[i]);
}
