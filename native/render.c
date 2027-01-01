// CMTS 5.3.1 x64 + Enhanced 0.1.17, switchable graphics.
typedef unsigned char B,*P;
typedef unsigned long long U;
typedef struct { int x,y,w,h; } Rect;
typedef struct { char buf[16]; U len,cap; } Path;
typedef struct Pair Pair;
typedef struct { P id[12]; Pair *pairs[12],*pack; } Textures;
_Static_assert(sizeof(Textures)<=256,"texture slot overlap");
typedef struct { U active; P assets, slots[72]; } FanCache;
#define CACHE ((FanCache*)(base()+0x436a00))
#define API __declspec(dllexport)
#ifndef PROBE
extern B __ImageBase;
static const volatile unsigned bias=0x1234abcd;
static inline P base(void){ return (P)((U)&__ImageBase-bias); }
#define SDL(ret,slot,...) (*(ret (**)(__VA_ARGS__))(base()+(slot)))
#define REG ((Textures*)(base()+0x436900))
#else
static Textures probeTextures;
static P table[0x700/8];
#define REG (&probeTextures)
#define SDL(ret,slot,...) ((ret (*)(__VA_ARGS__))table[((slot)-0x33e000)/8])
API void bind(unsigned slot,P fn){table[(slot-0x33e000)/8]=fn;}
#endif
static int same(const char*s,const char*t,int n){
 for(int i=0;i<n;i++){
  int k=s[i];
  if(k=='\\')k='/';
  if(k>='A'&&k<='Z')k+=32;
  if(k!=t[i])return 0;
 }
 return 1;
}
#include "graphics/dual.h"
int _fltused=0;

#ifndef PROBE
// Game-owned asset records are borrowed only inside the current map draw.
// Reload, texture release, and a new scene all invalidate the lookup table.
static int eqMode(Path *s,const char *b,U n) {
 if (s->len!=n || s->cap>=16) return 0;
 for (U k=0;k<n;k++) if(s->buf[k]!=b[k])return 0;
 return 1;
}
API P frameSprite(P assets,int frame,int type,Path* mode) {
 FanCache *c=CACHE;
 if (!c->active || !assets || frame<0 || (unsigned)type>=6)return 0;
 int m=eqMode(mode,"_plain_",7)?0:eqMode(mode,"_glow_",6)?1:eqMode(mode,"_rainbow_",9)?2:-1;
 if(m<0)return 0;
 // Opposite artwork in each pair shares the same bounds and pivot.
 if(REG->pack && REG->pack->hd && !(OPT->sd&256))type^=1;
 frame&=3;
 int index=(type*3+m)*4+frame;
 if(c->assets!=assets) {
  for(int i=0;i<72;i++)c->slots[i]=0;
  c->assets=assets;
 }
 if(c->slots[index])return c->slots[index];
 Path file={"pack.png",8,15},key;
 char name[24]="fans/type";
 name[9]=(char)('0'+type);
 for(U j=0;j<mode->len;j++)name[j+10]=mode->buf[j];
 name[10+mode->len]=(char)('0'+frame);
 name[11+mode->len]=0;
 *(char**)key.buf=name;key.len=11+mode->len;key.cap=23;
 P sprite=((P(*)(P,Path*,Path*))(base()+0x298260))(assets,&file,&key);
 if(c->active)c->slots[index]=sprite;
 return sprite;
}
#endif
