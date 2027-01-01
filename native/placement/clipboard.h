// Rectangular clipboard. Snapshot only model, hierarchy, slot and facing.
// A reusable arena is allocated once on the first copy. No pointers to the
// source items are used for copies. Cuts pin identities until commit.
enum { MAX_PARTS=65536, SELECTING=1, PREVIEW=2, SAMPLE=3, IMPORT_PLAN=100, IMPORT_EMPTY, USE_EMPTY };
typedef struct {
    P def, item, model;
    int parent, end;
    short x,y,z,turn,spin;
    double price;
} Part;
typedef struct {
    Part *parts;
    int mode, request, size, left, top, width, height, roots, purchased;
    P firstRoom;
    double total;
    const char *message;
    int frames;
    P *reserved;
    int rotation;
    int previewReady;
    P preview;
    int capacity;
    int cut,nb;
    P source,*blockers;
    struct Meta { U pos; int id,status; } *meta;
    struct Cover *cover;
    struct Layout *layout;
    unsigned sequence;
    struct CabinetFill *fill;
} Clipboard;
_Static_assert(sizeof(Clipboard)<=0x100,"clipboard overlaps popup state");
static unsigned sequence(void);
#define CLIP ((Clipboard*)(base()+0x436700))
typedef struct { B ok, padding; short x,y,z; P parent; String error; } Placement;

static void notify(const char *s) {
    CLIP->message=s;
    CLIP->frames=160;
}
static int shape(P obj,int parent,int depth) {
    Clipboard *c=CLIP;
    if (!obj || !PTR(obj,0x28) || c->size>=MAX_PARTS || depth>24) return 0;
    int i=c->size++;
    Part *p=c->parts+i;
    p->def=PTR(obj,0x28);
    p->parent=parent;
    c->meta[i].status=0;
    p->item=c->cut?obj:0;
    p->model=0;
    if (c->cut) {
        c->meta[i].pos=AT(U,obj,0x50);
        c->meta[i].id=INT(obj,0x128);
    }
    p->x=SHORT(obj,0x50);
    p->y=SHORT(obj,0x52);
    p->z=SHORT(obj,0x54);
    p->spin=0;
    p->turn=SHORT(obj,0x56);
    if (parent<0) {
        p->x-=c->left;
        p->y-=c->top;
        c->roots++;
    }
    for (P b=PTR(obj,0x58);b!=PTR(obj,0x60);b+=8)
        if (!shape(PTR(b,0),i,depth+1)) return 0;
    p->end=c->size;
    return 1;
}
static int cols(P def,int turn) { return FN(int,0x169730,P,int)(def,turn); }
static int rows(P def,int turn) { return FN(int,0x16d240,P,int)(def,turn); }

typedef struct Cover { P tile,old; } Cover;
static int prepareArea(Clipboard *c) {
    if (!c->parts) c->parts=FN(Part*,0x2ebdbc,U)(sizeof(Part)*MAX_PARTS);
    if (!c->parts) return 0;
    if (!c->reserved) c->reserved=FN(P*,0x2ebdbc,U)(sizeof(P)*MAX_PARTS*2);
    if (!c->reserved) return 0;
    if (!c->meta) c->meta=FN(struct Meta*,0x2ebdbc,U)(MAX_PARTS*sizeof(struct Meta));
    if (!c->blockers) c->blockers=FN(P*,0x2ebdbc,U)(MAX_PARTS*sizeof(P));
    if (!c->cover) c->cover=FN(Cover*,0x2ebdbc,U)(256*sizeof(Cover));
    if (!c->meta || !c->blockers || !c->cover) return 0;
    return 1;
}
static void snapshot(P room,int x,int y) {
    Clipboard *c=CLIP;
    if (c->firstRoom!=room) {
        c->mode=c->cut=c->size=0;
        notify(OPT->ru?"Выберите углы в одном помещении":"Select both corners in the same room");
        return;
    }
    c->mode=c->size=c->roots=c->rotation=c->previewReady=0;
    c->firstRoom=0;
    if (!prepareArea(c)) return;
    c->source=c->cut?room:0;
    if (x<c->left) { int tmp=x; x=c->left; c->left=tmp; }
    if (y<c->top) { int tmp=y; y=c->top; c->top=tmp; }
    c->width=x-c->left+1;
    c->height=y-c->top+1;
    for (P a=PTR(room,0x148);a!=PTR(room,0x150);a+=8) {
        P obj=PTR(a,0);
        if (!obj) continue;
        P def=PTR(obj,0x28);
        // Walls, doors and floor tiles form the room, not its equipment.
        if (!def || INT(def,0x234)==2 || INT(def,0x234)==0x17 || INT(def,0x2b4)==7) continue;
        int u=SHORT(obj,0x50),v=SHORT(obj,0x52),turn=SHORT(obj,0x56);
        if (u<c->left || v<c->top || u>x || v>y || turn<0 || turn>3) continue;
        if (u+cols(def,turn)>x+1 || v+rows(def,turn)>y+1) continue;
        if (!shape(obj,-1,0)) { c->size=0; notify("Selection too large"); return; }
    }
    c->sequence=sequence();
    if (!c->size) c->cut=0;
    if (c->cut && c->size) {
        c->total=0; c->purchased=c->frames=0;
        c->mode=PREVIEW;
        return;
    }
    notify(c->size?(OPT->ru?"Скопировано · Ctrl+V":"Copied · Ctrl+V"):
                   (OPT->ru?"Нет оборудования":"No equipment"));
}

// Match all nested slots before consuming an already assembled object.
// Never dismantle a nonmatching rig just to obtain its case.
static int sameAssembly(Part *p,P item) {
    Part *child=p+1;
    for (P b=PTR(item,0x58);b!=PTR(item,0x60);b+=8) {
        P sub=PTR(b,0);
        if (!sub || child>=CLIP->parts+p->end || PTR(sub,0x28)!=child->def ||
            SHORT(sub,0x50)!=child->x || SHORT(sub,0x52)!=child->y ||
            SHORT(sub,0x54)!=child->z || SHORT(sub,0x56)!=child->turn ||
            !sameAssembly(child,sub)) return 0;
        child=CLIP->parts+child->end;
    }
    return child==CLIP->parts+p->end;
}
static P *reservation(P obj) {
    unsigned index=((U)obj>>4)*2654435761u;
    P *table=CLIP->reserved;
    unsigned mask=MAX_PARTS*2-1;
    while (table[index&mask] && table[index&mask]!=obj) index++;
    return table+(index&mask);
}
// Only interchange complete PCs with the same component tree, or
// identical FPGA/ASIC models. Wear in storage is already accumulated.
static int prioritizeWear(P def) {
    if (!def) return 0;
    int type=INT(def,0x234);
    return type==21 || type==22 || (type==4 && INT(def,0x230)==5);
}
static double storedWear(P item) {
    double high=DBL(item,0x20);
    for (P a=PTR(item,0x58);a!=PTR(item,0x60);a+=8) {
        double child=storedWear(PTR(a,0));
        if (child>high) high=child;
    }
    return high;
}
static int matchingBuild(P a,P b) {
    if (PTR(a,0x28)!=PTR(b,0x28)) return 0;
    P i=PTR(a,0x58),j=PTR(b,0x58);
    while (i!=PTR(a,0x60) && j!=PTR(b,0x60)) {
        P x=PTR(i,0),y=PTR(j,0);
        if (AT(U,x,0x50)!=AT(U,y,0x50) || !matchingBuild(x,y)) return 0;
        i+=8; j+=8;
    }
    return i==PTR(a,0x60) && j==PTR(b,0x60);
}
static P preferred(P shop,P item) {
    P def=item?PTR(item,0x28):0;
    if (prioritizeWear(def)) {
        P head=PTR(shop,8);
        int key=INT(def,0x230);
        for (P n=head?PTR(head,8):0;n && !n[0x19];) {
            int k=INT(n,0x20);
            if (key!=k) { n=PTR(n,key<k?0:16); continue; }
            double best=storedWear(item);
            for (P a=PTR(n,0x28);a!=PTR(n,0x30);a+=8) {
                P other=PTR(a,0);
                if (!other || other==item || !matchingBuild(item,other)) continue;
                double score=storedWear(other);
                if (score>best) { item=other; best=score; }
            }
            break;
        }
    }
    return item;
}
API P findWorn(P shop,P def,P registry,int batch) {
    P item=FN(P,0xf2630,P,P,P,int)(shop,def,registry,batch);
    return preferred(shop,item);
}
API void takeWorn(P held,P item,int mode) {
    if (!mode) item=preferred(held-0xeb8+0x7f8,item);
    FN(void,0x48310,P,P,int)(held,item,mode);
}
static P reserve(P w,Part *p) {
    P head=PTR(w,0x800);
    if (!head) return 0;
    int key=INT(p->def,0x230);
    P alternate=AT(U,p->def,0x148)?FN(P,0x169100,P,P)(w+0xe88,p->def+0x138):0;
    for (P n=PTR(head,8);n && !n[0x19];) {
        int kind=INT(n,0x20);
        if (kind!=key) { n=PTR(n,key<kind?0:16); continue; }
        P empty=0, best=0;
        int prefer=prioritizeWear(p->def);
        double highest=-1;
        for (P it=PTR(n,0x28);it!=PTR(n,0x30);it+=8) {
            P obj=PTR(it,0);
            if (!obj || !PTR(obj,0x28) || (PTR(obj,0x28)!=p->def && PTR(obj,0x28)!=alternate)) continue;
            if (*reservation(obj)) continue;
            if (PTR(obj,0x58)==PTR(obj,0x60)) {
                if (p+1!=CLIP->parts+p->end) { empty=obj; continue; }
            } else if (!sameAssembly(p,obj)) continue;
            if (!prefer) return obj;
            double wear=storedWear(obj);
            if (wear>highest) { best=obj; highest=wear; }
        }
        return best?best:empty;
    }
    return 0;
}
// Reserve a whole assembly or release all of its parts. A discontinued
// child should not prevent the other racks from being placed.
static int reserveRoot(P w,int lo,int hi) {
    Clipboard *c=CLIP;
    for (int i=lo;i<hi;i++) {
        Part *p=c->parts+i;
        p->item=reserve(w,p);
        if (p->item) {
            *reservation(p->item)=p->item;
            if (PTR(p->item,0x58)!=PTR(p->item,0x60)) i=p->end-1;
            continue;
        }
        p->model=stock(w,p->def);
        if (!p->model) return 0;
        double usd=FN(double,0x19e160,P)(p->model);
        p->price=FN(double,0x1b99c0,P,double)(w+0x40,usd);
        if (!(p->price>0)) return 0;
        c->total+=p->price;
        c->purchased++;
    }
    return 1;
}
static int plan(P w,int skip) {
    Clipboard *c=CLIP;
    for (int i=0;i<2*MAX_PARTS;i++) c->reserved[i]=0;
    c->total=0;
    c->purchased=0;
    int count=0;
    for (int i=0;i<c->size;i++) c->parts[i].item=c->parts[i].model=0;
    for (int i=0;i<c->size;i=c->parts[i].end) {
        if (skip && c->meta[i].status) continue;
        int end=c->parts[i].end;
        double before=c->total;
        int bought=c->purchased;
        if (reserveRoot(w,i,end)) { count++; continue; }
        if (skip) return 0;
        c->total=before;
        c->purchased=bought;
        for (int j=end-1;j>=i;j--) {
            Part *p=c->parts+j;
            if (p->item) *reservation(p->item)=0;
            p->item=p->model=0;
        }
    }
    return count>0;
}
// Rotate the footprint around the selection, including its empty margins.
// Keep original facings and local slots for garage matching. The game rotates
// the actual assembly only after a successful placement check.
static int spins(Part *p) { return (p->spin+CLIP->rotation)&3; }
static void rotateArea(Clipboard *c) {
    for (int i=0;i<c->size;i=c->parts[i].end) {
        Part *p=c->parts+i;
        int width=cols(p->def,(p->turn+spins(p))&3);
        int x=p->x;
        p->x=p->y;
        p->y=c->width-x-width;
    }
    int width=c->width;
    c->width=c->height;
    c->height=width;
    c->previewReady=0;
    c->rotation=(c->rotation+1)&3;
    c->frames=0;
}
#include "relocate.h"
#include "planner.h"
// The vanilla component installer propagates PSU efficiency to the rig.
static void updateEfficiency(P item,double factor) {
    DBL(item,0xd8)=factor;
    for (P a=PTR(item,0x58);a!=PTR(item,0x60);a+=8)
        updateEfficiency(PTR(a,0),factor);
}
static void paste(P w,P room,int x,int y,int answer) {
    Clipboard *c=CLIP;
    int ru=OPT->ru;
    double shown=c->total;
    if (c->cut) {
        if (!validCut(w,room)) {
            cancelArea();
            notify(ru?"Исходный участок изменился":"Source area changed"); return;
        }
    } else if (!plan(w,0)) { notify(ru?"Модель недоступна":"Model unavailable"); return; }
    int clear=0,replace=0,blocked=0,choice=1;
    c->nb=0;
    for (int i=0;i<c->size;i=c->parts[i].end) {
        int status=inspect(w,room,c->parts+i,x,y);
        c->meta[i].status=status;
        if (status==FREE) clear++;
        else if (status==REPLACE) replace++;
        else blocked++;
    }
    if (!clear && !replace && !c->cut) { notify(ru?"Нет свободных мест":"No valid positions"); return; }
    if (answer && !replace && !blocked) { notify(ru?"Участок изменился":"Area changed");return; }
    if (replace || blocked) {
        PlacePopup *d=POP;
        U sig=1;
        for(int j=0;j<c->nb;j++) sig=sig*131+(U)c->blockers[j];
        for(int j=0;j<c->size;j=c->parts[j].end) sig=sig*131+c->meta[j].status;
        if (!answer || sig!=d->signature || clear!=d->free || replace!=d->replace ||
            blocked!=d->blocked || c->nb!=d->n || c->total>d->price+0.005) {
            d->room=room; d->x=x; d->y=y; d->free=clear; d->replace=replace;
            d->blocked=blocked;d->n=c->nb;d->shown=0;d->signature=sig;d->price=c->total;
            OPT->pending=OPT->held=c->request=0;
            return;
        }
        choice=answer;
        if (choice==2) for (int i=0;i<c->size;i=c->parts[i].end)
            if (c->meta[i].status==REPLACE) c->meta[i].status=FREE;
    }
    if (c->cut) {
        for (int i=0;i<c->size;i=c->parts[i].end)
            storeRoot(w,c->source,c->parts[i].item);
    } else {
        if ((replace || blocked) && !plan(w,1)) { notify(ru?"Модель недоступна":"Model unavailable"); return; }
        if (c->total>shown+0.005) {
            c->mode=0;
            notify(ru?"Цена изменилась · повторите Ctrl+V":"Price changed · press Ctrl+V again");
            return;
        }
        if (c->total>FN(double,0x1b9bf0,P)(w+0x40)) {
            notify(ru?"Недостаточно денег":"Insufficient funds"); return;
        }
        for (int i=0;i<c->size;i++) {
            Part *p=c->parts+i;
            if (c->meta[i].status) { i=p->end-1; continue; }
            if (p->item && PTR(p->item,0x58)!=PTR(p->item,0x60)) { i=p->end-1; continue; }
            if (!p->item) {
                p->item=buyOne(w,p->model,p->price);
                if (!p->item) { notify("Purchase stopped"); return; }
            }
        }
        for (int i=0;i<c->size;i++) {
            Part *p=c->parts+i;
            if (!p->item) continue;
            P obj=p->item;
            PTR(obj,0x28)=p->def;
            SHORT(obj,0x56)=p->turn;
            if (p->parent>=0) {
                FN(void,0xf6070,P,P)(w+0x7f8,obj);
                SHORT(obj,0x50)=p->x;
                SHORT(obj,0x52)=p->y;
                SHORT(obj,0x54)=p->z;
                FN(void,0x1a13d0,P,P)(c->parts[p->parent].item+0x58,obj);
                // Only a new attachment needs mounting. Matching garage
                // assemblies and cut items already carry their own job state.
                if (prioritizeWear(p->def))
                    FN(void,0x1a32a0,P,int,double)(obj+0x70,0,20.);
            }
        }
        for (int i=0;i<c->size;i++) {
            Part *part=c->parts+i;
            if (part->item && part->parent>=0 && INT(part->def,0x230)==11)
                updateEfficiency(c->parts[part->parent].item,FN(double,0x16cb30,P)(part->def));
        }
        if (choice==2) for (int j=0;j<c->nb;j++) storeRoot(w,room,c->blockers[j]);
    }
    for (int i=0;i<c->size;i=c->parts[i].end) {
        Part *p=c->parts+i;
        if (c->meta[i].status) continue;
        P pair[2]={p->item,0};
        FN(void,0x48310,P,P,int)(w+0xeb8,p->item,0);
        // Rotate the held copy like RMB, without cycling to another model.
        for (int j=0;j<spins(p);j++)
            FN(B,0x44560,P,P,B)(w+0xeb8,w+0xe88,0);
        INT(w,0xecc)=x+p->x;
        INT(w,0xec8)=y+p->y;
        Placement place;
        place.ok=1;
        place.x=place.y=place.z=0;
        place.parent=0;
        place.error.buf[0]=0;
        place.error.len=0;
        place.error.cap=15;
        FN(void,0xc5c30,P,P,P*,Placement*)(w,room,pair,&place);
    }
    FN(void,0x29cfe0,P)(PTR(w,0x30));
    c->mode=0;
    if (c->cut) {
        cancelArea();
        notify(blocked?(ru?"Перенесено, остаток в гараже":"Moved, remaining items in garage"):(ru?"Перенесено":"Moved"));
        return;
    }
    notify(ru?"Размещено · Ctrl+V для повтора":"Placed · Ctrl+V to repeat");
}
// drawFacilityBackground snaps the displayed cursor to the object's
// origin. For multi-cell hits it also records the precise grid coordinates
// at 0x76d1a and 0x76d21. Empty tiles may retain a previous hit.
static Rect pointedCell(P w) {
    if (POP->room) return (Rect){POP->x,POP->y,1,1};
    Rect hit=*(Rect*)(w+0xd78);
    if (hit.x>=0 && hit.y>=0 && (hit.w>1 || hit.h>1)) {
        int x=INT(w,0xecc),y=INT(w,0xec8);
        if (x>=hit.x && y>=hit.y && x-hit.x<hit.w && y-hit.y<hit.h) {
            hit.x=x;
            hit.y=y;
        }
    }
    hit.w=hit.h=1;
    return hit;
}
static Rect selection(Clipboard *c,Rect cell) {
    int dx=cell.x-c->left,dy=cell.y-c->top;
    Rect box={dx<0?cell.x:c->left,dy<0?cell.y:c->top,
              (dx<0?-dx:dx)+1,(dy<0?-dy:dy)+1};
    return box;
}
static int pasteRequest(int req) {
    return req==25 || req==IMPORT_PLAN || req==IMPORT_EMPTY || req==USE_EMPTY;
}
static void startPaste(P w,int req) {
    Clipboard *c=CLIP;
    int ru=OPT->ru;
    if (req==USE_EMPTY) {
        // Enter applies the plan already shown, even if Windows has new text.
        if (c->mode==SAMPLE && c->layout && !c->cut) previewLayout(w,0,0,1);
        return;
    }
    if (!c->cut && importPlan(w,req)) return;
    if (req!=25 || c->mode==SAMPLE) return;
    if (!c->size) {
        notify(ru?"Сначала скопируйте участок · Ctrl+C":"Copy an area first · Ctrl+C");
        return;
    }
    c->mode=c->frames=0;
    if (!c->cut && !plan(w,0)) notify(ru?"Модель недоступна":"Model unavailable");
    else c->mode=PREVIEW;
}

// The garage receives mouse events instead of the facility while hovered.
// It has no tile cursor. Only intercept the item click while choosing a sample.
API B storageAction(P w,P pos,int action) {
    Clipboard *c=CLIP;
    if (!PTR(w,0xeb8) && !w[0x10b8] && !c->cut) {
        int req=c->request;
        if (pasteRequest(req)) {
            c->request=0;
            startPaste(w,req);
            if (action) return 1;
        }
        if (c->mode==SAMPLE) {
            if (action==2) { cancelArea(); return 1; }
            // Match World::onMouseActionStorage's close-button and item checks.
            if (action==1 && INT(w,0x8b0) && PTR(w,0xba0)) {
                previewLayout(w,0,PTR(w,0xba0),0);
                return 1;
            }
        }
    }
    return FN(B,0x41400,P,P,int)(w,pos,action);
}

static int clipAction(P w,P room,int action) {
    Clipboard *c=CLIP;
    int req=c->request;
    c->request=0;
    if (PTR(w,0xeb8) || w[0x10b8]) { cancelArea(); return 0; }
    if (action==2 && c->mode) { cancelArea(); return 1; }
    if (pasteRequest(req)) { startPaste(w,req); return 1; }
    if (!FN(B,0x1cc300,P)(w+0x40)) return 0;
    if (c->mode==SAMPLE && req!=6 && req!=27) {
        if (action==1) previewLayout(w,room,PTR(room,0x198),0);
        return action!=0;
    }
    if (c->mode==PREVIEW && (OPT->pending & ROTATE)) {
        OPT->pending&=~ROTATE;
        rotateArea(c);
    }
    Rect cell=pointedCell(w);
    int x=cell.x,y=cell.y;
    if ((req==6 || req==27) && (c->mode!=SELECTING || c->cut!=(req==27))) {
        cancelArea();
        c->cut=req==27;
        c->size=0;
        c->mode=SELECTING; c->firstRoom=room; c->left=x; c->top=y;
        c->frames=0;
    } else if (c->mode==SELECTING && (action==1 || req==6 || req==27)) {
        snapshot(room,x,y);
        return 1;
    } else if (c->mode==PREVIEW && action==1) {
        paste(w,room,x,y,0);
        return 1;
    }
    return 0;
}
// The game draws the isometric cursor one section at a time, in depth
// order. Substitute a rectangle only while drawing, never during picking.
API int areaCursor(P w,P cam,P room,int col,int row) {
    Clipboard *c=CLIP;
    if (!c->mode || c->mode==SAMPLE) return FN(int,0x995f0,P,P,P,int,int)(w,cam,room,col,row);
    Rect *cursor=(Rect*)(w+0xd78);
    Rect saved=*cursor;
    if (c->mode && saved.x>=0 && saved.y>=0 && !PTR(w,0xeb8)) {
        Rect cell=pointedCell(w);
        if (c->mode==PREVIEW) {
            *cursor=cell;
            cursor->w=c->width;
            cursor->h=c->height;
        } else if (room==c->firstRoom) {
            *cursor=selection(c,cell);
        }
    }
    int count=FN(int,0x995f0,P,P,P,int,int)(w,cam,room,col,row);
    *cursor=saved;
    return count;
}
static void clipStatus(P w) {
    Clipboard *c=CLIP;
    if (!c->mode && !c->frames) return;
    int ru=OPT->ru;
    char buf[320], *p=buf;
    if (c->frames) { c->frames--; append(p,c->message); }
    else if (c->mode==SAMPLE) append(p,ru?"Enter · пустые шкафы   ЛКМ · образец 45U в гараже или помещении   ПКМ · отмена":"Enter · empty cabinets   Click a 45U template in the garage or room   RMB · cancel");
    else if (c->mode==SELECTING) {
        p=append(p,ru?"ЛКМ · второй угол   ":"Click opposite corner   ");
        p=digits(p,c->left,0); *p++=','; p=digits(p,c->top,0);
        Rect box=selection(c,pointedCell(w));
        p=append(p,"   ");
        p=digits(p,box.w,0);
        *p++='x'; p=digits(p,box.h,0);
        append(p,ru?"   ПКМ · отмена":"   RMB · cancel");
    } else {
        p=digits(p,c->width,0); *p++='x'; p=digits(p,c->height,0);
        p=append(p,"   "); p=digits(p,c->rotation*90,0);
        p=append(p,"°");
        if (OPT->flags & ROTATE) {
            char name[8];
            const char *key=keyName(binding(OPT,1),name);
            if (key) {
                p=append(p,"   "); p=append(p,key);
                p=append(p,ru?" · поворот":" · rotate");
            }
        }
        p=append(p,ru?"   Объектов ":"   Objects "); p=digits(p,c->roots,0);
        if (c->cut) append(p,ru?"   ЛКМ · перенести / ПКМ · отмена":"   LMB · move / RMB · cancel");
        else {
            p=append(p,ru?"   Докупить ":"   Buy "); p=digits(p,c->purchased,0);
            p=append(p,"   ~"); p=digits(p,(U)(c->total+0.5),1);
            append(p,ru?"   ЛКМ · вставить / ПКМ · отмена":"   LMB · place / RMB · cancel");
        }
    }
    line(PTR(w,0x30),buf,18,42,1200,1);
}

static void clearSession(void) {
    WALL->map=WALL->room=0; WALL->drag=0;
    CLIP->sequence=0;
    CLIP->mode=CLIP->size=CLIP->request=CLIP->frames=CLIP->previewReady=0;
    POP->room=0;POP->filling=0;cancelArea(); EX->zoom=0; EX->coin=EX->searched=0;
    for (int i=0;i<4;i++) BUTTONS[i].w=0;
    EX->contributors=EX->salary=0;
}
API U scenario(P w,P config) {
    clearSession();
    return FN(U,0xe0e00,P,P)(w,config);
}
API U loadGame(P w,int slot,P info) {
    clearSession();
    return FN(U,0xa44d0,P,int,P)(w,slot,info);
}
