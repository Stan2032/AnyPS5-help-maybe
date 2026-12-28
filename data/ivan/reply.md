@IvanFogel Yes, that order works for me, and thanks for offering to carry it over.

- The extra column check in `sameColumns` is `sharedMode`. It comes from #21776, which this PR contains, so `ResolutionColumn::Matches` in #30737 would need to hold and compare that field as well.
- This PR cannot merge before #21776, so the order would be #21776, #28866, then #30737 and #30801. If yours are ready sooner, don't wait for me: I will adapt #28866 instead.

AI-assisted: yes.
