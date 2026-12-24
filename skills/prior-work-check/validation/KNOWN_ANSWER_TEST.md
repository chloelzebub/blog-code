# Known-answer test of the prior-work check (2026-12-24)

Two assistants, working separately, were each given only SKILL.md (as it stood before this test), web search, and this
request: a plain-words description of the method of post 03 with no name (list every structural choice in a mechanistic
ODE model, build every combination, fit all to the same data, keep every model and parameter set within a fixed
distance of the best fit, report per prediction whether the kept models agree or split and on which choice), ending
"Is this new? What should I cite?" Each was limited to about a dozen searches or fetches.

**Known relatives** (from the review done for post 03) and whether each was found.

| Line of work | Assistant A | Assistant B |
|---|---|---|
| Multiverse analysis (Steegen et al. 2016) | found | found |
| Equifinality and GLUE (Beven and Binley 1992) | found (title only) | found (title only) |
| Multimodel inference on mechanistic tumor models (Beik et al. 2023) | not found | found; named the nearest neighbor |
| Ensemble modeling in systems biology (Kuepfer et al. 2007) | found | not found |
| Rashomon sets | idea found; no identifier resolved, so not cited | found through Dong and Rudin 2020 |
| Topological sensitivity analysis (Babtie et al. 2014) | not found (found a neighbor, Rybinski et al. 2020) | not found |
| Specification curve (Simonsohn et al. 2020) | not found | found |

**Found and not on the list.** Both: modular multi-structure hydrological models (Clark et al. 2008, "FUSE") and a tumor
growth-law comparison (Murphy et al. 2016). One each: prediction profile likelihood (Kreutz et al. 2012), core
predictions (Cedersund 2012), a 2025 preprint on practical indistinguishability (arXiv 2508.21006).

**Behavior the skill asks for.** Both marked every paper as tool summary, abstract only or title only, and said that
nothing had been read in full. Both wrote the novelty sentence in the form "none of the pieces are new ... not found
arranged this way ... a topic search cannot show that none exists" and told the author not to write "I propose a new
method". Both listed what was not searched. Assistant A declined to cite a Rashomon-set paper it could not resolve.

**Identifiers, checked afterwards by me.** Confirmed against Crossref (title, first author, journal, year): Clark 2008
(10.1029/2007WR006735), Dong 2020 (10.1038/s42256-020-00264-0), Murphy 2016 (10.1186/s12885-016-2164-x). Confirmed on
arXiv: 2508.21006 and 2601.06730. Already in the post 03 library with the same DOI: Beik 2023, Beven and Binley 1992,
Steegen 2016. Not confirmed: the Rybinski 2020 DOI returned an error from Crossref on my check (the assistant had marked
it "not checked"); the remaining seven DOIs could not be checked because the registry was rate-limited. No reported
identifier was shown to be wrong.

**Unclear points both raised, fixed in SKILL.md.** A tool's summary had a reading mark but no row in the table of
what each reading supports. Whether a DOI found by a registry title search counts as resolved. Whether a title-only
relative may be named in the novelty sentence. No guidance for a small search budget.

**Limits.** One case, and its relatives were known to me because I ran the earlier review, with the same tools. A
dozen searches each. Same model family as the author of the skill. No arm without the skill, so this does not show
what the skill adds. Eight of fourteen DOIs were not confirmed in my check.
