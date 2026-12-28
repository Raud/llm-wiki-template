---
tags: [meta]
---

# System map

This is the service map for this wiki template, not a knowledge page. It is outside the page checks and is never
evidence. It carries the fixed `meta` tag and links the template's support files so they stay one group beside the
knowledge pages.

## Contract and entry points

- [AGENTS.md](../AGENTS.md) — the domain-agnostic operating contract.
- [BOOTSTRAP.md](../BOOTSTRAP.md) — the initialization prompt.
- [UPGRADE.md](../UPGRADE.md) — how older wikis move to the current template version.
- [README.md](../README.md) and [README.en.md](../README.en.md) — the overview in Russian and English.
- [LICENSE](../LICENSE).

## Wiki profile and catalog

- [wiki/PROFILE.md](PROFILE.md) — domain profile, the only domain-specific file.
- [wiki/index.md](index.md) — the curated catalog of pages.
- [wiki/log.md](log.md) — the append-only operation timeline.

## Agents

- [wiki-scribe](agents/wiki-scribe.prompt.md) — ingest, query, page writing, tag assignment, gap detection.
- [wiki-keeper](agents/wiki-keeper.prompt.md) — lint, index integrity, cross-links, tag hygiene, source compaction,
  template suggestions.

## Templates

- [concept](templates/concept.template.md)
- [howto](templates/howto.template.md)
- [reference](templates/reference.template.md)
- [open-questions](templates/open-questions.template.md)
- [glossary](templates/glossary.template.md)

## Tools

- [wiki/tools/README.md](tools/README.md) — how the tools work and what lint checks.
- [wiki.cmd](tools/wiki.cmd), [wiki.sh](tools/wiki.sh), [wiki.py](tools/wiki.py) — launcher and dispatcher.
- [wiki_lint.py](tools/wiki_lint.py) — read-only checker; its report includes `tag_stats`.
- [wiki_norm.py](tools/wiki_norm.py) — registry formatter.
- [wiki_jsonl.py](tools/wiki_jsonl.py) — the shared canonical JSONL definition.
- [TEMPLATE_MANIFEST.json](tools/TEMPLATE_MANIFEST.json) — SHA-256 baseline of the kernel files for local-patch
  detection.

Domain executable files live under `wiki/tools/executables/` when the domain needs them. Add links to them here when
they are created, so they join this map rather than becoming unlinked attachments.

## Registries and logs

- [index.jsonl](index/index.jsonl) — the fact registry.
- [sources.jsonl](index/sources.jsonl) — the source registry.
- [decisions.jsonl](index/decisions.jsonl) — source-compaction decisions.
- [agent.log.jsonl](logs/agent.log.jsonl) — the machine log.

`raw/` (evidence) and `scratch/` (transient workspace) are deliberately not part of this support map. Keep this map
current when support files are added or removed.
