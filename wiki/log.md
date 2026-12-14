# Wiki Log

Append-only timeline of operations, newest first. One block per operation:

```markdown
## [YYYY-MM-DD] <operation> | <title>

- operation: bootstrap | ingest | query | decision | lint | compact | exception
- inputs: ...
- outputs: ...
- notes: ...
```

An `exception` block records a rule the user deliberately set aside — its fields are defined in `AGENTS.md` §11, and
the authority rule behind it in §3.

<!-- The first block is written by BOOTSTRAP.md. -->
