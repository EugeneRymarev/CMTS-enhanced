// Edges lie on grid lines. A negative normal means the interior is on
// the positive side of the line. Grid coordinates are never item origins.
static P wallTile(P room,int a,int x,int y) {
    int u=a?y:x, v=a?x:y;
    if ((unsigned)u>=(unsigned)INT(room,0x20) || (unsigned)v>=(unsigned)INT(room,0x24)) return 0;
    return PTR(room,8)+384*((U)v*INT(room,0x20)+u);
}
static int wallEdge(P room,int axis,int edge,int t,int side) {
    P in=wallTile(room,axis,edge-(side>0),t);
    P out=wallTile(room,axis,edge-(side<0),t);
    return in && in[0x18] && (!out || !out[0x18]);
}
static float wallCoord(Wall *v,int a) {
    return ((v->my-v->oy)+(a?.5f:-.5f)*(v->mx-v->ox))/v->step;
}
static int floorCoord(float z) { int i=(int)z; return i-(z<i); }
static int wallHit(P room,Wall *v) {
    float best=5;
    int hit=-1;
    for(int a=0;a<2;a++) {
        float u=wallCoord(v,a), t=wallCoord(v,!a);
        // Test the base first, then trace vertically down a visible back wall.
        for(int e=floorCoord(u);e<=floorCoord(u)+4;e++) {
            float off=e-u;
            if (off<-.55f || off>3.7f) continue;
            int k=floorCoord(t+off);
            for(int s=-1;s<=1;s+=2) {
                if(s>0 && off>.55f) continue;
                float score=off<0?-off:off;
                if(score>=best || !wallEdge(room,a,e,k,s))continue;
                v->axis=a;v->edge=e;v->side=s;v->anchor=u;
                best=score;hit=k;
            }
        }
    }
    if(hit<0)return 0;
    v->lo=hit;v->hi=hit+1;
    while(wallEdge(room,v->axis,v->edge,v->lo-1,v->side))v->lo--;
    while(wallEdge(room,v->axis,v->edge,v->hi,v->side))v->hi++;
    return 1;
}
static int wallFail(Wall *v,const char *s) {
    append(v->reason,s);v->valid=0;return 0;
}
typedef struct { P first,shop;int have,limit;P *queue; } Supply;
// The shop and the garage are category trees. Match only the requested
// floor definition; e.g. brick paving and ordinary paving are different.
static void wallStock(P node,int kind,Supply *s,int garage) {
    if(!node || node[0x19])return;
    wallStock(PTR(node,0),kind,s,garage);
    for(P it=PTR(node,0x28);it!=PTR(node,0x30);it+=8) {
        P item=PTR(it,0),def=item?PTR(item,0x28):0;
        if(!def || INT(def,0x234)!=23 || INT(def,0x238)!=kind || (unsigned)SHORT(item,0x56)>3)continue;
        if(!garage){s->shop=item;break;}
        if(!s->first)s->first=item;
        if(s->queue && s->have<s->limit)s->queue[s->have]=item;
        s->have++;
    }
    wallStock(PTR(node,16),kind,s,garage);
}
static int wallCheck(P w,P room,Wall *v,int commit) {
    int ru=OPT->ru, grow=v->delta*v->side>0;
    int kind=grow?1:11, step=v->delta>0?1:-1;
    int depth=v->delta*step, span=v->hi-v->lo;
    v->valid=0;v->reason[0]=0;
    if(!depth || span<=0)return 0;
    if(depth>INT(room,0x20+4*v->axis) || depth>16384/span)
        return wallFail(v,ru?"За границей участка":"Outside property");
    int n=depth*span;
    for(int t=v->lo;t<v->hi;t++)
        if(!wallEdge(room,v->axis,v->edge,t,v->side))
            return wallFail(v,ru?"Стена изменилась":"Wall changed");
    if(wallEdge(room,v->axis,v->edge,v->lo-1,v->side)||wallEdge(room,v->axis,v->edge,v->hi,v->side))
        return wallFail(v,ru?"Стена изменилась":"Wall changed");
    if(!grow) {
        int inside=0;
        for(int y=0;y<INT(room,0x24)&&inside<=n;y++)for(int x=0;x<INT(room,0x20);x++)
            inside+=!!wallTile(room,0,x,y)[0x18];
        if(inside<=n)return wallFail(v,ru?"Оставьте часть помещения":"Keep part of the building");
    }
    Supply s={0};
    P garage=PTR(w,0x800),shop=PTR(w,0x420);
    if(garage)wallStock(PTR(garage,8),kind,&s,1);
    int need=n>s.have?n-s.have:0;
    if(need && shop)wallStock(PTR(shop,8),kind,&s,0);
    if(need && !s.shop)return wallFail(v,ru?"Материал недоступен в магазине":"Material unavailable in shop");
    double unit=need?FN(double,0x1b99c0,P,double)(w+0x40,FN(double,0x19e160,P)(s.shop)):0;
    double total=need*unit;
    if(need && (!(unit>0) || !(total<=FN(double,0x1b9bf0,P)(w+0x40))))
        return wallFail(v,ru?"Недостаточно денег":"Insufficient funds");
    if(commit && (total>v->amount+0.000001 || n!=v->count || need>v->buy))
        return wallFail(v,ru?"Стоимость изменилась":"Price changed");
    P sample=s.first?s.first:s.shop;
    // Check every cell against the unmodified room before buying anything.
    for(int j=0;j<n;j++) {
        int u=v->edge+step*(j/span)-(step<0),t=v->lo+j%span;
        int x=v->axis?t:u,y=v->axis?u:t;
        P tile=wallTile(room,0,x,y);
        if(!tile || !!tile[0x18]==grow)
            return wallFail(v,ru?"Другая стена или край участка":"Another wall or property boundary");
        if(PTR(tile,0))return wallFail(v,ru?"Сначала освободите клетки":"Clear occupied tiles first");
        String why; B to=0,from=0;
        FN(String*,0x1dde0,P,String*,P,int,int,P,B*,B*)(w,&why,room,x,y,sample,&to,&from);
        int ok=!why.len && !!to==grow && !!from!=grow;
        if(!ok)wallFail(v,why.len && why.len<sizeof(v->reason)?chars(&why):
                   (ru?"Строительство невозможно":"Cannot build here"));
        FN(void,0x6b20,String*)(&why);
        if(!ok)return 0;
        P pair[2]={sample,0};
        Placement place;
        int turn=INT(w,0xed0);
        INT(w,0xed0)=SHORT(sample,0x56);
        FN(Placement*,0xb0290,P,Placement*,P,P*,int,int)(w,&place,room,pair,x,y);
        INT(w,0xed0)=turn;
        ok=place.ok && !place.parent;
        FN(void,0x6b20,String*)(&place.error);
        if(!ok)return wallFail(v,ru?"Нельзя уложить покрытие":"Flooring blocked");
    }
    v->amount=total;v->count=n;v->buy=need;
    if(!commit){v->valid=1;return 1;}
    // Snapshot stable item addresses before changing any garage vector.
    P *queue=FN(P*,0x2ebdbc,U)((U)n*8);
    if(!queue)return wallFail(v,ru?"Недостаточно памяти":"Not enough memory");
    Supply reserved={0};
    reserved.limit=n;
    reserved.queue=queue;
    if(garage)wallStock(PTR(garage,8),kind,&reserved,1);
    if(reserved.have!=s.have){
        FN(void,0x2ebdf8,P*)(queue);
        return wallFail(v,ru?"Запас материалов изменился":"Stock changed");
    }
    for(int j=n-need;j<n;j++){
        queue[j]=buyOne(w,s.shop,unit);
        if(!queue[j]){
            FN(void,0x2ebdf8,P*)(queue);
            return wallFail(v,ru?"Покупка прервана · проверьте гараж":"Purchase stopped · check garage");
        }
    }
    for(int j=0;j<n;j++) {
        int u=v->edge+step*(j/span)-(step<0),t=v->lo+j%span;
        P pair[2]={queue[j],0};
        FN(void,0x48310,P,P,int)(w+0xeb8,queue[j],0);
        INT(w,0xecc)=v->axis?t:u;
        INT(w,0xec8)=v->axis?u:t;
        Placement place={1,0,0,0,0,0,{{0},0,15}};
        FN(void,0xc5c30,P,P,P*,Placement*)(w,room,pair,&place);
    }
    FN(void,0x2ebdf8,P*)(queue);
    FN(void,0x29cfe0,P)(PTR(w,0x30));
    return 1;
}
static void wallLine(P cam,Wall *v,int from,int to,int t,int end,unsigned color) {
    float k=v->axis?v->step:-v->step;
    int x=v->ox+(from-t)*k,y=v->oy+(from+t)*v->step*.5f;
    int a=v->ox+(to-end)*k,b=v->oy+(to+end)*v->step*.5f;
    FN(void,0x292630,P,unsigned*)(cam,&color);
    for(int i=-1;i<=1;i++) FN(int,0x2c81ff,P,int,int,int,int)(PTR(cam,0x18),x,y+i,a,b+i);
}
static void wallDraw(P w,Wall *v) {
    P assets=PTR(w,0x30),cam=PTR(assets,0x11e0);
    int ru=OPT->ru;
    if(!cam || !PTR(cam,0x18))return;
    int a=v->edge,b=a+v->delta;
    unsigned color=v->valid?0xff79ef6b:0xff5344ff;
    wallLine(cam,v,a,a,v->lo,v->hi,0xff42daff);
    if(v->delta) {
        wallLine(cam,v,b,b,v->lo,v->hi,color);
        wallLine(cam,v,a,b,v->lo,v->lo,color);
        wallLine(cam,v,a,b,v->hi,v->hi,color);
    }
    FN(void,0x292630,P,P)(cam,w+0xbaa);
    if(!v->drag){
        line(assets,ru?"Alt + ЛКМ · потяните стену":"Alt + LMB · drag wall",18,42,900,1);
        return;
    }
    char text[192];
    if(v->valid) {
        int grow=v->delta*v->side>0;
        char *q=append(text,grow?(ru?"Бетон  +":"Concrete  +"):(ru?"Брусчатка  -":"Pavement  -"));
        q=digits(q,v->count,0);q=append(q,ru?" кл.   Докупить ":" tiles   Buy ");
        q=digits(q,v->buy,0);q=append(q,"   $");
        formatAmount(q,(U)(v->amount*100+.5)/100.,1);
        line(assets,text,18,42,1200,1);
    } else if(v->reason[0])line(assets,v->reason,18,42,1200,1);
    else line(assets,ru?"Потяните стену внутрь или наружу":"Drag inward or outward",18,42,900,1);
    line(assets,ru?"Отпустите ЛКМ · применить    ПКМ / Esc · отмена":"Release LMB to apply    RMB / Esc to cancel",18,68,900,1);
}
static int wallAction(P w,P room,int action) {
    Wall *v=WALL;
    int ru=OPT->ru;
    if(!v->drag) {
        if(action>1 || !v->map || v->map!=room)return 0;
        if(!v->modState)v->modState=sdlFunction("SDL_GetModState");
        if(!v->modState || !(((int(*)(void))v->modState)()&0x300))return 0;
    }
    if(!room || room!=v->map || v->step<1 || !PTR(room,8) || room[0x90] ||
       PTR(w,0xeb8) || w[0x10b8] || CLIP->mode || CLIP->request ||
       !FN(B,0x1cc300,P)(w+0x40) || (v->drag && v->room!=room)){
        int held=v->drag; v->drag=0;return held;
    }
    if(!v->drag) {
        if(!wallHit(room,v)){
            if(!action)return 0;
            notify(ru?"Нажмите у основания стены":"Click at the foot of a wall");return 1;
        }
        if(!action){v->seen=1;v->delta=0;CLIP->frames=0;return 1;}
        if(!v->focus)v->focus=sdlFunction("SDL_GetMouseFocus");
        v->drag=1;v->room=room;v->valid=v->delta=v->reason[0]=CLIP->frames=0;
        OPT->held=OPT->pending=0;
        return 1;
    }
    v->seen=1;
    if(action)return 1;
    unsigned mouse=SDL(unsigned,0x33e5d8,P,P)(0,0);
    if((mouse&4) || (v->focus && !((P(*)(void))v->focus)())){v->drag=0;return 1;}
    float d=wallCoord(v,v->axis)-v->anchor;
    int delta=(int)(d+(d<0?-.5f:.5f));
    if(mouse&1) {
        if(v->delta!=delta) {
            v->delta=delta;
            wallCheck(w,room,v,0);
        }
        return 1;
    }
    v->drag=0;
    if(!delta)return 1;
    if(delta!=v->delta){
        notify(ru?"Граница изменилась · повторите перетаскивание":"Boundary changed · drag again");
        return 1;
    }
    if(v->valid && wallCheck(w,room,v,1))notify(ru?"Работы поставлены в очередь":"Construction queued");
    else if(v->reason[0])notify(v->reason);
    return 1;
}
