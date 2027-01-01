// A render-only Item view per clipboard entry, plus a flat child pointer
// array and a depth-sorted list of roots. Nothing here enters the simulation.
typedef struct { U fields[0x130/8]; } PreviewItem;
typedef struct { int index, depth; } Layer;
typedef struct { int x,y; } Center;

static void sift(Layer *a,int i,int count) {
    Layer root=a[i];
    for (int j=i*2+1;j<count;j=i*2+1) {
        if (j+1<count && a[j+1].depth>a[j].depth) j++;
        if (root.depth>=a[j].depth) break;
        a[i]=a[j];
        i=j;
    }
    a[i]=root;
}
static int buildPreview(P w,Clipboard *c) {
    if (!c->size || !c->roots) return 0;
    if (c->capacity<c->size) {
        int cap=16;
        while (cap<c->size) cap*=2;
        U stride=sizeof(PreviewItem)+sizeof(P)+sizeof(Layer);
        P mem=FN(P,0x2ebdbc,U)(stride*cap);
        if (!mem) return 0;
        if (c->preview) FN(void,0x2ebdf8,P,U)(c->preview,stride*c->capacity);
        c->preview=mem;
        c->capacity=cap;
    }
    PreviewItem *items=(PreviewItem*)c->preview;
    P *children=(P*)(items+c->size);
    Layer *order=(Layer*)(children+c->size);
    int roots=0;
    for (int i=0;i<c->size;i++) {
        Part *part=c->parts+i;
        P obj=(P)(items+i);
        for (int j=0;j<0x130;j+=8) AT(volatile U,obj,j)=0;
        PTR(obj,0x28)=part->def;
        AT(U,obj,0x48)=15; // Empty short name
        SHORT(obj,0x50)=part->x;
        SHORT(obj,0x52)=part->y;
        SHORT(obj,0x54)=part->parent<0?0:part->z;
        SHORT(obj,0x56)=part->turn;
        PTR(obj,0x58)=(P)children;
        // Skip grandchildren here. Each direct child needs one slot.
        for (int j=i+1;j<part->end;j=c->parts[j].end)
            *children++=(P)(items+j);
        PTR(obj,0x60)=PTR(obj,0x68)=(P)children;
        if (part->parent<0) order[roots++].index=i;
    }
    for (int k=0;k<roots;k++) {
        int i=order[k].index;
        Part *part=c->parts+i;
        P obj=(P)(items+i);
        // Give the native rotation routine its own held-item state. Its
        // child slot transforms and draw ordering match the final paste.
        if (spins(part)) {
            U held[11]={0};
            PTR(held,0)=obj;
            INT(held,0x18)=part->turn;
            for (int j=0;j<3;j++) PTR(held,0x20+8*j)=PTR(obj,0x58+8*j);
            for (int j=0;j<spins(part);j++)
                FN(B,0x44560,P,P,B)((P)held,w+0xe88,0);
            SHORT(obj,0x56)=INT(held,0x18);
        }
        int facing=SHORT(obj,0x56);
        order[k].depth=part->x+part->y+cols(part->def,facing)+rows(part->def,facing);
    }
    // Back to front, only when the snapshot or its angle changes.
    for (int i=roots/2;i>0;i--) sift(order,i-1,roots);
    for (int i=roots-1;i>0;i--) {
        Layer tmp=order[i];
        order[i]=order[0];
        order[0]=tmp;
        sift(order,0,i);
    }
    c->previewReady=1;
    return 1;
}
API B drawPreview(P gs,P camera) {
    B visible=FN(B,0x1cc300,P)(gs);
    Clipboard *c=CLIP;
    P w=gs-0x40;
    if (!visible || c->mode!=PREVIEW || !camera || PTR(w,0xeb8) || w[0x10b8])
        return visible;
    Rect cell=pointedCell(w);
    if (cell.x<0 || cell.y<0) return visible;
    if (!c->previewReady && !buildPreview(w,c)) return visible;
    PreviewItem *items=(PreviewItem*)c->preview;
    Layer *order=(Layer*)((P*)(items+c->size)+c->size);
    // Keep the sprites out of mouse hit testing and restore the crop output.
    B tracking=w[0x10a8];
    P crop=PTR(camera,0x90);
    w[0x10a8]=0;
    for (int k=0;k<c->roots;k++) {
        int i=order[k].index;
        Part *part=c->parts+i;
        P obj=(P)(items+i);
        Rect tile;
        FN(Rect*,0xb7f70,P,Rect*,P,int,int)(w,&tile,camera,cell.x+part->x,cell.y+part->y);
        // drawTileContents uses (24,12) logical pixels from the top left.
        Center center={tile.x+tile.w/2,tile.y+tile.w/4};
        FN(int,0x83a20,P,P,P,Center,int,unsigned,int,P)(
            w,camera,obj,center,SHORT(obj,0x56),0x94ffffffu,0,0);
    }
    w[0x10a8]=tracking;
    PTR(camera,0x90)=crop;
    return visible;
}
