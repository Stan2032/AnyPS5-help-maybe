#include "prx/libSceAgcDriver/Execution/include/VulkanDevice.hpp"
#include "prx/libSceAgcDriver/Graphics/include/Draw.hpp"
#include "prx/libSceAgcDriver/Graphics/include/TextureTiling.hpp"
#include "prx/libSceAgcDriver/Execution/include/ShaderMemory.hpp"
#include "Recompiler.hpp"
#include "VulkanTestDevice.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <span>
#include <string>
#include <vector>

namespace {

using AgcDriver::Graphics::Require;
using ShaderRecompiler::ShaderStage;

constexpr std::uint32_t Width = 64;
constexpr std::uint32_t Height = 16;
constexpr std::uint32_t Size = 16;
constexpr std::uint32_t Levels = 5;
constexpr std::uint32_t TiledSize = 256;
constexpr std::uint32_t TileR64KBX = 0x1b;
constexpr std::uint32_t MaxLod = 0xfffu;
constexpr std::uint32_t Format8888UNorm = 56;
constexpr std::uint32_t Type2D = 9;
constexpr std::size_t TiledTexelsAlignment = 65536;
alignas(256) std::array<std::byte, Width * Height * 4> Pixels{};
alignas(256) std::array<std::uint8_t, 16384> Texels{};
std::array<std::uint8_t, 0x60000 + TiledTexelsAlignment - 1> TiledTexelsStorage{};
std::uint8_t* TiledTexels = reinterpret_cast<std::uint8_t*>((reinterpret_cast<std::uintptr_t>(TiledTexelsStorage.data()) + TiledTexelsAlignment - 1) & ~(TiledTexelsAlignment - 1));

alignas(256) constexpr std::array<std::uint32_t, 6> VertexCode{
    0xe0382000, 0x80000005, 0xbf8c3f70, 0xf80008cf, 0x03020100, 0xbf810000,
};

alignas(256) constexpr std::array<std::uint32_t, 24> PixelCode{0xbefc0380u, 0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080100u, 0xfa0000a0u, 0xbf8c0000u, 0x7e0002f0u, 0x7e020280u, 0xbf068010u, 0xbf850003u, 0xf40c0203u, 0xfa000000u, 0xbf820002u, 0xf40c0202u, 0xfa000000u, 0xbf8c0000u, 0xf09c0f08u, 0x00a20000u, 0xbf8c0000u, 0xf800180fu, 0x03020100u, 0xbf810000u};
alignas(256) std::array<std::uint8_t, 256> TextureA{};
alignas(256) std::array<std::uint8_t, 256> TextureB{};
alignas(256) std::array<std::uint32_t, 64> Root{};


constexpr std::array<std::array<float, 4>, 3> Triangle{{{-1.0f, -1.0f, 0.5f, 1.0f}, {3.0f, -1.0f, 0.5f, 1.0f}, {-1.0f, 3.0f, 0.5f, 1.0f}}};

struct Case {
    std::uint32_t minLod;
    std::uint32_t baseLevel;
    float gradientLod;
    float clamp;
    std::uint32_t lastLevel = Levels - 1u;
    std::uint32_t maxMip = Levels - 1u;
    bool tiled = false;
};

constexpr std::array<Case, 14> Cases{{
    {0x200u, 0u, 2.75f, 1.0f},
    {0x200u, 0u, 3.75f, 0.0f},
    {0x200u, 0u, 0.75f, 0.0f},
    {0x300u, 0u, 1.75f, 2.0f},
    {0x200u, 1u, 2.75f, 0.0f},
    {0x2c0u, 1u, 0.25f, 0.0f},
    {0x100u, 0u, 0.75f, 0.0f},
    {0u, 0u, 0.75f, 2.0f},
    {0u, 0u, 3.75f, 1.0f},
    {0x400u, 3u, 0.25f, 0.0f, 4u, 2u, true},
    {0x300u, 3u, 0.25f, 0.0f, 4u, 2u, true},
    {0x400u, 0u, 0.25f, 0.0f, 4u, 2u},
    {0x500u, 1u, 0.25f, 0.0f, 4u, 3u},
    {0x400u, 0u, 0.25f, 0.0f, 2u, 4u},
}};

std::array<std::uint32_t, 4> BufferDescriptor(const void* data, std::uint32_t stride, std::uint32_t count) {
    const auto address = reinterpret_cast<std::uintptr_t>(data);
    return {static_cast<std::uint32_t>(address), static_cast<std::uint32_t>((address >> 32u) & 0xffffu) | (stride << 16u), count, 0x01016facu};
}

std::uint32_t SideOf(const Case& item) {
    return item.tiled ? TiledSize : Size;
}

std::array<std::uint32_t, 8> TextureDescriptor(const Case& item) {
    const auto side = SideOf(item);
    const auto address = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(item.tiled ? TiledTexels : Texels.data()));
    return {
        static_cast<std::uint32_t>(address >> 8u),
        static_cast<std::uint32_t>((address >> 40u) & 0xffu) | (item.minLod << 8u) | (Format8888UNorm << 20u) | (((side - 1u) & 3u) << 30u),
        ((side - 1u) >> 2u) | ((side - 1u) << 14u),
        0xfacu | (item.baseLevel << 12u) | (item.lastLevel << 16u) | ((item.tiled ? TileR64KBX : 0u) << 20u) | (Type2D << 28u),
        0u,
        item.maxMip << 4u,
        0u,
        0u,
    };
}

constexpr std::array<std::pair<std::uint32_t, std::uint32_t>, 3> TailSlots{{{2u, 0x8400u}, {3u, 0x4800u}, {4u, 0x800u}}};

std::uint32_t AllocatedLevels(const Case& item) {
    return item.baseLevel <= item.maxMip ? item.maxMip + 1u : item.lastLevel + 1u;
}

void FillTexture(const Case& item) {
    std::fill_n(TiledTexels, 0x60000, 0xeeu);
    for (const auto& [level, offset] : TailSlots) {
        TiledTexels[offset] = static_cast<std::uint8_t>(level);
        TiledTexels[offset + 3u] = 255u;
    }
    const auto levels = AllocatedLevels(item);
    const auto mips = AgcDriver::Graphics::ComputeMipLayout(AgcDriver::Graphics::TextureTileMode::kLinear, Format8888UNorm, Size, Size, levels);
    Require(AgcDriver::Graphics::ComputeSurfaceSize(mips, 1) <= Texels.size(), "image sample LOD clamp in a pixel shader: the mip chain does not fit the texel storage");
    Texels.fill(0xeeu);
    for (std::uint32_t level = 0; level < levels; ++level) {
        const auto& mip = mips[level];
        for (std::uint32_t y = 0; y < mip.height; ++y) {
            for (std::uint32_t x = 0; x < mip.width; ++x) {
                auto* texel = &Texels[mip.tiledOffset + static_cast<std::uint64_t>(y) * mip.pitchBytes + x * 4u];
                texel[0] = static_cast<std::uint8_t>(level);
                texel[1] = static_cast<std::uint8_t>(x);
                texel[2] = static_cast<std::uint8_t>(y);
                texel[3] = 255u;
            }
        }
    }
}

std::uint32_t ExpectedLevel(const Case& item) {
    const auto viewLast = item.baseLevel <= item.maxMip ? std::min(item.lastLevel, item.maxMip) : item.lastLevel;
    const auto last = std::max(viewLast, item.baseLevel) - item.baseLevel;
    const auto view = item.minLod > item.baseLevel * 256u ? static_cast<float>(std::min(item.minLod - item.baseLevel * 256u, last * 256u)) / 256.0f : 0.0f;
    const auto lod = std::min(std::max({item.gradientLod, item.clamp, view, 0.0f}), static_cast<float>(MaxLod) / 256.0f);
    return std::min(static_cast<std::uint32_t>(std::ceil(lod + 0.5f)) - 1u, last) + item.baseLevel;
}

std::array<std::uint32_t, 8> Plain(const std::array<std::uint8_t, 256>& texture) {
    const auto address = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(texture.data()));
    return {static_cast<std::uint32_t>(address >> 8u), static_cast<std::uint32_t>((address >> 40u) & 0xffu) | (Format8888UNorm << 20u) | (3u << 30u), 3u << 14u, 0xfacu | (Type2D << 28u)};
}

std::uint64_t Draw(AgcDriver::VulkanDevice& device, std::uint32_t selector, std::uint32_t nullPaths) {
    TextureA.fill(0xffu); TextureB.fill(0x80u); Root = {};
    const auto one = Plain(TextureA); const auto two = Plain(TextureB);
    std::copy(one.begin(), one.end(), Root.begin()); std::copy(two.begin(), two.end(), Root.begin() + 24);
    Root[20] = selector;
    for (std::uint32_t path = 0; path < 2u; path++) {
        const auto address = (nullPaths >> path & 1u) != 0u ? std::uint64_t{0} : static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(Root.data() + path * 24u));
        Root[40 + path * 2] = static_cast<std::uint32_t>(address); Root[41 + path * 2] = static_cast<std::uint32_t>(address >> 32u);
    }
    const auto& target = device.Target();
    Pixels.fill(std::byte{0});

    std::vector<std::uint32_t> vertexUserData(4, 0u);
    const auto vertexBuffer = BufferDescriptor(Triangle.data(), 16u, static_cast<std::uint32_t>(Triangle.size()));
    std::copy(vertexBuffer.begin(), vertexBuffer.end(), vertexUserData.begin());
    const std::array<ShaderRecompiler::MemoryRegion, 1> vertexMemory{{{reinterpret_cast<std::uintptr_t>(VertexCode.data()), std::as_bytes(std::span(VertexCode))}}};
    ShaderRecompiler::RecompileRequest vertex{
        {ShaderStage::Vertex, reinterpret_cast<std::uintptr_t>(VertexCode.data()), VertexCode, 0, {}},
        {64, 0, vertexUserData, std::nullopt, std::nullopt, ShaderRecompiler::ShaderVertexStageInfo{}, vertexMemory},
        target,
        {0, 0, 0, 64}
    };
    vertex.useCache = false;
    const auto vertexResult = ShaderRecompiler::Recompile(vertex);
    const auto vertexPush = static_cast<std::uint32_t>(vertexResult.pushConstants.size());

    ShaderRecompiler::ShaderPixelStageInfo pixel{};
    pixel.wave32 = false;
    pixel.targetOutputMode[0] = 9;
    pixel.targetExportMapping.fill(0xe4u);
    const auto root = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(Root.data()));
    std::vector<std::uint32_t> pixelUserData{static_cast<std::uint32_t>(root), static_cast<std::uint32_t>(root >> 32u)};
    const std::span<const std::uint32_t> pixelCode(PixelCode);
    ShaderRecompiler::RecompileRequest fragment{
        {ShaderStage::Fragment, reinterpret_cast<std::uintptr_t>(pixelCode.data()), pixelCode, 0, {}},
        {64, 0, pixelUserData, std::nullopt, pixel, std::nullopt, {}},
        target,
        PixelPushLayout(vertexPush, target)
    };
    AgcDriver::ShaderMemory memory({});
    const auto capture = memory.Capture(fragment);
    const auto regions = memory.Regions();
    fragment.context.memory = regions;
    const auto pixelShared = ShaderRecompiler::Recompile(fragment, *capture); const auto& pixelResult = *pixelShared;
    const std::array<AgcDriver::Graphics::CompiledShader, 2> shaders{{
        {ShaderStage::Vertex, &vertexResult, 0},
        {ShaderStage::Fragment, &pixelResult, PixelPushOffset(vertexPush, target)}
    }};

    AgcDriver::Graphics::State state{};
    state.stages = {AgcDriver::Graphics::ShaderPath::Vertex, 0u, 64u, 64u, std::nullopt, std::nullopt};
    state.color = {reinterpret_cast<std::uintptr_t>(Pixels.data()), {Width, Height}, VK_FORMAT_R8G8B8A8_UNORM, Pixels.size(), 0xe4u};
    state.colors = {state.color};
    state.hasColorTarget = true;
    state.renderExtent = {Width, Height};
    state.topology = VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST;
    state.viewport = {0, static_cast<float>(Height), static_cast<float>(Width), -static_cast<float>(Height), 0, 1};
    state.negativeOneToOne = false;
    state.scissor = {{0, 0}, {Width, Height}};
    state.cullMode = VK_CULL_MODE_NONE;
    state.frontFace = VK_FRONT_FACE_COUNTER_CLOCKWISE;
    state.blend.colorWriteMask = 15;
    state.blends = {state.blend};
    state.blendConstants = {};
    const AgcDriver::Pm4::DrawParameters draw{0, static_cast<std::uint32_t>(Triangle.size()), 0, 1, 0, false};
    device.Draw(state, draw, shaders);
    device.WaitIdle();
    return pixelResult.variantId;
}

}

int main() {
    try {
        const auto device = OpenVulkanTestDevice();
        if (!device) return VulkanTestSkipped;
        for (std::uint32_t selector = 0; selector < 2u; selector++) {
            for (std::uint32_t nulls = 0; nulls < 4u; nulls++) {
                std::fflush(stdout); std::fflush(stderr);
                std::string failure = "none";
                try { Draw(*device, selector, nulls); } catch (const std::exception& error) { failure = error.what(); }
                try { device->WaitIdle(); } catch (const std::exception& error) { failure += std::string(" + ") + error.what(); }
                std::fflush(stderr);
                std::uint32_t right = 0, zero = 0, other = 0;
                for (std::uint32_t i = 0; i < Width * Height; i++) {
                    const auto value = std::to_integer<std::uint32_t>(Pixels[i * 4u]);
                    if (value == (selector == 0u ? 0xffu : 0x80u)) right++; else if (value == 0u) zero++; else other++;
                }
                std::printf("PIXEL path %u taken, null pointers %s%s: right %u zero %u other %u, reported: %s\n", selector, nulls & 1u ? "A" : "-", nulls & 2u ? "B" : "-", right, zero, other, failure.c_str());
            }
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
