// Six rows are reserved in both views. Project hitboxes using the same integer divisions as the draw.
static void fillBox(P cam,Rect box,unsigned color);
static int inside(P pos,Rect box);
static void caption(P assets,Rect r,const char* msg,int align);
static const char *qualityName(int i,int ru) {
    switch(i) {
    case 0:return ru?"Сотрудники":"Employees";
    case 1:return ru?"Интерфейс":"Interface";
    case 2:return ru?"Помещения":"Rooms";
    case 3:return ru?"Мебель":"Furniture";
    case 4:return ru?"Стойки, полки":"Racks, shelves";
    case 5:return ru?"Охлаждение":"Cooling";
    case 6:return "ASIC";
    case 7:return "FPGA";
    case 8:return ru?"Корпуса ПК":"PC cases";
    case 9:return ru?"Детали ПК":"PC parts";
    case 10:return ru?"Видеокарты":"GPUs";
    default:return ru?"Процессоры":"CPUs";
    }
}
static Rect graphicsCell(Rect area,int j) {
    int col=j<0?j+3:j%2, cols=j<0?3:2,row=j<0?0:1+j/2;
    int x=area.w*col/cols,y=area.h*row/7;
    return (Rect){area.x+x,area.y+y,area.w*(col+1)/cols-x-2,area.h*(row+1)/7-y-1};
}
static int graphicsPage(Options *o,P cam,P assets,P mouse) {
    Rect a=o->graphics;
    int ru=o->ru;
    if (!o->page) {
        const char *mode=!o->sd?"HD":o->sd==SD_ALL?"SD":(ru?"Выборочно":"Custom");
        fillBox(cam,a,inside(mouse,a)?0xffa47942:0xff805d31);
        a.x+=6;a.w-=12;
        caption(assets,a,ru?"Графика HD / SD  >":"Graphics HD / SD  >",0);
        caption(assets,a,mode,2);
        return 3;
    }
    for(int j=-3;j<12;j++) {
        Rect r=graphicsCell(a,j);
        int sd=j>=0 && (o->sd&(1u<<j));
        unsigned bg=j<0?0xff895933:sd?0xff49342a:0xff595129;
        if(inside(mouse,r))bg+=0x001b1b1b;
        fillBox(cam,r,bg);
        if(j<0){
            const char *s=j==-3?(ru?"< Назад":"< Back"):j==-2?(ru?"Всё HD":"All HD"):(ru?"Всё SD":"All SD");
            caption(assets,r,s,1);
        }else{
            Rect badge={r.x+r.w-24,r.y+1,23,r.h-2};
            fillBox(cam,badge,sd?0xff66594d:0xff287e13);
            caption(assets,badge,sd?"SD":"HD",1);
            r.x+=4;r.w-=29;
            caption(assets,r,qualityName(j,ru),0);
        }
    }
    return 54;
}
static int graphicsClick(Options *o,P pos) {
    if(!inside(pos,o->graphics))return 0;
    if(!o->page){o->page=1;o->graphics.w=0;return 1;}
    for(int j=-3;j<12;j++) {
        if(!inside(pos,graphicsCell(o->graphics,j)))continue;
        if(j==-3){o->page=0;o->graphics.w=0;return 1;}
        unsigned next=j==-2?0:j==-1?SD_ALL:(o->sd^(1u<<j));
        if(next!=o->sd){
            o->sd=(unsigned short)next;
            preferences(o,1);
        }
        break;
    }
    return 1;
}
