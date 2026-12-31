// pipeline_cost: builds one compute pipeline from a SPIR-V module and prints how long vkCreateComputePipelines took
// and the process's peak RSS. The pipeline layout is reflected from the module's descriptor bindings, so it works on
// any recompiled AnyPS5 compute module. Use it with Mesa's drm-shim to measure RADV without an AMD GPU (see README).
//
// usage: pipeline_cost module.spv [-w SUBGROUP] [-s ID=VALUE]... [-p PUSH_BYTES] [-k]
//   -w  required subgroup size (default 32; 0 leaves it to the driver)
//   -s  specialization constant, repeatable (for example -s 8239=1 for StorePages)
//   -p  push constant bytes in the layout (default 256, capped at the device limit)
//   -k  keep the module as is; by default an OpSourceExtension with a random nonce is added so that a driver's own
//       shader cache (NVIDIA's, for one) cannot serve the pipeline from an earlier run
// Builds on Linux and, with build_pipeline_cost_windows.sh, as a Windows .exe that loads vulkan-1.dll.
// It enables every Vulkan 1.1-1.3 core feature the device has; a module that needs an extension feature beyond that
// fails to build.
#include <vulkan/vulkan.h>
#ifdef _WIN32
#include <windows.h>
#include <psapi.h>
#else
#include <sys/resource.h>
#endif
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iterator>
#include <map>
#include <random>
#include <string>
#include <vector>

#define CHECK(x) do { VkResult r_ = (x); if (r_ != VK_SUCCESS) { std::fprintf(stderr, "%s failed: %d\n", #x, r_); return 2; } } while (0)

namespace {

double MaxRssMiB() {
#ifdef _WIN32
    PROCESS_MEMORY_COUNTERS counters{};
    GetProcessMemoryInfo(GetCurrentProcess(), &counters, sizeof(counters));
    return counters.PeakWorkingSetSize / (1024.0 * 1024.0);
#else
    rusage usage{};
    getrusage(RUSAGE_SELF, &usage);
    return usage.ru_maxrss / 1024.0;
#endif
}

void AddNonce(std::vector<std::uint32_t>& words) {
    std::size_t at = 5;
    while (at < words.size() && (words[at] >> 16) != 0) {
        const std::uint32_t op = words[at] & 0xffff;
        if (op != 17 && op != 10 && op != 11 && op != 14 && op != 15 && op != 16 && op != 331) break;
        at += words[at] >> 16;
    }
    std::random_device device;
    const std::string text = "pipeline_cost nonce " + std::to_string(device()) + "-" + std::to_string(device());
    std::vector<std::uint32_t> instruction((text.size() + 4) / 4 + 1, 0u);
    std::memcpy(&instruction[1], text.data(), text.size());
    instruction[0] = (static_cast<std::uint32_t>(instruction.size()) << 16) | 4u;
    words.insert(words.begin() + static_cast<std::ptrdiff_t>(at), instruction.begin(), instruction.end());
}

struct Binding {
    VkDescriptorType type;
    std::uint32_t count;
};

bool Reflect(const std::vector<std::uint32_t>& words, std::map<std::uint32_t, std::map<std::uint32_t, Binding>>& layout) {
    std::map<std::uint32_t, std::uint32_t> set, binding, pointee, constants, element, length, sampled, dim;
    std::map<std::uint32_t, int> kind;
    std::map<std::uint32_t, bool> bufferBlock;
    struct Variable { std::uint32_t id, pointer, storage; };
    std::vector<Variable> variables;
    for (std::size_t at = 5; at < words.size() && (words[at] >> 16) != 0;) {
        const std::uint32_t count = words[at] >> 16, op = words[at] & 0xffff;
        const std::uint32_t* w = &words[at];
        if (op == 71 && count >= 4 && w[2] == 34) set[w[1]] = w[3];
        if (op == 71 && count >= 4 && w[2] == 33) binding[w[1]] = w[3];
        if (op == 71 && count >= 3 && w[2] == 3) bufferBlock[w[1]] = true;
        if (op == 43 && count >= 4) constants[w[2]] = w[3];
        if (op == 28) { element[w[1]] = w[2]; length[w[1]] = w[3]; kind[w[1]] = 1; }
        if (op == 29) { element[w[1]] = w[2]; kind[w[1]] = 2; }
        if (op == 25) { dim[w[1]] = w[3]; sampled[w[1]] = w[7]; kind[w[1]] = 3; }
        if (op == 27) kind[w[1]] = 4;
        if (op == 26) kind[w[1]] = 5;
        if (op == 5341) kind[w[1]] = 6;
        if (op == 32) pointee[w[1]] = w[3];
        if (op == 59) variables.push_back({w[2], w[1], w[3]});
        at += count;
    }
    for (const auto& variable : variables) {
        if (!set.count(variable.id) || !binding.count(variable.id)) continue;
        std::uint32_t type = pointee[variable.pointer];
        std::uint32_t count = 1;
        while (kind[type] == 1 || kind[type] == 2) {
            count *= kind[type] == 1 ? constants[length[type]] : 1024u;
            type = element[type];
        }
        VkDescriptorType descriptor;
        if (variable.storage == 12) descriptor = VK_DESCRIPTOR_TYPE_STORAGE_BUFFER;
        else if (variable.storage == 2) descriptor = bufferBlock[type] ? VK_DESCRIPTOR_TYPE_STORAGE_BUFFER : VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER;
        else if (kind[type] == 3 && dim[type] == 5) descriptor = sampled[type] == 2 ? VK_DESCRIPTOR_TYPE_STORAGE_TEXEL_BUFFER : VK_DESCRIPTOR_TYPE_UNIFORM_TEXEL_BUFFER;
        else if (kind[type] == 3) descriptor = sampled[type] == 2 ? VK_DESCRIPTOR_TYPE_STORAGE_IMAGE : VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE;
        else if (kind[type] == 4) descriptor = VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER;
        else if (kind[type] == 5) descriptor = VK_DESCRIPTOR_TYPE_SAMPLER;
        else {
            std::fprintf(stderr, "binding %u.%u has a resource type this tool does not map\n", set[variable.id], binding[variable.id]);
            return false;
        }
        layout[set[variable.id]][binding[variable.id]] = {descriptor, count};
    }
    return true;
}

}

int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: pipeline_cost module.spv [-w SUBGROUP] [-s ID=VALUE]... [-p PUSH_BYTES] [-k]\n"); return 1; }
    std::uint32_t subgroup = 32, pushBytes = 256;
    std::vector<VkSpecializationMapEntry> entries;
    std::vector<std::uint32_t> values;
    bool keep = false;
    for (int i = 2; i < argc; i += 2) {
        const std::string flag = argv[i];
        if (flag == "-k") { keep = true; --i; continue; }
        if (i + 1 >= argc) { std::fprintf(stderr, "%s wants a value\n", flag.c_str()); return 1; }
        if (flag == "-w") subgroup = static_cast<std::uint32_t>(std::atoi(argv[i + 1]));
        else if (flag == "-p") pushBytes = static_cast<std::uint32_t>(std::atoi(argv[i + 1]));
        else if (flag == "-s") {
            const std::string pair = argv[i + 1];
            const auto equals = pair.find('=');
            if (equals == std::string::npos) { std::fprintf(stderr, "-s wants ID=VALUE\n"); return 1; }
            entries.push_back({static_cast<std::uint32_t>(std::stoul(pair.substr(0, equals))), static_cast<std::uint32_t>(values.size() * 4u), 4u});
            values.push_back(static_cast<std::uint32_t>(std::stoul(pair.substr(equals + 1))));
        } else { std::fprintf(stderr, "unknown option %s\n", flag.c_str()); return 1; }
    }
    std::ifstream file(argv[1], std::ios::binary);
    std::vector<char> bytes((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    if (bytes.size() < 20 || bytes.size() % 4) { std::fprintf(stderr, "%s is not SPIR-V\n", argv[1]); return 1; }
    std::vector<std::uint32_t> words(bytes.size() / 4);
    std::memcpy(words.data(), bytes.data(), bytes.size());
    std::map<std::uint32_t, std::map<std::uint32_t, Binding>> reflected;
    if (!Reflect(words, reflected)) return 1;
    const std::size_t moduleWords = words.size();
    if (!keep) AddNonce(words);

    VkApplicationInfo app{VK_STRUCTURE_TYPE_APPLICATION_INFO};
    app.apiVersion = VK_API_VERSION_1_3;
    VkInstanceCreateInfo instanceInfo{VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO};
    instanceInfo.pApplicationInfo = &app;
    VkInstance instance;
    CHECK(vkCreateInstance(&instanceInfo, nullptr, &instance));
    std::uint32_t count = 0;
    vkEnumeratePhysicalDevices(instance, &count, nullptr);
    if (count == 0) { std::fprintf(stderr, "no Vulkan device\n"); return 2; }
    std::vector<VkPhysicalDevice> devices(count);
    vkEnumeratePhysicalDevices(instance, &count, devices.data());
    const VkPhysicalDevice physical = devices[0];
    VkPhysicalDeviceProperties properties;
    vkGetPhysicalDeviceProperties(physical, &properties);
    pushBytes = std::min(pushBytes, properties.limits.maxPushConstantsSize);

    VkPhysicalDeviceVulkan13Features f13{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_3_FEATURES};
    VkPhysicalDeviceVulkan12Features f12{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES};
    VkPhysicalDeviceVulkan11Features f11{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_1_FEATURES};
    VkPhysicalDeviceFeatures2 features{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2};
    VkPhysicalDevicePipelineExecutablePropertiesFeaturesKHR exec{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PIPELINE_EXECUTABLE_PROPERTIES_FEATURES_KHR};
    f13.pNext = &exec;
    f12.pNext = &f13;
    f11.pNext = &f12;
    features.pNext = &f11;
    vkGetPhysicalDeviceFeatures2(physical, &features);
    features.features.robustBufferAccess = VK_FALSE;
    const float priority = 1.0f;
    VkDeviceQueueCreateInfo queue{VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO};
    queue.queueFamilyIndex = 0;
    queue.queueCount = 1;
    queue.pQueuePriorities = &priority;
    VkDeviceCreateInfo deviceInfo{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO};
    deviceInfo.pNext = &features;
    const char* extension = VK_KHR_PIPELINE_EXECUTABLE_PROPERTIES_EXTENSION_NAME;
    deviceInfo.enabledExtensionCount = 1;
    deviceInfo.ppEnabledExtensionNames = &extension;
    deviceInfo.queueCreateInfoCount = 1;
    deviceInfo.pQueueCreateInfos = &queue;
    VkDevice device;
    CHECK(vkCreateDevice(physical, &deviceInfo, nullptr, &device));

    const std::uint32_t setCount = reflected.empty() ? 0u : reflected.rbegin()->first + 1u;
    std::vector<VkDescriptorSetLayout> setLayouts(setCount);
    for (std::uint32_t index = 0; index < setCount; ++index) {
        std::vector<VkDescriptorSetLayoutBinding> bindings;
        for (const auto& [number, binding] : reflected[index]) {
            VkDescriptorSetLayoutBinding entry{};
            entry.binding = number;
            entry.descriptorType = binding.type;
            entry.descriptorCount = binding.count;
            entry.stageFlags = VK_SHADER_STAGE_COMPUTE_BIT;
            bindings.push_back(entry);
        }
        VkDescriptorSetLayoutCreateInfo setInfo{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO};
        setInfo.bindingCount = static_cast<std::uint32_t>(bindings.size());
        setInfo.pBindings = bindings.data();
        CHECK(vkCreateDescriptorSetLayout(device, &setInfo, nullptr, &setLayouts[index]));
    }
    VkPushConstantRange push{VK_SHADER_STAGE_COMPUTE_BIT, 0, pushBytes};
    VkPipelineLayoutCreateInfo layoutInfo{VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO};
    layoutInfo.setLayoutCount = setCount;
    layoutInfo.pSetLayouts = setLayouts.data();
    layoutInfo.pushConstantRangeCount = pushBytes != 0 ? 1u : 0u;
    layoutInfo.pPushConstantRanges = &push;
    VkPipelineLayout layout;
    CHECK(vkCreatePipelineLayout(device, &layoutInfo, nullptr, &layout));

    VkShaderModuleCreateInfo moduleInfo{VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO};
    moduleInfo.codeSize = words.size() * 4u;
    moduleInfo.pCode = words.data();
    VkShaderModule module;
    CHECK(vkCreateShaderModule(device, &moduleInfo, nullptr, &module));

    VkSpecializationInfo spec{static_cast<std::uint32_t>(entries.size()), entries.data(), values.size() * 4u, values.data()};
    VkPipelineShaderStageRequiredSubgroupSizeCreateInfo required{VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_REQUIRED_SUBGROUP_SIZE_CREATE_INFO};
    required.requiredSubgroupSize = subgroup;
    VkComputePipelineCreateInfo pipelineInfo{VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO};
    pipelineInfo.flags = VK_PIPELINE_CREATE_CAPTURE_STATISTICS_BIT_KHR;
    pipelineInfo.stage.sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
    if (subgroup != 0) {
        pipelineInfo.stage.pNext = &required;
        pipelineInfo.stage.flags = VK_PIPELINE_SHADER_STAGE_CREATE_REQUIRE_FULL_SUBGROUPS_BIT;
    }
    pipelineInfo.stage.stage = VK_SHADER_STAGE_COMPUTE_BIT;
    pipelineInfo.stage.module = module;
    pipelineInfo.stage.pName = "main";
    pipelineInfo.stage.pSpecializationInfo = entries.empty() ? nullptr : &spec;
    pipelineInfo.layout = layout;
    const double rssBefore = MaxRssMiB();
    const auto start = std::chrono::steady_clock::now();
    VkPipeline pipeline;
    CHECK(vkCreateComputePipelines(device, VK_NULL_HANDLE, 1, &pipelineInfo, nullptr, &pipeline));
    const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count();
    std::printf("PIPELINE device=\"%s\" vendor=0x%04x driver=0x%08x api=0x%08x words=%zu create_ms=%.1f rss_before_mib=%.1f rss_peak_mib=%.1f\n", properties.deviceName, properties.vendorID, properties.driverVersion, properties.apiVersion, moduleWords, ms, rssBefore, MaxRssMiB());
    const auto getStats = reinterpret_cast<PFN_vkGetPipelineExecutableStatisticsKHR>(vkGetDeviceProcAddr(device, "vkGetPipelineExecutableStatisticsKHR"));
    VkPipelineExecutableInfoKHR which{VK_STRUCTURE_TYPE_PIPELINE_EXECUTABLE_INFO_KHR};
    which.pipeline = pipeline;
    std::uint32_t statCount = 0;
    getStats(device, &which, &statCount, nullptr);
    std::vector<VkPipelineExecutableStatisticKHR> stats(statCount, {VK_STRUCTURE_TYPE_PIPELINE_EXECUTABLE_STATISTIC_KHR});
    getStats(device, &which, &statCount, stats.data());
    for (const auto& stat : stats) std::printf("STAT %s=%llu\n", stat.name, static_cast<unsigned long long>(stat.value.u64));
    vkDestroyPipeline(device, pipeline, nullptr);
    vkDestroyShaderModule(device, module, nullptr);
    vkDestroyPipelineLayout(device, layout, nullptr);
    for (auto setLayout : setLayouts) vkDestroyDescriptorSetLayout(device, setLayout, nullptr);
    vkDestroyDevice(device, nullptr);
    vkDestroyInstance(instance, nullptr);
    return 0;
}
