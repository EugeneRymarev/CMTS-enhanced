static void cancelArea(void) {
    Clipboard *c=CLIP;
    if (c->cut) c->size=c->roots=c->cut=0;
    c->mode=c->frames=0;
    c->source=0;
}
static int contains(P start,P end,P what) {
    for (P a=start;a!=end;a+=8) if (PTR(a,0)==what) return 1;
    return 0;
}
static int rootIn(P room,P obj) {
    return contains(PTR(room,0x148),PTR(room,0x150),obj);
}
static int equipment(P def) {
    return def && INT(def,0x234)!=2 && INT(def,0x234)!=0x17 && INT(def,0x2b4)!=7;
}
static int validCut(P w,P room) {
    Clipboard *c=CLIP;
    if (!c->source || (c->source!=room && !contains(PTR(w,0x360),PTR(w,0x368),c->source))) return 0;
    for (int i=0;i<2*MAX_PARTS;i++) c->reserved[i]=0;
    for (int i=0;i<c->size;i=c->parts[i].end) {
        Part *p=c->parts+i;
        P obj=p->item;
        if (!obj || !rootIn(c->source,obj) || PTR(obj,0x28)!=p->def ||
            !equipment(p->def) || INT(obj,0x128)!=c->meta[i].id ||
            AT(U,obj,0x50)!=c->meta[i].pos || !sameAssembly(p,obj)) return 0;
        *reservation(obj)=obj;
    }
    return 1;
}
enum { FREE=0, REPLACE=1, BLOCKED=2 };
static int inspect(P w,P room,Part *p,int x,int y) {
    Clipboard *c=CLIP;
    int turn=p->turn;
    if (c->rotation) turn=(turn+c->rotation)&(FN(B,0x189bf0,P)(p->def)?1:3);
    int u=x+p->x,v=y+p->y,wide=cols(p->def,turn),high=rows(p->def,turn);
    if (wide<1 || high<1 || u<0 || v<0 || u+wide>INT(room,0x20) ||
        v+high>INT(room,0x24) || wide>256/high) return BLOCKED;
    Cover *tmp=c->cover;
    int n=0,status=FREE;
    for (int a=u;a<u+wide;a++) for (int b=v;b<v+high;b++) {
        P tile=FN(P,0xeabf0,P,int,int)(room+8,a,b);
        if (!tile) return BLOCKED;
        P old=PTR(tile,0);
        if (!old) continue;
        if (c->cut) {
            if (room!=c->source || !*reservation(old)) return BLOCKED;
        } else {
            if (!rootIn(room,old) || !equipment(PTR(old,0x28))) return BLOCKED;
            status=REPLACE;
        }
        tmp[n].tile=tile; tmp[n++].old=old;
    }
    // Hide just the affected occupancy entries during synchronous native validation.
    P pair[2]={p->item?p->item:p->model,0};
    if (!pair[0]) return BLOCKED;
    Placement test;
    int oldTurn=INT(w,0xed0);
    INT(w,0xed0)=turn;
    for (int j=0;j<n;j++) PTR(tmp[j].tile,0)=0;
    FN(Placement*,0xb0290,P,Placement*,P,P*,int,int)(w,&test,room,pair,u,v);
    for (int j=0;j<n;j++) PTR(tmp[j].tile,0)=tmp[j].old;
    INT(w,0xed0)=oldTurn;
    FN(void,0x6b20,String*)(&test.error);
    if (!test.ok || test.parent) return BLOCKED;
    if (status==REPLACE) {
        int start=c->nb;
        for (int j=0;j<n;j++) {
            P obj=tmp[j].old;
            if (contains((P)c->blockers,(P)(c->blockers+c->nb),obj)) continue;
            if (c->nb>=MAX_PARTS) { c->nb=start; return BLOCKED; }
            c->blockers[c->nb++]=obj;
        }
    }
    return status;
}
#include "popup.h"
static void storeRoot(P w,P room,P obj) {
    // Same room cleanup as World::dropManipulatedIntoGarage. No dependence
    // on the currently viewed facility when moving between rooms.
    FN(void,0x1950c0,P,P)(room+0x120,obj);
    FN(void,0xf1cf0,P,P,B)(w+0x7f8,obj,1);
    FN(void,0x1e2720,P,P)(room,obj);
    FN(void,0xf220,P,P)(room+0xd0,obj+0x88);
    B prev=room[0x1e8]; room[0x1e8]=1;
    FN(void,0x1e5c70,P,P,B)(room,obj,1);
    room[0x1e8]=prev;
    FN(void,0x1a1880,P)(obj);
    if (PTR(room,0x198)==obj) PTR(room,0x198)=PTR(room,0x1a0)=0;
}
