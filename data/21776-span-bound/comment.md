@relativespace2K CodeRabbit's one finding in its review of #28866 (pullrequestreview-6187624929) is about this PR's lane-keyed table path, not about #28866's two commits, so here it is in case it's useful. I checked it, and it holds as a cost, not a correctness bug:

- `LaneRecords` reads at most `MaxKeys` (65,536) records, but leaves the table header's size at the heap V#'s `GetSize()` (stride × NumRecords).
- `ShaderResources::subscribeIndex` uses that size as the table's span. It subscribes every write block in it, or copies it (up to 64 MiB) to compare, and leaves the fast path when anything in it changes. So a write to an unrelated descriptor in a large heap counts as a change to the table, and a heap over 64 MiB is skipped by that check. `finishImageTables` also poisons the table (`HeapWritten`) when the dispatch writes anywhere in that span.
- The lane-keyed branch of `LookupTableWord` doesn't use the size fields.

A possible fix: bound the size to the end of the furthest record a key can select. Records that were unmapped at capture are included, so they stay watched. The base is unchanged.

```diff
         std::uint64_t high = 0;
+        std::uint64_t reach = 0;
         for (std::uint32_t record = 0; record < records.keys; record++) {
 ...
                 continue;
             }
+            reach = std::max(reach, tailByte + sizeof(std::uint32_t));
             const auto address = records.base + byte;
 ...
             records.readRanges.emplace_back(low, high - low);
         }
+        if (reach != 0u) records.size = std::min(records.size, reach);
```

As one commit on your head a18f8b8, with a check added to `verifyLaneImageTable`: https://github.com/Stan2032/AnyPS5-help-maybe/commit/ef185a790d5aaff64ae8734bd15100bed325d8d8

Tested on lavapipe (Mesa 25.2.8, LLVM 20.1.2):
- The new check (70,000-record heap, 65,536 keys) expects 2,097,152 bytes. Without the fix the header holds 2,240,000 and `agc_shader_bindless` fails; with it, it passes.
- `ctest -R '^agc_shader_|table|waterfall|disk_cache'`: 204 of 204 pass.
- `agc_driver_waterfall_images` with its 32-lane gate lowered, at 8 and 16 lanes, validation layer 1.4.363.1: passes with and without the fix, no `VUID-`.
- `check_conventions.py` passes.

I haven't measured a title, so I can't say how often this costs anything in practice. Your call whether it goes in this PR, a follow-up, or nowhere.

AI-assisted: yes.
