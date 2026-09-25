# Tools

`address-manifest.json` is the only prompt-facing disassembly index. Scripts should read the full disassembly locally and extract only requested address ranges.

Planned utilities:

- range extractor: address manifest -> bounded disassembly text;
- trace normalizer: JSONL -> stable ordinal/resource ordering;
- queue diff: compare two traces while ignoring raw pointers;
- frame pair checker: verify camera/animation/frame metadata before pixel diff.

No utility may silently convert an `INFERRED` claim into a native fact.
