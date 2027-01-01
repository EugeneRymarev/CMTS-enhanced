// Only the layout crosses the application boundary. Definitions, slots,
// price and inventory always come from the current game session.
typedef unsigned short Wide;
typedef struct Layout {
    int width,height,racks,ac;
    B cells[10000];
} Layout;

static int readSize(const Wide *s) {
    int n=0;
    for (int i=0;i<3;i++) {
        if (s[i]<'0' || s[i]>'9') return 0;
        n=10*n+s[i]-'0';
    }
    return n<=100?n:0;
}
// 0 = ordinary clipboard text, -1 = malformed plan, 1 = valid.
static int decodeLayout(const Wide *s,U capacity,Layout *out) {
    const char *tag="CMTS-PLAN/";
    if (capacity<10) return 0;
    for (int i=0;i<10;i++) if (s[i]!=tag[i]) return 0;
    if (capacity<29 || s[10]!='1' || s[11]!=':' || s[18]!=':') return -1;
    int w=readSize(s+12),h=readSize(s+15),end=19+w*h;
    if (!w || !h || capacity<(U)end+10 || s[end]!=':' || s[end+9]) return -1;
    unsigned hash=2166136261u;
    for (int i=0;i<end;i++) hash=(hash^s[i])*16777619u;
    for (int j=0;j<8;j++)
        if (s[end+1+j]!="0123456789abcdef"[(hash>>(28-4*j))&15]) return -1;
    int racks=0,ac=0;
    for (int i=0;i<w*h;i++) {
        int v=s[19+i];
        if (v=='-') {
            int left=i%w && (s[18+i]=='0'||s[18+i]=='2');
            int above=i>=w && (s[19+i-w]=='1'||s[19+i-w]=='3');
            if (left+above!=1) return -1;
        } else if (v=='4') ac++;
        else if (v>='0' && v<='3') {
            if (v&1) { if (i+w>=w*h || s[19+i+w]!='-') return -1; }
            else if (i%w==w-1 || s[20+i]!='-') return -1;
            racks++;
        } else if (v!='.') return -1;
    }
    if (!racks && !ac) return -1;
    out->width=w; out->height=h; out->racks=racks; out->ac=ac;
    for (int i=0;i<w*h;i++) out->cells[i]=(B)s[19+i];
    return 1;
}

static P systemFunction(const Wide *library,const char *name) {
    P mod=SDL(P,0x33e1b0,const Wide*)(library);
    return mod?SDL(P,0x33e1a8,P,const char*)(mod,name):0;
}
static unsigned sequence(void) {
    unsigned (*number)(void)=(void*)systemFunction(L"user32.dll","GetClipboardSequenceNumber");
    return number?number():0;
}
static int readLayout(Layout *out,unsigned *number) {
    int (*openClip)(P)=(void*)systemFunction(L"user32.dll","OpenClipboard");
    int (*closeClip)(void)=(void*)systemFunction(L"user32.dll","CloseClipboard");
    P (*get)(int)=(void*)systemFunction(L"user32.dll","GetClipboardData");
    U (*size)(P)=(void*)systemFunction(L"kernel32.dll","GlobalSize");
    Wide *(*lock)(P)=(void*)systemFunction(L"kernel32.dll","GlobalLock");
    int (*unlock)(P)=(void*)systemFunction(L"kernel32.dll","GlobalUnlock");
    if (!openClip || !closeClip || !get || !size || !lock || !unlock || !openClip(0)) return -2;
    P block=get(13); // CF_UNICODETEXT
    int result=0;
    if (block) {
        U capacity=size(block)/sizeof(Wide);
        const Wide *s=lock(block);
        result=s?decodeLayout(s,capacity,out):-2;
        if (s) unlock(block);
    }
    *number=sequence();
    closeClip();
    return result;
}
static P localDefinition(P w,int rack) {
    String id={"rack2x1x45U",11,15};
    if (!rack) { id.buf[0]='a';id.buf[1]='c';id.buf[2]=0;id.len=2; }
    return FN(P,0x169100,P,String*)(w+0xe88,&id);
}
// Check the actual top-level inventory, including the item behind a stack.
// A stale hover or an item from a different tab must never be dereferenced.
static int inGarage(P w,P item,P def) {
    P head=PTR(w,0x800);
    int key=INT(def,0x230);
    for (P n=head?PTR(head,8):0;n && !n[0x19];) {
        int k=INT(n,0x20);
        if (key==k) return contains(PTR(n,0x28),PTR(n,0x30),item);
        n=PTR(n,key<k?0:16);
    }
    return 0;
}
static void previewLayout(P w,P room,P sample,int empty) {
    Clipboard *c=CLIP;
    Layout *l=c->layout;
    int ru=OPT->ru;
    P ac=0,rack=0;
    if (l->racks) {
        rack=(empty || sample)?localDefinition(w,1):0;
        if (!empty && (!rack || !(room?rootIn(room,sample):inGarage(w,sample,rack)) ||
            PTR(sample,0x28)!=rack || (unsigned)SHORT(sample,0x56)>3)) {
            notify(ru?"Выберите шкаф 45U в гараже или помещении":"Select a 45U cabinet in the garage or room");
            return;
        }
        if (!rack) goto unavailable;
        for (int t=0;t<4;t++) if (cols(rack,t)!=2-(t&1) || rows(rack,t)!=1+(t&1)) goto unavailable;
    }
    if (l->ac) {
        ac=localDefinition(w,0);
        if (!ac || cols(ac,0)!=1 || rows(ac,0)!=1) goto unavailable;
    }
    c->mode=c->cut=c->size=c->roots=c->rotation=c->previewReady=c->frames=0;
    c->firstRoom=c->source=0;
    c->width=l->width;c->height=l->height;
    c->left=c->top=0;
    for (int i=0;i<l->width*l->height;i++) {
        int d=l->cells[i]-'0';
        if (d<0) continue;
        int index=c->size;
        if (index>=MAX_PARTS) goto large;
        Part *p=c->parts+index;
        if (d==4 || empty) {
            // Leaf roots match empty garage items only. Shop prices and
            // availability are resolved by the normal reservation pass.
            p->item=p->model=0;p->parent=-1;
            p->def=d==4?ac:rack;
            p->turn=d==4?0:d;
            p->spin=0;
            p->end=++c->size;c->roots++;c->meta[index].status=0;
        } else {
            if (!shape(sample,-1,0)) goto large;
            // Match stored assemblies in the sample's original orientation.
            // Apply the per-cabinet turn through the game's slot rotation.
            p->spin=(d+4-p->turn)&3;
        }
        p->x=i%l->width;p->y=i/l->width;p->z=0;
    }
    if (!plan(w,0)) goto unavailable;
    c->mode=PREVIEW;
    return;
large:
    notify(ru?"Слишком много деталей · скопируйте блок":"Too many parts · copy a block");
    c->size=c->roots=c->mode=0;
    return;
unavailable:
    c->size=c->roots=c->mode=0;
    notify(ru?"Модель недоступна":"Model unavailable");
}
// Do not reread the same system data after an internal copy or rotation.
// Ctrl+Shift+V explicitly starts a new import, including template selection.
static int importPlan(P w,int req) {
    int force=req!=25;
    Clipboard *c=CLIP;
    unsigned token=sequence();
    if (!force && token && token==c->sequence && c->size) return 0;
    if (!c->layout) c->layout=FN(Layout*,0x2ebdbc,U)(sizeof(Layout));
    int result=c->layout?readLayout(c->layout,&token):-2;
    if (!result && !force) return 0;
    cancelArea();
    int ru=OPT->ru;
    if (result==-2) notify(ru?"Не удаётся прочитать буфер · повторите Ctrl+V":"Clipboard busy · retry Ctrl+V");
    else if (result!=1) notify(ru?"Скопируйте схему из планировщика":"Copy a valid layout from the planner");
    else if (!prepareArea(c)) notify(ru?"Недостаточно памяти":"Out of memory");
    else {
        c->sequence=token;
        c->size=c->roots=0;
        c->mode=SAMPLE;
        if (!c->layout->racks || req==IMPORT_EMPTY) previewLayout(w,0,0,1);
    }
    return 1;
}
