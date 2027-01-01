typedef struct {
    P room;
    int x,y,free,replace,blocked,n,shown;
    U signature;
    double price;
    Rect button[3];
    int filling;
} PlacePopup;
#define POP ((PlacePopup*)(base()+0x436800))

static void dismiss(void) {
    POP->room=0;POP->filling=0;
    CLIP->request=OPT->pending=OPT->held=0;
    if (CLIP->cut) cancelArea();
}
static int inside(P pos,Rect b) {
    return pos && (unsigned)(INT(pos,0)-b.x)<(unsigned)b.w &&
                  (unsigned)(INT(pos,4)-b.y)<(unsigned)b.h;
}
static void fillBox(P cam,Rect box,unsigned color) {
    FN(void,0x292630,P,unsigned*)(cam,&color);
    FN(void,0x2c8211,P,Rect*)(PTR(cam,0x18),&box);
}
static void caption(P assets,Rect r,const char* msg,int align) {
    String font={"thin12",6,15}, text={{0},0,15};
    P cache=FN(P,0x2984c0,P,String*,B)(assets,&font,1);
    if (!cache) return;
    assign(&text,msg);
    P label=FN(P,0x294bf0,P,String*,int)(cache,&text,0);
    FN(void,0x6b20,String*)(&text);
    if (!label) return;
    int pad=r.w-INT(label,0x4c);
    if (pad>=0) FN(int,0x2947e0,P,int,int)(label,r.x+align*pad/2,r.y+(r.h-INT(label,0x50))/2);
}
static void dialogDraw(P w,P pos) {
    PlacePopup *d=POP;
    int ru=OPT->ru,cut=CLIP->cut;
    P assets=PTR(w,0x30),cam=PTR(assets,0x11e0);
    if (!cam || !PTR(cam,0x18)) { dismiss(); return; }
    int width=INT(cam,0x30),height=INT(cam,0x34);
    int size=width<430?width-12:418;
    int actions=1+!!(cut||d->free)+!!d->replace;
    int h=146+actions*37;
    if (size<300 || height<h) { dismiss();notify(ru?"Увеличьте размер окна":"Enlarge the game window");return; }
    int x=(width-size)/2,y=(height-h)/2;
    fillBox(cam,(Rect){x-3,y-3,size+6,h+6},0xff19110a);
    fillBox(cam,(Rect){x,y,size,h},0xff70472c);
    fillBox(cam,(Rect){x+2,y+2,size-4,h-4},0xff372618);
    fillBox(cam,(Rect){x,y,size,35},0xff916f3b);
    caption(assets,(Rect){x,y,size,35},cut?(ru?"ПЕРЕНОС ОБОРУДОВАНИЯ":"MOVE EQUIPMENT"):(ru?"ВСТАВКА ОБОРУДОВАНИЯ":"PASTE EQUIPMENT"),1);
    int nums[3]={d->free,cut?d->blocked:d->replace,cut?0:d->blocked};
    for (int j=0;j<3;j++) {
        const char *s=j==0?(ru?"Свободно мест":"Free positions"):
          j==1?(cut?(ru?"В гараж":"To garage"):(ru?"Можно заменить":"Can replace")):
                 (ru?"Будет пропущено":"Will skip");
        if (cut && j==2) break;
        char number[24];digits(number,nums[j],0);
        Rect row={x+18,y+42+20*j,size-36,20};
        caption(assets,row,s,0);caption(assets,row,number,2);
    }
    char note[128];
    if (cut) append(note,ru?"При отмене всё останется на месте.":"Cancel keeps everything in place.");
    else if(d->replace)digits(append(note,ru?"При замене уйдут в гараж · ":"Sent to garage if replaced · "),d->n,0);
    else append(note,ru?"Занятые места останутся без изменений.":"Occupied positions will stay unchanged.");
    caption(assets,(Rect){x+10,y+106,size-20,22},note,1);
    int row=0;
    for (int i=1;i<=3;i++) {
        int id=i%3;
        Rect *b=d->button+id;
        if ((id==1&&!cut&&!d->free)||(id==2&&!d->replace)) {b->w=0;continue;}
        *b=(Rect){x+14,y+133+37*row++,size-28,31};
        unsigned col=id==0?0xff7c2673:id==1?0xff137600:0xff155999;
        if (inside(pos,*b)) col+=0x001d1d1d;
        fillBox(cam,(Rect){b->x-1,b->y-1,b->w+2,b->h+2},0xff140f08);
        fillBox(cam,*b,col);
        const char *label=id==0?(ru?"Отмена  (Esc)":"Cancel  (Esc)"):
          id==2?(ru?"Заменить оборудование":"Replace equipment"):
          !cut?(ru?"Только свободные места":"Free positions only"):
          !d->free?(ru?"Отправить всё в гараж":"Send all to garage"):
          (ru?"Перенести, остальные в гараж":"Move what fits, store the rest");
        caption(assets,*b,label,1);
    }
    d->shown=1;
}
