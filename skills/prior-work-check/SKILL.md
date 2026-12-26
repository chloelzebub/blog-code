---
name: prior-work-check
description: Use before a write-up names a method, says "I propose" or "new", or cites papers for background. Find the relatives of the idea, cite only what was actually read, and match the strength of each sentence to how the source was read.
---

# Prior-work check

Source: the literature rails used for the "Math at the bench" posts (Chloe George),
https://github.com/chloelzebub/blog-code. License: MIT.

## What this file is

A working aid, not a product. It is for a short, honest background section in a post or a methods note, not a
systematic review, and it does not replace the author reading the papers the argument leans on. The author
decides what to cite and what to claim.

## 1. Break the idea into parts

Write the method as three to five ingredients in plain words, without its name. Search for each
ingredient under the names other fields would use. A new name rarely means a new idea; the same
construction often exists in statistics, hydrology, ecology or control under a different word.

## 2. Identifiers come from sources, never from memory

- Take every DOI, PMID or arXiv ID from a search result or from the paper itself.
- Resolve each one (Crossref or the publisher) and compare the returned title, first author and year
  with the paper you mean. A mismatch counts as not found. A DOI found by searching a registry by title
  is resolved once those three match; a DOI seen on a web page still needs the lookup.
- If an identifier cannot be resolved, do not cite the paper yet. Name it to the author as unresolved.
- Never invent a BibTeX key or fill in missing bibliographic fields (authors, volume, pages, year) from memory.
- Check for retraction or correction notices on papers the argument leans on.
- Prefer free, paper-length sources, so the author can check each one.

## 3. Mark how each paper was read

Keep one line per paper: full text, preprint, abstract only, or summary by a tool. Carry that mark
into your notes and tell the author. Never let an abstract pass as a full read.

## 4. Match the sentence to the reading

| How it was read | What you may write |
|---|---|
| Full text, quote and page or section recorded | a specific claim about what the paper did or found |
| Abstract only | a pointer: the paper is about this topic |
| A tool's summary, of the abstract or of the full text | a pointer only; no number or finding until it is seen in the paper's own text |
| Title or snippet only | nothing; read more or leave it out |

A paper known by title only may be given to the author as a lead, marked as not yet citable. It does not go
into the write-up, and a line of work is named in the novelty sentence only when at least one paper from it
has been read to abstract level.

A pointer sentence names the line of work and cites it ("libraries of alternative mechanistic models
[Author Year]"). A claim sentence says what was found, and needs the quote.

## 5. Cards for claims

For every claim sentence, keep a card: the claim, the exact supporting quote, the page (or section and paragraph for unpaginated HTML), and the file it
was checked against. If the file is a preprint and the citation is the published version, say so.

## 6. Decide what the write-up may say about novelty

- Parts exist, combination not found: "none of the pieces are new", name the relatives, then say what
  the arrangement adds.
- The same method exists under another name: use that name and cite it.
- Not searched well enough to tell: say what was searched. A topic search cannot show that nothing exists.

When the search budget is small, say what it was. Spend it first on the ingredient the novelty claim rests on
and on the author's own field, where a missed neighbor costs the most.

## 7. Tell the author what is still open

List papers cited but not read in full, identifiers that did not resolve, and searches not run
(citation graph, preprint servers, a field's own journals).

### Filled card for an unpaginated source

- Claim. RStan computes bulk effective sample size from rank-normalized draws.
- Evidence. “using rank normalized draws”
- Location. [RStan 2.32.7, Rhat](https://mc-stan.org/rstan/reference/Rhat.html), **Value**,
  paragraph beginning “The `ess_bulk` function”. Full documentation page.
- Limit. This supports the description of that function. It cannot establish convergence of my chains.

**Identifier check.** Suppose a draft cites Bergstrand and Karlsson’s 2009 paper on handling
below-limit data as `10.1208/s12248-011-9255-z`. The [record](https://pmc.ncbi.nlm.nih.gov/articles/PMC3085712/)
is a 2011 paper on prediction-corrected visual predictive checks. Reject the pairing even though the
identifier resolves. The [2009 record](https://pubmed.ncbi.nlm.nih.gov/19452283/) gives
`10.1208/s12248-009-9112-5`. Checking the identity of a paper still leaves the claim to verify.

## Where this breaks

- It finds relatives a keyword can reach. Work under an unfamiliar name, or in a field you did not think
  to search, will be missed.
- One pass is not exhaustive. In the known-answer test two assistants with this file found different
  relatives (three and five of seven). A second pass with different search words finds more.
- A tool's summary of a paper can drop conditions and numbers. Do not report a number you did not see
  in the paper's own text.

## Trials

- Known-answer test, 2026-12-24 (validation/KNOWN_ANSWER_TEST.md, in the validation folder beside this file):
  two assistants given only this file, web
  access and a plain-words description of a method whose relatives were already known. Together they found
  six of seven known lines of work and one that was not on the list; alone they found three and five. Both marked
  every paper by how it was read and wrote a novelty sentence inside what those readings support. Both missed
  one known relative. One case, a budget of about a dozen searches each, and not every identifier could be
  checked afterwards.
