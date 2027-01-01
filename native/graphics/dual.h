// SDL handles stored by the game are always the SD texture. This preserves
// Update/Query semantics, and makes missing HD art a native fallback.
#include "groups.h"
#define AT(T,p,n) (*(T*)((P)(p)+(n)))
#ifdef PROBE
static B probeState[256];
static P base(void){return (P)((U)probeState-0x436500);}
#endif
#include "../profile.h"
#ifdef PROBE
API void graphics(unsigned mask){OPT->initialized=1;OPT->sd=mask&SD_ALL;}
#endif
struct Pair {
    P sd,hd,renderer;
    unsigned groups,edge;
    int blend;
    B red,green,blue,alpha,failed;
    char path[1024];
};
static Pair *pairOf(P t){
    if(!t)return 0;
    for(int i=0;i<12;i++){
        if(REG->id[i]==t)return REG->pairs[i];
    }
    return 0;
}
static void drop(Pair *a){
    if(a->hd)SDL(void,0x33e4c0,P)(a->hd);
    a->hd=0;
    a->failed=0;
}
static void applyQuality(Pair *a,unsigned active){
    if(!active){drop(a);return;}
    if(a->hd||a->failed)return;
    a->failed=1;
    P s=SDL(P,0x33e680,const char*)(a->path);
    if(!s)return;
    if(*(unsigned*)(s+16)==a->edge*4 && *(unsigned*)(s+20)==a->edge*4){
        SDL(int,0x33e588,const char*,const char*)("SDL_RENDER_SCALE_QUALITY","linear");
        a->hd=SDL(P,0x33e388,P,P)(a->renderer,s);
        SDL(int,0x33e588,const char*,const char*)("SDL_RENDER_SCALE_QUALITY","nearest");
    }
    SDL(void,0x33e500,P)(s);
    if(a->hd){
        a->failed=0;
        if(a->alpha!=255)SDL(int,0x33e630,P,B)(a->hd,a->alpha);
        if((a->red&a->green&a->blue)!=255)SDL(int,0x33e638,P,B,B,B)(a->hd,a->red,a->green,a->blue);
        if(a->blend>=0)SDL(int,0x33e4d0,P,int)(a->hd,a->blend);
    }
}
API P loadAtlas(P renderer,P surface,P record){
    P t=SDL(P,0x33e388,P,P)(renderer,surface);
    if(!t||!record||!surface)return t;
    Path *path=(Path*)(record+0x30);
    U len=path->len;
    unsigned edge=*(unsigned*)(surface+16);
    if(len<13||len>=1024||edge!=*(unsigned*)(surface+20))return t;
    const char *src=path->cap<16?path->buf:*(const char**)path->buf;
    int n=0;
    if(edge==2048 && same(src+len-13,"main/pack.png",13))n=13;
    if(edge==1024 && len>=14 && same(src+len-14,"main/build.png",14))n=14;
    if(edge==2048 && len>=15 && same(src+len-15,"main/people.png",15))n=15;
    if(!n||(len!=n&&src[len-n-1]!='/'&&src[len-n-1]!='\\'))return t;
    for(int i=0;i<12;i++)if(!REG->id[i]){
        Pair *a=SDL(Pair*,0x33e330,U,U)(1,sizeof(Pair));
        if(!a)break;
        a->sd=t;a->edge=edge;a->renderer=renderer;
        a->alpha=a->red=a->green=a->blue=255;a->blend=-1;
        a->groups=n==13?PACK_MASK:n==14?BUILD_MASK:1;
        for(U j=0;j<len;j++)a->path[j]=src[j];
        char *d=a->path+len-n;
        d[0]='h';d[1]='d';d[2]='4';d[3]='x';
        REG->id[i]=t;REG->pairs[i]=a;
        if(n==13)REG->pack=a;
        applyQuality(a,a->groups&~options()->sd);
        break;
    }
    return t;
}
API void release(P t){
    if(t){
        for(int i=0;i<12;i++)if(REG->id[i]==t){
            Pair *a=REG->pairs[i];
            if(REG->pack==a)REG->pack=0;
            REG->id[i]=0; REG->pairs[i]=0;
            drop(a);SDL(void,0x33e518,void*)(a);
#ifndef PROBE
            CACHE->active=0;
#endif
            break;
        }
    }
    SDL(void,0x33e4c0,P)(t);
}
API int tint(P t,B r,B g,B b){
    Pair *a=pairOf(t);
    if(a){
        a->red=r;a->green=g;a->blue=b;
        if(a->hd)SDL(int,0x33e638,P,B,B,B)(a->hd,r,g,b);
    }
    return SDL(int,0x33e638,P,B,B,B)(t,r,g,b);
}
API int opacity(P t,B alpha){
    Pair *a=pairOf(t);
    if(a){
        a->alpha=alpha;
        if(a->hd)SDL(int,0x33e630,P,B)(a->hd,alpha);
    }
    return SDL(int,0x33e630,P,B)(t,alpha);
}
API int blendMode(P t,int mode){
    Pair *a=pairOf(t);
    if(a){
        a->blend=mode;
        if(a->hd)SDL(int,0x33e4d0,P,int)(a->hd,mode);
    }
    return SDL(int,0x33e4d0,P,int)(t,mode);
}
API int dimensions(P t,P fmt,P access,int*w,int*h){
    return SDL(int,0x33e3a0,P,P,P,int*,int*)(t,fmt,access,w,h);
}
// Spatial bins map even subrectangles (cropped tooltips and previews).
static unsigned category(unsigned edge,const Rect*s){
    if(!s || (unsigned)s->x>=edge || (unsigned)s->y>=edge)return 2;
    unsigned k=edge==2048?0:1024;
    k+=((unsigned)s->y>>6)*(edge>>6)+((unsigned)s->x>>6);
    for(int i=bands[k];i<bands[k+1];i++){
        const unsigned short *b=regions[i];
        if(s->x>=b[0]&&s->y>=b[1]&&s->x<b[2]&&s->y<b[3])return b[4];
    }
    return 2;
}
static P selectImage(P t,const Rect**src,Rect*out){
    Pair *a=pairOf(t);
    if(!a)return t;
    unsigned active=a->groups & ~OPT->sd;
    if((!active&&a->hd)||(active&&!a->hd&&!a->failed))applyQuality(a,active);
    if(!a->hd||!active)return t;
    const Rect*s=*src;
    if(active!=a->groups && !(active&category(a->edge,s)))return t;
    if(s){
        out->x=(unsigned)s->x*4;out->y=(unsigned)s->y*4;
        out->w=(unsigned)s->w*4;out->h=(unsigned)s->h*4;
        *src=out;
    }
    return a->hd;
}
API int draw(P r,P t,const Rect*s,const Rect*d){
    Rect a;
    t=selectImage(t,&s,&a);
    return SDL(int,0x33e668,P,P,const Rect*,const Rect*)(r,t,s,d);
}
API int drawEx(P r,P t,const Rect*s,const Rect*d,double degrees,P center,int flip){
    Rect a;
    t=selectImage(t,&s,&a);
    return SDL(int,0x33e5f0,P,P,const Rect*,const Rect*,double,P,int)(r,t,s,d,degrees,center,flip);
}
#ifdef PROBE
API unsigned regionGroup(unsigned edge,Rect *src){return category(edge,src);}
API P selected(P t,Rect *src,Rect *actual){
    const Rect *s=src;
    P out=selectImage(t,&s,actual);
    if(s==src&&src)*actual=*src;
    return out;
}
#endif
