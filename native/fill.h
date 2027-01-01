// Ctrl+F fills only completely empty 45U cabinets. The preview owns no game
// items. Rebuild it on confirmation before dereferencing any saved inventory.
enum { FILL_MODELS=512, FILL_SLOTS=128, FILL_RACKS=8192 };
typedef struct {
    P def,shop,*stored;
    int each,have;
    double price;
} FillSupply;
typedef struct CabinetFill {
    P models[FILL_MODELS],targets[FILL_RACKS],items[2][MAX_PARTS];
    int count,index,racks,slots;
    FillSupply supply[2]; // device, shelf
    double cost;
    U signature;
    const char *error;
    int changed,priced;
    char name[128];
    Rect buttons[4];
    // Detached rack for the game's own slot and shelf calculations.
    _Alignas(8) B shell[0x130],child[FILL_SLOTS][0x130];
    P children[FILL_SLOTS];
    int kind[FILL_SLOTS];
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
static int cabinetSlots(CabinetFill *f,P def) {
    P shell=f->shell;
    for (int i=0;i<0x130;i+=8) AT(volatile U,shell,i)=0;
    PTR(shell,0x28)=def;
    PTR(shell,0x58)=PTR(shell,0x60)=(P)f->children;
    PTR(shell,0x68)=(P)(f->children+FILL_SLOTS);
    int shelf=0;
    for (int i=0;i<FILL_SLOTS;i++) {
        P model=f->supply[shelf].def;
        if (!model || INT(model,0)<=0 || INT(model,8)<=0) return 0;
        Placement p;
        FN(Placement*,0x19cae0,P,Placement*,P,P,P)(shell,&p,model,0,0);
        FN(void,0x6b20,String*)(&p.error);
        if (!p.ok) {
            if (f->slots<i) --f->supply[1].each;
            return f->slots>0 && !shelf;
        }
        if (p.parent!=shell || p.x<0 || p.y || p.z<0 ||
            p.x+INT(model,0)>INT(def,0) || p.z+INT(model,8)>INT(def,8)) return 0;
        P child=f->child[i];
        for (int j=0;j<0x130;j+=8) AT(volatile U,child,j)=0;
        PTR(child,0x28)=model;
        SHORT(child,0x50)=p.x;SHORT(child,0x54)=p.z;
        f->children[i]=child;PTR(shell,0x60)+=8;
        f->kind[i]=shelf;
        ++f->supply[shelf].each;
        // Commit only levels which actually fit another device.
        if (!shelf) f->slots=i+1;
        int top=p.z+INT(model,8);
        shelf=!shelf && INT(def,8)-top>INT(model,8) &&
            FN(B,0x1a3810,P,int)(shell,top);
    }
    return 0;
}
static const char *fillQuote(P w,CabinetFill *f) {
    int ru=OPT->ru;
    f->count=f->racks=f->slots=0;
    f->priced=0;f->signature=0;f->cost=0;f->name[0]=0;
    for (int i=0;i<2;i++) {
        f->supply[i].each=f->supply[i].have=0;
        f->supply[i].stored=f->items[i];
        P head=PTR(w,i?0x800:0x420);
        if (head) fillModels(f,PTR(head,8));
    }
    if (!f->count) return ru?"Нет ASIC и FPGA":"No ASICs or FPGAs available";
    if (f->index>=f->count) { f->index=0;return fillQuote(w,f); }
    P rack=localDefinition(w,1),room=POP->room;
    if (!rack) return ru?"Нет шкафов 45U":"45U cabinets unavailable";
    for (P a=PTR(room,0x148);a!=PTR(room,0x150);a+=8) {
        P item=PTR(a,0);
        if (!item || PTR(item,0x28)!=rack || PTR(item,0x58)!=PTR(item,0x60)) continue;
        if (f->racks==FILL_RACKS || (unsigned)SHORT(item,0x56)>3)
            return ru?"Проверьте шкафы":"Check cabinets";
        f->targets[f->racks++]=item;
        f->signature=f->signature*131+(U)item;
    }
    if (!f->racks) return ru?"Нет пустых шкафов 45U":"No empty 45U cabinets";
    String id={"shelf2x1",8,15};
    f->supply[0].def=f->models[f->index];
    f->supply[1].def=FN(P,0x169100,P,String*)(w+0xe88,&id);
    if (!cabinetSlots(f,rack)) return ru?"Модель не подходит":"Model does not fit";
    if (f->slots*f->racks>MAX_PARTS) return ru?"Слишком много предметов":"Too many items";
    int missing=0;
    for (int i=0;i<2;i++) {
        FillSupply *s=f->supply+i;
        int total=s->each*f->racks;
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
    if (!CLIP->fill) CLIP->fill=(CabinetFill*)FN(P,0x2ebdbc,U)(sizeof(CabinetFill));
    CabinetFill *f=CLIP->fill;
    if (!f) { notify(OPT->ru?"Недостаточно памяти":"Out of memory");return; }
    f->index=f->changed=0;
    POP->room=room;POP->shown=OPT->held=0;
    f->error=fillQuote(w,f);
    if (!f->racks || !f->count) { POP->room=0;notify(f->error);return; }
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
        for (int i=0;i<f->slots;i++) {
            P item=takeUnit(w,f->supply+f->kind[i]);
            if (!item) return 0;
            // The native slot finder swaps local X/Y on odd quarter turns.
            short offset=SHORT(f->child[i],0x50);
            Placement p;
            p.ok=1;p.parent=rack;p.x=(turn&1)?0:offset;p.y=(turn&1)?offset:0;
            p.z=SHORT(f->child[i],0x54);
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
    while (i<4 && !inside(pos,f->buttons[i])) ++i;
    if (i==4) return;
    P room=POP->room;
    if (!i || !contains(PTR(w,0x360),PTR(w,0x368),room) || PTR(w,0xeb8) ||
        w[0x10b8] || CLIP->mode || !FN(B,0x1cc300,P)(w+0x40)) { dismiss();return; }
    POP->shown=f->changed=0;
    P model=f->models[f->index];
    U signature=f->signature;
    double price=f->cost;
    int a=f->supply[0].have,b=f->supply[1].have;
    int wasBlocked=!!f->error;
    if (i<3) f->index=(f->index+f->count+(i==1?-1:1))%f->count;
    f->error=fillQuote(w,f);
    if (!f->count || !f->racks) { dismiss();notify(f->error);return; }
    if (i<3 || f->error) return;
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
    int size=width<440?width-12:428,h=280;
    if (size<330 || height<h+6) {
        dismiss();notify(ru?"Увеличьте размер окна":"Enlarge the game window");return;
    }
    int x=(width-size)/2,y=(height-h)/2;
    fillBox(cam,(Rect){x-3,y-3,size+6,h+6},0xff19110a);
    fillBox(cam,(Rect){x,y,size,h},0xff372618);
    fillBox(cam,(Rect){x,y,size,32},0xff916f3b);
    caption(assets,(Rect){x,y,size,32},ru?"ЗАПОЛНИТЬ ШКАФЫ 45U":"FILL 45U CABINETS",1);
    char text[128];
    char *end=digits(text,f->index+1,0);
    digits(append(end," / "),f->count,0);
    caption(assets,(Rect){x+12,y+35,size-24,21},text,2);
    digits(append(text,ru?"Пустых шкафов · ":"Empty cabinets · "),f->racks,1);
    caption(assets,(Rect){x+12,y+35,size-24,21},text,0);
    const char *kind=INT(f->models[f->index],0x234)==21?"ASIC":"FPGA";
    fillBox(cam,(Rect){x+50,y+61,size-100,30},0xff21150e);
    caption(assets,(Rect){x+50,y+61,size-100,30},f->name[0]?f->name:kind,1);
    int col=(size-24)/4;
    for (int j=0;j<4;j++) {
        const char *title=j==0?(ru?"Предмет":"Item"):j==1?(ru?"В шкаф":"Per rack"):
            j==2?(ru?"Из гаража":"Garage"):(ru?"Купить":"Buy");
        Rect box={x+12+j*col,y+99,col,24};
        caption(assets,box,title,j?2:0);
        for (int k=0;k<2;k++) {
            FillSupply *s=f->supply+k;
            int total=s->each*f->racks,used=s->have<total?s->have:total;
            digits(text,j==1?s->each:j==2?used:total-used,1);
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
