// Ctrl+F fills empty or partially occupied 45U cabinets. The preview owns no game
// items. Rebuild it on confirmation before dereferencing any saved inventory.
enum { FILL_MODELS=512, FILL_SLOTS=128, FILL_RACKS=8192 };
typedef struct {
    P def,shop,*stored;
    int total,have;
    double price;
} FillSupply;
enum { AUTO_RACKS=-1, EMPTY_RACKS, PARTIAL_RACKS, ALL_RACKS };
typedef struct { short x,z; int kind; } FillStep;
typedef struct CabinetFill {
    P models[FILL_MODELS],targets[FILL_RACKS],items[2][MAX_PARTS];
    int count,index,racks,slots,scope,present;
    int end[FILL_RACKS];
    FillStep steps[MAX_PARTS],layout[FILL_SLOTS];
    FillSupply supply[2]; // device, shelf
    double cost;
    U signature;
    const char *error;
    int changed,priced;
    char name[128];
    Rect buttons[7];
    // Detached rack for the game's own slot and shelf calculations.
    _Alignas(8) B shell[0x130],child[FILL_SLOTS][0x130];
    P children[FILL_SLOTS];
} CabinetFill;

static void fillModels(CabinetFill *f,P n) {
    if (!n || n[0x19]) return;
    fillModels(f,PTR(n,0));
    for (P a=PTR(n,0x28);a!=PTR(n,0x30);a+=8) {
        P item=PTR(a,0),def=item?PTR(item,0x28):0;
        if (!def || PTR(item,0x58)!=PTR(item,0x60)) continue;
        int type=INT(def,0x234);
        if (type!=21 && type!=22) continue;
        int i=0;
        while (i<f->count && f->models[i]!=def) i++;
        if (i==f->count && i<FILL_MODELS) f->models[f->count++]=def;
        if (f->index<f->count && f->models[f->index]==def && !f->name[0]) {
            String *s=(String*)(item+0x30);
            if (s->len && s->len<sizeof(f->name)) append(f->name,chars(s));
        }
    }
    fillModels(f,PTR(n,16));
}

// Use a max heap so repeated picks prefer worn units without rescanning
// the garage for every device in a large room.
static void siftStored(P *v,int i,int n) {
    while (2*i+1<n) {
        int j=2*i+1;
        if (j+1<n && DBL(v[j+1],0x20)>DBL(v[j],0x20)) ++j;
        if (DBL(v[i],0x20)>=DBL(v[j],0x20)) break;
        P temp=v[i];v[i]=v[j];v[j]=temp;
        i=j;
    }
}
static P takeUnit(P w,FillSupply *s) {
    if (!s->have) return buyOne(w,s->shop,s->price);
    P unit=s->stored[0];
    s->stored[0]=s->stored[--s->have];
    siftStored(s->stored,0,s->have);
    return unit;
}
static int countSupply(P w,FillSupply *s,int need) {
    s->have=0;s->price=0;s->shop=0;
    if (!need) return 1;
    P head=PTR(w,0x800);
    int key=INT(s->def,0x230);
    for (P n=head?PTR(head,8):0;n && !n[0x19];) {
        int k=INT(n,0x20);
        if (key!=k) { n=PTR(n,key<k?0:16);continue; }
        for (P a=PTR(n,0x28);a!=PTR(n,0x30);a+=8) {
            P item=PTR(a,0);
            if (!item || PTR(item,0x28)!=s->def || PTR(item,0x58)!=PTR(item,0x60)) continue;
            if (s->have==MAX_PARTS) return 0;
            s->stored[s->have++]=item;
        }
        break;
    }
    if (s->have>=need) return 1;
    s->shop=stock(w,s->def);
    if (!s->shop || PTR(s->shop,0x28)!=s->def) return 0;
    double usd=FN(double,0x19e160,P)(s->shop);
    s->price=FN(double,0x1b99c0,P,double)(w+0x40,usd);
    return s->price>0 && s->price<1e12;
}
// Use the same horizontal coordinate as Item::findRackSpace. Retain the
// original child pointers only for reading. New slots belong to the preview.
static int cabinetX(P obj) {
    return SHORT(obj,0x50)+SHORT(obj,0x52);
}
static int fitsCabinet(P rackDef,P model,int x,int z) {
    return model && x>=0 && z>=0 && INT(model,0)>0 && INT(model,8)>0 &&
        INT(model,0)<=INT(rackDef,0)-x && INT(model,8)<=INT(rackDef,8)-z;
}
static int vacant(CabinetFill *f,int n,P model,int x,int z) {
    if (!fitsCabinet(PTR(f->shell,0x28),model,x,z)) return 0;
    for (int j=0;j<n;j++) {
        P obj=f->children[j],def=PTR(obj,0x28);
        int u=cabinetX(obj),v=SHORT(obj,0x54);
        if (x<u+INT(def,0) && u<x+INT(model,0) &&
            z<v+INT(def,8) && v<z+INT(model,8)) return 0;
    }
    return 1;
}
static int nextSlot(CabinetFill *f,int n,int kind,Placement *p) {
    P model=f->supply[kind].def,shell=f->shell;
    if (!model) return 0;
    PTR(shell,0x60)=(P)(f->children+n);
    FN(Placement*,0x19cae0,P,Placement*,P,P,P)(shell,p,model,0,0);
    FN(void,0x6b20,String*)(&p->error);
    return p->ok && p->parent==shell && !p->y && vacant(f,n,model,p->x,p->z);
}
static int needsShelf(CabinetFill *f,int n,int z) {
    if (!z) return 0;
    // The game's shelf check also returns true on a bare shelf. Do not
    // duplicate one, even if its row is entirely empty.
    for (int i=0;i<n;i++) {
        P obj=f->children[i],def=PTR(obj,0x28);
        if ((def==f->supply[1].def || INT(def,0x2b4)==5) &&
            SHORT(obj,0x54)+INT(def,8)==z) return 0;
    }
    return FN(B,0x1a3810,P,int)(f->shell,z);
}
// ASICs and FPGAs (support type 6) cannot directly support another
// device. The native finder rejects the next device before it can suggest
// a shelf. Try a full-width shelf on the detached preview only. It becomes
// part of the quote only if the next device fits immediately above it.
static int shelfAboveMiners(CabinetFill *f,int n,Placement *p) {
    P rack=PTR(f->shell,0x28),shelf=f->supply[1].def,model=f->supply[0].def;
    if (!shelf || INT(shelf,0)!=INT(rack,0) || INT(shelf,8)!=1) return 0;
    int level=0;
    for (int i=0;i<n;i++) {
        P item=f->children[i],def=PTR(item,0x28);
        int top=SHORT(item,0x54)+INT(def,8);
        if (top>level) level=top;
    }
    if (!vacant(f,n,shelf,0,level) || !fitsCabinet(rack,model,0,level+1)) return 0;
    int covered=0;
    for (int i=0;i<n;i++) {
        P item=f->children[i],def=PTR(item,0x28);
        if (SHORT(item,0x54)+INT(def,8)!=level) continue;
        if (INT(def,0x2b4)!=6) return 0;
        covered+=INT(def,0);
    }
    if (covered!=INT(rack,0) || !needsShelf(f,n,level)) return 0;
    p->x=0;p->z=(short)level;
    return 1;
}
static int cabinetSlots(CabinetFill *f,P rack) {
    P def=PTR(rack,0x28);
    PTR(f->shell,0x28)=def;
    int used=0;
    for (P a=PTR(rack,0x58);a!=PTR(rack,0x60);a+=8) {
        P obj=PTR(a,0);
        if (!obj || used>=FILL_SLOTS || !fitsCabinet(def,PTR(obj,0x28),
            cabinetX(obj),SHORT(obj,0x54))) return 0;
        f->children[used++]=obj;
    }
    int count=0,pending=-1;
    for (int n=used;n<FILL_SLOTS;n++) {
        Placement p;
        int device=nextSlot(f,n,0,&p);
        if (pending>=0 && (!device || p.z!=pending)) break;
        int shelf=!device || needsShelf(f,n,p.z);
        if (shelf) {
            if (pending>=0) break;
            if (!device) {
                if (!shelfAboveMiners(f,n,&p)) break;
            } else {
                int level=p.z;
                if (!nextSlot(f,n,1,&p) || p.z!=level) break;
            }
            pending=p.z+INT(f->supply[1].def,8);
        } else {
            pending=-1;
            count=n-used+1;
        }
        P child=f->child[n];
        PTR(child,0x28)=f->supply[shelf].def;
        SHORT(child,0x50)=p.x;SHORT(child,0x54)=p.z;
        f->children[n]=child;
        f->layout[n-used]=(FillStep){p.x,p.z,shelf};
    }
    return count; // Exclude a trailing shelf without a device above it.
}
static int sameContents(P a,P b) {
    P i=PTR(a,0x58),j=PTR(b,0x58);
    while (i!=PTR(a,0x60) && j!=PTR(b,0x60)) {
        P x=PTR(i,0),y=PTR(j,0);
        if (!x || !y || PTR(x,0x28)!=PTR(y,0x28) || cabinetX(x)!=cabinetX(y) ||
            SHORT(x,0x54)!=SHORT(y,0x54)) return 0;
        i+=8;j+=8;
    }
    return i==PTR(a,0x60) && j==PTR(b,0x60);
}
static const char *fillQuote(P w,CabinetFill *f) {
    int ru=OPT->ru;
    f->present=f->count=f->racks=f->slots=0;
    f->priced=0;f->signature=0;f->cost=0;f->name[0]=0;
    for (int i=0;i<2;i++) {
        f->supply[i].total=f->supply[i].have=0;
        f->supply[i].stored=f->items[i];
        P head=PTR(w,i?0x800:0x420);
        if (head) fillModels(f,PTR(head,8));
    }
    if (!f->count) return ru?"Нет ASIC и FPGA":"No ASICs or FPGAs available";
    if (f->index>=f->count) { f->index=0;return fillQuote(w,f); }
    P rack=localDefinition(w,1),room=POP->room;
    if (!rack) return ru?"Нет шкафов 45U":"45U cabinets unavailable";
    String id={"shelf2x1",8,15};
    f->supply[0].def=f->models[f->index];
    f->supply[1].def=FN(P,0x169100,P,String*)(w+0xe88,&id);
    if (f->scope==AUTO_RACKS) {
        f->scope=PARTIAL_RACKS;
        for (P a=PTR(room,0x148);a!=PTR(room,0x150);a+=8) {
            P obj=PTR(a,0);
            if (obj && PTR(obj,0x28)==rack && PTR(obj,0x58)==PTR(obj,0x60)) {
                f->scope=EMPTY_RACKS;break;
            }
        }
    }
    P previous=0;
    int count=0;
    for (P a=PTR(room,0x148);a!=PTR(room,0x150);a+=8) {
        P item=PTR(a,0);
        if (!item || PTR(item,0x28)!=rack || (unsigned)SHORT(item,0x56)>3) continue;
        f->present=1;
        int partial=PTR(item,0x58)!=PTR(item,0x60);
        if (f->scope!=ALL_RACKS && partial!=f->scope) continue;
        // Consecutive identical builds share a calculation, never inventory.
        if (!previous || !sameContents(previous,item)) count=cabinetSlots(f,item);
        previous=item;
        if (!count) continue;
        if (f->racks==FILL_RACKS || f->slots+count>MAX_PARTS)
            return ru?"Слишком много предметов":"Too many items";
        f->targets[f->racks]=item;
        f->signature=f->signature*131+(U)item;
        f->signature=f->signature*131+SHORT(item,0x56);
        for (int i=0;i<count;i++) {
            FillStep step=f->layout[i];
            f->steps[f->slots++]=step;
            ++f->supply[step.kind].total;
            f->signature=f->signature*131+step.kind+2*step.x+256*step.z;
        }
        f->end[f->racks++]=f->slots;
    }
    if (!f->present) return ru?"Нет шкафов 45U":"No 45U cabinets";
    if (!f->racks) return ru?"Нет подходящих мест":"No suitable slots";
    int missing=0;
    for (int i=0;i<2;i++) {
        FillSupply *s=f->supply+i;
        int total=s->total;
        if (!countSupply(w,s,total)) missing=1;
        if (total>s->have) f->cost+=s->price*(total-s->have);
    }
    if (missing) return ru?"Не хватает товаров в магазине":"Not enough stock in the shop";
    f->priced=1;
    if (f->cost>0 && !(f->cost<=FN(double,0x1b9bf0,P)(w+0x40)))
        return ru?"Недостаточно денег":"Insufficient funds";
    return 0;
}
static void openFill(P w,P room) {
    if (!CLIP->fill) {
        CabinetFill *newFill=(CabinetFill*)FN(P,0x2ebdbc,U)(sizeof(CabinetFill));
        if (newFill) {
            for (U j=0;j<sizeof(newFill->shell);j+=8) AT(volatile U,newFill->shell,j)=0;
            for (U j=0;j<sizeof(newFill->child);j+=8) AT(volatile U,newFill->child,j)=0;
            PTR(newFill->shell,0x58)=(P)newFill->children;
            PTR(newFill->shell,0x68)=(P)(newFill->children+FILL_SLOTS);
            CLIP->fill=newFill;
        }
    }
    CabinetFill *f=CLIP->fill;
    if (!f) { notify(OPT->ru?"Недостаточно памяти":"Out of memory");return; }
    f->index=f->changed=0;f->scope=AUTO_RACKS;
    POP->room=room;POP->shown=OPT->held=0;
    f->error=fillQuote(w,f);
    if (!f->present || !f->count) { POP->room=0;notify(f->error);return; }
    POP->filling=1;
}
static int installUnits(P w,P room,CabinetFill *f) {
    for (int i=0;i<2;i++) {
        FillSupply *s=f->supply+i;
        for (int j=s->have/2;j>0;j--) siftStored(s->stored,j-1,s->have);
    }
    for (int r=0;r<f->racks;r++) {
        P rack=f->targets[r];
        int turn=SHORT(rack,0x56);
        for (int i=r?f->end[r-1]:0;i<f->end[r];i++) {
            FillStep step=f->steps[i];
            P item=takeUnit(w,f->supply+step.kind);
            if (!item) return 0;
            // The native slot finder swaps local X/Y on odd quarter turns.
            short offset=step.x;
            Placement p;
            p.ok=1;p.parent=rack;p.x=(turn&1)?0:offset;p.y=(turn&1)?offset:0;
            p.z=step.z;
            p.error.buf[0]=0;p.error.len=0;p.error.cap=15;
            SHORT(item,0x56)=turn;
            P pair[2]={item,0};
            FN(void,0x48310,P,P,int)(w+0xeb8,item,0);
            INT(w,0xecc)=SHORT(rack,0x50);
            INT(w,0xec8)=SHORT(rack,0x52);
            FN(void,0xc5c30,P,P,P*,Placement*)(w,room,pair,&p);
        }
    }
    FN(void,0x29cfe0,P)(PTR(w,0x30));
    return 1;
}
static void fillClick(P w,P pos) {
    CabinetFill *f=CLIP->fill;
    int i=0;
    while (i<7 && !inside(pos,f->buttons[i])) ++i;
    if (i==7) return;
    P room=POP->room;
    // Ctrl+F already captured the room. Moving to a dialog button can
    // invalidate the floor cursor even though the room is still valid.
    if (!i || !contains(PTR(w,0x360),PTR(w,0x368),room) || PTR(w,0xeb8) ||
        w[0x10b8] || CLIP->mode) { dismiss();return; }
    POP->shown=f->changed=0;
    P model=f->models[f->index];
    U signature=f->signature;
    double price=f->cost;
    int a=f->supply[0].have,b=f->supply[1].have;
    int wasBlocked=!!f->error;
    if (i>=4) f->scope=i-4;
    if (i<3) f->index=(f->index+f->count+(i==1?-1:1))%f->count;
    f->error=fillQuote(w,f);
    if (!f->count || !f->present) { dismiss();notify(f->error);return; }
    if (i!=3 || f->error) return;
    if (wasBlocked || model!=f->models[f->index] || signature!=f->signature ||
        a!=f->supply[0].have || b!=f->supply[1].have || price!=f->cost) {
        f->changed=1;return;
    }
    dismiss();
    if (installUnits(w,room,f)) notify(OPT->ru?"Шкафы заполнены":"Cabinets filled");
    else notify(OPT->ru?"Заполнение прервано":"Fill interrupted");
}
static void fillDraw(P w,P pos) {
    CabinetFill *f=CLIP->fill;
    P assets=PTR(w,0x30),cam=PTR(assets,0x11e0);
    int ru=OPT->ru;
    if (!cam || !PTR(cam,0x18)) { dismiss();return; }
    int width=INT(cam,0x30),height=INT(cam,0x34);
    int size=width<440?width-12:428,h=316;
    if (size<330 || height<h+6) {
        dismiss();notify(ru?"Увеличьте размер окна":"Enlarge the game window");return;
    }
    int x=(width-size)/2,y=(height-h)/2;
    fillBox(cam,(Rect){x-3,y-3,size+6,h+6},0xff19110a);
    fillBox(cam,(Rect){x,y,size,h},0xff372618);
    fillBox(cam,(Rect){x,y,size,32},0xff916f3b);
    caption(assets,(Rect){x,y,size,32},ru?"ЗАПОЛНИТЬ ШКАФЫ 45U":"FILL 45U CABINETS",1);
    int tab=(size-28)/3;
    for (int i=0;i<3;i++) {
        Rect b={x+12+i*(tab+2),y+38,tab,28};
        f->buttons[4+i]=b;
        unsigned color=f->scope==i?0xff137600:0xff644529;
        if (inside(pos,b)) color+=0x001d1d1d;
        fillBox(cam,b,color);
        const char *label=i==0?(ru?"Пустые":"Empty"):i==1?(ru?"Неполные":"Partial"):(ru?"Все":"All");
        caption(assets,b,label,1);
    }
    y+=36;
    char text[128];
    char *end=digits(text,f->index+1,0);
    digits(append(end," / "),f->count,0);
    caption(assets,(Rect){x+12,y+35,size-24,21},text,2);
    digits(append(text,ru?"К заполнению · ":"Cabinets to fill · "),f->racks,1);
    caption(assets,(Rect){x+12,y+35,size-24,21},text,0);
    const char *kind=INT(f->models[f->index],0x234)==21?"ASIC":"FPGA";
    fillBox(cam,(Rect){x+50,y+61,size-100,30},0xff21150e);
    caption(assets,(Rect){x+50,y+61,size-100,30},f->name[0]?f->name:kind,1);
    int col=(size-24)/4;
    for (int j=0;j<4;j++) {
        const char *title=j==0?(ru?"Предмет":"Item"):j==1?(ru?"Всего":"Total"):
            j==2?(ru?"Из гаража":"Garage"):(ru?"Купить":"Buy");
        Rect box={x+12+j*col,y+99,col,24};
        caption(assets,box,title,j?2:0);
        for (int k=0;k<2;k++) {
            FillSupply *s=f->supply+k;
            int total=s->total,used=s->have<total?s->have:total;
            digits(text,j==1?s->total:j==2?used:total-used,1);
            box.y+=24;
            caption(assets,box,j?text:k?(ru?"Полки":"Shelves"):kind,j?2:0);
        }
    }
    fillBox(cam,(Rect){x+12,y+176,size-24,1},0xff916f3b);
    Rect cost={x+12,y+180,size-24,25};
    caption(assets,cost,ru?"К оплате":"Total cost",0);
    formatAmount(text,(U)(f->cost*100+.5)/100.,1);
    caption(assets,cost,f->priced?text:"—",2);
    const char *note=f->error?f->error:f->changed?(ru?"Расчёт изменился":"Quote updated"):
        (ru?"Монтаж выполнят сотрудники":"Staff will mount the devices");
    caption(assets,(Rect){x+8,y+205,size-16,23},note,1);
    int half=(size-32)/2;
    f->buttons[0]=(Rect){x+12,y+236,half,32};
    f->buttons[1]=(Rect){x+12,y+61,36,30};
    f->buttons[2]=(Rect){x+size-48,y+61,36,30};
    f->buttons[3]=(Rect){x+size-12-half,y+236,half,32};
    for (int i=0;i<4;i++) {
        Rect b=f->buttons[i];
        unsigned color=!i?0xff7c2673:i<3?0xff916f3b:f->error?0xff544e47:0xff137600;
        if (inside(pos,b)) color+=0x001d1d1d;
        fillBox(cam,b,color);
        caption(assets,b,!i?(ru?"Отмена (Esc)":"Cancel (Esc)"):i==1?"<":i==2?">":
            f->error?(ru?"Обновить":"Refresh"):(ru?"Заполнить":"Fill"),1);
    }
    POP->shown=1;
}
