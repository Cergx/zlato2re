# External reference material

These sources are research references only and are NOT authoritative.

## legacy-ts-parsers
Old TypeScript parsers from a previous GoldenLand 2 project.
They worked reasonably well in practice, but their correctness was not formally proven.

## goldenland-file-formats-gl1
Source:
https://github.com/AlexKimov/goldenland-file-formats

Targets GoldenLand 1 / Златогорье 1.
Potentially useful for engine ancestry, graphics concepts, map/resource layouts,
RLE, rendering and DirectDraw behaviour.
NOT evidence that GoldenLand 2 uses the same format.

## csharp-goldenland2-decoding
Source:
https://github.com/devion-user/csharp-goldenland2-decoding

Targets GoldenLand 2.
Contains source for PAK, CSX, SDB and other decoding work.

IMPORTANT:
Its README links to the Cergx TypeScript parser implementation.
Therefore the C# and legacy TypeScript implementations MUST NOT be treated as
independent corroborating sources.