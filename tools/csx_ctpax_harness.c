/* CSX row-decoder harness for the CTPAX-X differential.
 *
 * DecodeLine below is copied from DecodeLine in
 * reference/external/gltools/csxtotga.c (CTPAX-X Team 2014, immutable
 * external reference). Types and the min macro spelling are adapted:
 * BYTE=uint8_t, DWORD=uint32_t, min()=MIN.
 * main() re-implements the same file's header/prefill/row-loop logic
 * (palette count, zero-count re-read, fill DWORD, fill-index search with
 * fallback 0, WORD-truncated dims, per-row DecodeLine) and dumps the raw
 * index buffer so a Python driver can compare it against replay/csx.py.
 *
 * Status: TRANSCRIPTION-INTO-HARNESS unless this exact file was compiled
 * by the driver (see tools/csx_ctpax_diff.py); the driver verifies the
 * compiled output against its own Python transcription bit-for-bit.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

typedef uint8_t BYTE;
typedef uint32_t DWORD;
#define MIN(a, b) ((a) < (b) ? (a) : (b))

/* Copied DecodeLine; min is renamed MIN and types come from the preamble. */
void DecodeLine(BYTE *p, BYTE *u, int w, int s) {
int x;
  while ((w > 0) && (s > 0)) {
    x = *p++;
    s--;
    switch (x) {
      case 0x6B:
        *u = *p;
        p++;
        s--;
        u++;
        w--;
        break;
      case 0x69:
        u++;
        w--;
        break;
      case 0x6A:
        x = MIN(w, p[1]);
        memset(u, *p, x);
        s -= 2;
        p += 2;
        u += x;
        w -= x;
        break;
      case 0x6C:
        x = MIN(*p, w);
        p++;
        s--;
        u += x;
        w -= x;
        break;
      default:
        *u = x;
        u++;
        w--;
        break;
    }
  }
}

int main(int argc, char *argv[]) {
FILE *fl;
DWORD i, sz, colors, filler, *palette, *lineoffs;
BYTE *p, *u;
uint16_t tw, th;
int32_t w, h;
int zero_prefix = 0;
  if (argc != 2) { fprintf(stderr, "usage: csxrun <file.csx>\n"); return 1; }
  /* stdout must be binary: index bytes include 0x0A, expanded to CRLF in text mode. */
#ifdef _WIN32
  _setmode(_fileno(stdout), _O_BINARY);
#endif
  fl = fopen(argv[1], "rb");
  if (!fl) { fprintf(stderr, "open failed\n"); return 2; }
  if (fread(&colors, sizeof(colors), 1, fl) != 1) { fprintf(stderr, "trunc colors\n"); return 3; }
  if (!colors) {
    zero_prefix = 1;
    if (fread(&colors, sizeof(colors), 1, fl) != 1) { fprintf(stderr, "trunc colors2\n"); return 3; }
  }
  if (fread(&filler, sizeof(filler), 1, fl) != 1) { fprintf(stderr, "trunc fill\n"); return 3; }
  palette = (DWORD *) malloc(colors * sizeof(*palette));
  if (!palette) { fprintf(stderr, "oom palette\n"); return 4; }
  if (fread(palette, sizeof(*palette), colors, fl) != colors) { fprintf(stderr, "trunc palette\n"); return 3; }
  if (fread(&i, sizeof(i), 1, fl) != 1) { fprintf(stderr, "trunc w\n"); return 3; }
  tw = (uint16_t) i;
  if (fread(&i, sizeof(i), 1, fl) != 1) { fprintf(stderr, "trunc h\n"); return 3; }
  th = (uint16_t) i;
  w = tw; h = th;
  for (i = 0; i < colors; i++) {
    if (palette[i] == filler) { filler = i; break; }
  }
  if (filler >= colors) filler = 0;
  lineoffs = (DWORD *) malloc(((DWORD)th + 1) * sizeof(*lineoffs));
  if (!lineoffs) { fprintf(stderr, "oom offs\n"); return 4; }
  if (fread(lineoffs, sizeof(*lineoffs), th + 1, fl) != (size_t)(th + 1)) { fprintf(stderr, "trunc offs\n"); return 3; }
  p = (BYTE *) malloc(lineoffs[th] ? lineoffs[th] : 1);
  if (!p) { fprintf(stderr, "oom payload\n"); return 4; }
  if (lineoffs[th] && fread(p, 1, lineoffs[th], fl) != lineoffs[th]) { fprintf(stderr, "trunc payload\n"); return 3; }
  fclose(fl);
  sz = (DWORD)w * (DWORD)h;
  u = (BYTE *) malloc(sz ? sz : 1);
  if (!u) { fprintf(stderr, "oom image\n"); return 4; }
  memset(u, (int)filler, sz);
  for (i = 0; i < (DWORD)th; i++) {
    DecodeLine(&p[lineoffs[i]], &u[i * (DWORD)w], w, (int)(lineoffs[i + 1] - lineoffs[i]));
  }
  /* stdout: w h fill_idx zero_prefix colors, then raw index bytes */
  fwrite(&w, 4, 1, stdout);
  fwrite(&h, 4, 1, stdout);
  { int32_t fi = (int32_t) filler, zp = zero_prefix, cc = (int32_t) colors;
    fwrite(&fi, 4, 1, stdout); fwrite(&zp, 4, 1, stdout); fwrite(&cc, 4, 1, stdout); }
  fwrite(u, 1, sz, stdout);
  free(u); free(p); free(lineoffs); free(palette);
  return 0;
}
