#include <stdio.h>
#include <stdlib.h>
#include <malloc.h>
#include <strings.h>
#include <windows.h>

#ifdef GCC32HACK
#include "win32gcc.h"

void *memset(void *s, int c, size_t n) {
BYTE *b;
  for (b = s; n > 0; n--, b++) {
    *b = c;
  }
  return(s);
}
#endif

#pragma pack (1)

typedef struct {
  BYTE IDLength;
  BYTE ColorMapType;
  BYTE ImageType;
  WORD CMapStart;
  WORD CMapLength;
  BYTE CMapDepth;
  WORD XOffset;
  WORD YOffset;
  WORD Width;
  WORD Height;
  BYTE PixelDepth;
  BYTE ImageDescriptor;
} tga_head;

/*
  GoldenLand.ini -> r_windowed 1
  GoldenLand.exe (v1.3) -> sub_4057BC
*/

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
        x = min(w, p[1]);
        memset(u, *p, x);
        s -= 2;
        p += 2;
        u += x;
        w -= x;
        break;
      case 0x6C:
        x = min(*p, w);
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

char *nameonly(char *s) {
char *r;
  r = s;
  r--;
  for (; *s; s++) {
    r = ((*s == '/') || (*s == '\\')) ? s : r;
  }
  r++;
  return(r);
}

/*
  «латогорье (RU) -> Heath: The Unchosen Path (EN)
  «латогорье 2 (RU) -> GoldenLand (EN)
*/
int main(int argc, char *argv[]) {
FILE *fl;
DWORD i, sz, colors, filler, *palette, *lineoffs;
tga_head th;
BYTE *p, *u;
char *s;
  printf("GoldenLand .CSX to .TGA image converter\n(c) CTPAX-X Team 2014\nhttp://www.CTPAX-X.org/\n\n");
  if (argc != 2) {
    printf("Usage: csxtotga <filename.csx>\n\n");
    return(1);
  }
  s = nameonly(argv[1]);
  printf("%s -", s);
  fl = fopen(argv[1], "rb");
  if (!fl) {
    printf(" error: can\'t open input file!\n\n");
    return(2);
  }
  /* read palette */
  fread(&colors, sizeof(colors), 1, fl);
  /* some strange files */
  if (!colors) {
    fread(&colors, sizeof(colors), 1, fl);
  }
  fread(&filler, sizeof(filler), 1, fl);
  palette = (DWORD *) malloc(colors * sizeof(*palette));
  fread(palette, sizeof(*palette), colors, fl);
  /* init targa header */
  memset(&th, 0, sizeof(th));
  th.ColorMapType = 1;
  th.ImageType    = 1;
  th.CMapLength   = colors;
  th.CMapDepth    = 24;
  th.PixelDepth   = 8;
  th.ImageDescriptor = 0x23;
  /* image dimension */
  fread(&i, sizeof(i), 1, fl);
  th.Width = i;
  fread(&i, sizeof(i), 1, fl);
  th.Height = i;
  /* find transparent color index */
  for (i = 0; i < colors; i++) {
    if (palette[i] == filler) {
      filler = i;
      break;
    }
  }
  /* just in case */
  if (filler >= colors) {
    filler = 0;
  }
  /* read relative line offsets */
  lineoffs = (DWORD *) malloc((th.Height + 1) * sizeof(*lineoffs));
  fread(lineoffs, sizeof(*lineoffs), th.Height + 1, fl);
  p = (BYTE *) malloc(lineoffs[th.Height]);
  fread(p, 1, lineoffs[th.Height], fl);
  fclose(fl);
  /* decode image */
  sz = th.Width * th.Height;
  u = (BYTE *) malloc(sz);
  memset(u, filler, sz);
  for (i = 0; i < th.Height; i++) {
    DecodeLine(&p[lineoffs[i]], &u[i*th.Width], th.Width, lineoffs[i + 1] - lineoffs[i]);
  }
  /* dump output image */
  i = strlen(s);
  strcpy(&s[i - 4], ".tga");
  fl = fopen(s, "wb");
  printf("> %s ", s);
  if (fl) {
    /* header */
    fwrite(&th, sizeof(th), 1, fl);
    /* palette */
    for (i = 0; i < colors; i++) {
      fwrite(&palette[i], 3, 1, fl);
    }
    /* image data */
    fwrite(u, 1, sz, fl);
    fclose(fl);
    sz = 0;
  } else {
    sz = 3;
  }
  /* cleanup */
  free(u);
  free(p);
  free(lineoffs);
  free(palette);

  if (sz) {
    printf("- error: can\'t create output file!\n\n");
  } else {
    printf("[ok]\n\n");
  }
  return(sz);
}
