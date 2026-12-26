# HELD: second look 27 Dec or later. Not on the page.
Need: agc_driver_draw_allocations fails on main for anyone building with libstdc++ 13. Nobody named is waiting; not known whether CI hits it (its compiler version and result not seen).
Before use: re-run on that day's main; search again (try_emplace, keptOwners, draw_allocations); check whether #29076 / GabbeHags changed the line; prefer a PR once a slot is free, an issue only if none is.

Title: AGC: agc_driver_draw_allocations fails on main since #27343 (44 allocations per draw, ceiling 42)

`agc_driver_draw_allocations` fails on main 7a80591 with GCC 13.3 (libstdc++ 13):

`draw allocations [recipe auto draw]: call sites allocate 44 times on every warmed draw, more than the 42 this shape makes`

It passes on d666249 and fails from 56831c3, the merge of #27343. That PR turned `keptOwners` from a set into a map, and `Recorder::KeepBytes` now calls `keptOwners.emplace(owner, bytes)`. libstdc++ 13 allocates the node before it looks the key up, so each owner the batch already counts costs an allocation and a free. The four extra allocations per draw are 24 bytes each.

`try_emplace` looks the key up first. With that one word changed the shape makes 40 allocations, and the 30 allocation, kept-bytes, storage-cache and recorder tests I ran pass on lavapipe 25.2.8, 26.0.8 and 26.2.6 (without it, this one test fails on all three): <fork commit link>

AI-assisted: yes.
