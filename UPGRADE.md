# Upgrading an existing wiki

Current template version: **1.1.5**.

This file is for wikis created from an older copy of the template. A wiki initialized from the current template is
already current and needs none of this.

## How to tell

`wiki lint` compares the `<!-- template-version: X.Y.Z -->` marker at the top of `AGENTS.md` with the version
shipped by the lint tool. It never edits anything; it only reports what is out of date.

- `template-version-missing` — the wiki predates version markers. Treat it as 1.0.0 and follow the migration below.
- `template-version-old` — the wiki is older than the tools. Copy the kernel files named in the migration and run
  the steps.
- `template-tools-old` — the wiki declares a newer template than its tools. Update `wiki/tools/` from the template.
- `system-map-missing`, `system-map-no-meta`, `system-map-broken-link`, `system-map-incomplete` — the service map
  needs to be copied, tagged, repaired, or given links to the wiki's service files.
- `kernel-local-modification`, `kernel-file-missing`, `kernel-manifest-missing`, `kernel-manifest-version`,
  `kernel-manifest-invalid` — the kernel baseline check found a difference, or there is no usable baseline; see
  "Local patches" below.

`wiki/agents/wiki-keeper.prompt.md` tells the keeper to read this file when any of these warnings appears.

## Local patches

A live wiki may carry intentional local changes to kernel files, not just an older version. The version marker does
not detect those. Before replacing any kernel file, compare the current file with the incoming template version; use
`git diff` where possible, otherwise save a copy first. Do not treat "kernel" as "safe to overwrite".

Since 1.1.2, `wiki/tools/TEMPLATE_MANIFEST.json` stores SHA-256 hashes of the kernel files: the contract, bootstrap,
the two agent prompts, and the tools plus their README. It does not include READMEs, `UPGRADE.md`, `wiki/SYSTEM.md`
(which has domain links), templates, or executables; differences there are expected. `wiki lint` reports
`kernel-local-modification` for files that differ from the baseline, and `kernel-file-missing` /
`kernel-manifest-*` when the baseline itself is incomplete. These are review warnings: a deliberate local patch is
kept and, if it is generally useful, moved upstream. They are not an order to overwrite the file.

Wikis older than 1.1.2 have no manifest, so their lint cannot detect local patches yet. For the first upgrade to
1.1.2, compare by hand or with git before copying.

## Kernel and domain

The template's kernel is domain-agnostic and can be replaced from a newer template: `AGENTS.md`, `BOOTSTRAP.md`,
the two prompts in `wiki/agents/`, the tools and their README in `wiki/tools/` (not `executables/`), and the service
map `wiki/SYSTEM.md`. A wiki may add its own prompts, templates, tools, and executables; keep those.

Domain content must never be overwritten from the template: `wiki/PROFILE.md`, `wiki/pages/`, `wiki/index.md`,
`wiki/log.md`, `wiki/index/`, `wiki/logs/`, `raw/`, `scratch/`, and `wiki/templates/` (the user owns template
changes). Do not copy the whole template over a live wiki.

## 1.0.0 → 1.1.0 — subject tags and the service map

This applies to wikis with no version marker, or with marker `1.0.0`.

What changed:

- Pages may carry optional `tags` in front-matter: emergent subject slugs, not evidence and not a template
  classification. Bootstrap does not ask for a subject list, and the default template grouping of `index.md` does not
  change.
- `wiki/SYSTEM.md` is the service map, tagged `meta`, with links to the kernel and domain service files. Scripts and
  other non-Markdown files join it through links from that map.
- `wiki lint` gains `tag_stats`, tag-format warnings, the template-version check, and service-map checks.
- `AGENTS.md`, `BOOTSTRAP.md`, the agent prompts, and the READMEs explain the new layer.

Steps:

1. From the current template, bring in the changed kernel files: `AGENTS.md` (with its `template-version: 1.1.0`
   marker), `BOOTSTRAP.md`, `wiki/agents/wiki-scribe.prompt.md`, `wiki/agents/wiki-keeper.prompt.md`,
   `wiki/tools/README.md`, and `wiki/tools/wiki_lint.py`. Add `UPGRADE.md` and `wiki/SYSTEM.md`. The READMEs are
   documentation and may be merged if this wiki keeps the generic copy.
2. Do not overwrite `wiki/PROFILE.md`, pages, catalogs, logs, registries, templates, `raw/`, `scratch/`, or
   `wiki/tools/executables/`.
3. In `wiki/SYSTEM.md`, keep the kernel links and add links to this wiki's extra service files: additional prompts
   under `wiki/agents/`, templates under `wiki/templates/` (for example `runbook.template.md`), tools, and files under
   `wiki/tools/executables/`. Lint lists unlinked files as `system-map-incomplete`.
4. Add subject tags to existing pages where a recurring subject is already visible. This is optional and emergent: a
   page may remain untagged, a tag must not be created for a one-off attribute, and `meta` is never a page tag. Use
   `tag_stats` in the lint report to see pages per tag, singleton tags, and untagged pages. For examples of the result,
   see the `example/books` and `example/it-infra` branches.
5. Run `wiki lint`. Clear the version and service-map warnings. At the end of this section `AGENTS.md` declares
   1.1.0; if the tools are newer, continue with the next section.

## 1.1.0 → 1.1.1 — lint read-only by default, optional-section count, Open Questions columns

Kernel bug fixes; no new files.

- `wiki/tools/wiki_lint.py` is read-only by default again. `--log` opts in to appending an event to
  `wiki/logs/agent.log.jsonl`; `--no-log` remains as a hidden compatibility flag. This makes the behavior match the
  contract and the tools README.
- The optional-section count now notices optional sections that contain content, so a filled `Sources` (runbook) or
  `Notes` (reference) is no longer reported as "never filled". False `demote-section` suggestions disappear.
- `wiki/agents/wiki-scribe.prompt.md` now names the five Open Questions columns
  `Detected | Category | Question | Source | Status`, matching `wiki/templates/open-questions.template.md`.
- `AGENTS.md`, `wiki/tools/README.md`, and `wiki/agents/wiki-keeper.prompt.md` document the read-only default and
  `--log`.

Steps:

1. Replace `wiki/tools/wiki_lint.py` with the current template's version. Bring in `AGENTS.md`,
   `wiki/agents/wiki-scribe.prompt.md`, `wiki/agents/wiki-keeper.prompt.md`, and `wiki/tools/README.md` if you keep
   those files in sync. `UPGRADE.md` and the READMEs are documentation.
2. Keep domain-specific files. If this wiki already has local fixes for `--log` or the optional-section count, the
   template version now contains the same behavior; replace the locally patched lint rather than merging both.
3. Run `wiki lint` (read-only by default). The version marker must now be 1.1.1 and the warnings clear.

## 1.1.1 → 1.1.2 — kernel manifest and local-patch detection

Adds `wiki/tools/TEMPLATE_MANIFEST.json` and the lint checks for local patches; no functional tool behavior changed.

Steps:

1. Before overwriting kernel files, record local modifications. A 1.1.1 wiki has no manifest yet: use `git diff` if
   the wiki is versioned, otherwise make a copy of the kernel files; lint cannot detect patches before the manifest
   exists.
2. Copy `wiki/tools/wiki_lint.py`, add `wiki/tools/TEMPLATE_MANIFEST.json`, and bring `AGENTS.md`, the two agent
   prompts, `wiki/tools/README.md`, and `UPGRADE.md` into sync. Link `TEMPLATE_MANIFEST.json` from `wiki/SYSTEM.md`
   (the template map already does; keep the wiki's domain links).
3. Re-apply any deliberate local patches. Run `wiki lint`; `kernel-local-modification` lists what still differs from
   the template baseline. Review each file: keep intentional patches, remove ones now covered by the template, or
   move a generally useful patch upstream. Expected version marker is 1.1.2.

## 1.1.2 → 1.1.3 — line-ending-independent kernel hashes and self-lint tests

Fixes a false `kernel-local-modification` warning for files that Git checks out with CRLF (notably
`wiki/tools/wiki.cmd`).

- Kernel hashes now normalize CRLF to LF for text files before hashing. A CRLF checkout on Windows and an LF checkout
  elsewhere produce the same hash.
- The template gains self-lint tests under `tests/` and a GitHub Actions workflow that runs them on Linux and Windows.
- The manifest is regenerated with the normalized hashing rule.

Steps:

1. Copy `wiki/tools/wiki_lint.py`, `wiki/tools/TEMPLATE_MANIFEST.json`, and `AGENTS.md` (version marker 1.1.3) from
   the current template. The manifest is now correct for either checkout ending.
2. Keep local patches and review `kernel-local-modification` warnings as before. If you had worked around the
   `wiki.cmd` warning in a local script, remove the workaround after updating.
3. Run `wiki lint`; the false `wiki.cmd` warning should disappear. Expected version marker is 1.1.3.

## 1.1.3 → 1.1.4 — manifest completeness and broader self-lint tests

Closes two review findings; no wiki-content changes.

- `wiki/tools/wiki_lint.py` now checks that the manifest's kernel key set matches the template's expected kernel list.
  Removing a kernel entry from the manifest can no longer silently hide that file from the baseline check; lint
  reports `kernel-manifest-incomplete`.
- The self-lint tests now cover `tag_stats`, `SYSTEM.md` checks, read-only lint by default, `--log`, an incomplete
  manifest, and the CRLF case.

Steps:

1. Copy `AGENTS.md` (version marker 1.1.4), `wiki/tools/wiki_lint.py`, and
   `wiki/tools/TEMPLATE_MANIFEST.json` from the current template.
2. If you maintain a local fork of the lint tool or the manifest, verify the manifest key set matches the kernel list
   before relying on its findings.
3. Run `wiki lint`; expected version marker is 1.1.4.

## 1.1.4 → 1.1.5 — domain executables are optional in the service map

Domain scripts no longer create mandatory map work.

- `wiki/SYSTEM.md` is still checked for the kernel service files under `wiki/agents/`, `wiki/templates/`, and
  `wiki/tools/`, but files under `wiki/tools/executables/` are excluded from the completeness requirement. Linking a
  domain executable from the map is allowed and still useful for visibility, but it is optional.
- No content needs to be removed: existing executable links remain valid.

Steps:

1. Copy `AGENTS.md` (version marker 1.1.5), `wiki/tools/wiki_lint.py`, `wiki/tools/README.md`, and
   `wiki/tools/TEMPLATE_MANIFEST.json` from the current template. `wiki/SYSTEM.md` is documentation and may be merged
   for the optional wording.
2. Run `wiki lint`; expected version marker is 1.1.5. Missing-links warnings for domain executables should disappear.

## For template maintainers

When releasing a template version:

1. Bump the marker at the top of `AGENTS.md` and `TEMPLATE_VERSION` in `wiki/tools/wiki_lint.py` together.
2. Add a migration section here: what changed, exactly which files to copy, what not to overwrite, and any manual
   step the agent must make (for example, adding domain links to `wiki/SYSTEM.md`).
3. Update `README.md` / `README.en.md` and the example branches only after the migration path is written.
4. Refresh `wiki/tools/TEMPLATE_MANIFEST.json`: bump `template_version` and recompute the SHA-256 hashes of the
   kernel files (the manifest does not hash itself). Run `wiki lint` on the template; it should report no kernel
   warnings.
5. Run `python -m unittest discover -s tests -v`. The tests simulate a CRLF checkout, detect a local kernel patch,
   and require the version marker, lint constant, and manifest to agree.
