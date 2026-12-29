// CMTS 5.3.1, Win64. All addresses relative to the game's loaded image.
typedef unsigned char B, *P;
typedef unsigned long long U;
typedef struct { int x,y,w,h; } Rect;
typedef struct { char buf[16]; U len, cap; } String;
typedef struct {
    B initialized, flags, pending, held, ru;
    Rect rows[3];
    B keys[6];
} Options;

extern B __ImageBase;
static const volatile unsigned bias = 0x1234abcd;
static inline P base(void) { return (P)((U)&__ImageBase - bias); }
#define API __declspec(dllexport)
#define AT(T,p,n) (*(T*)((P)(p)+(n)))
#define PTR(p,n) AT(P,p,n)
#define INT(p,n) AT(int,p,n)
#define FN(ret,rva,...) ((ret (*)(__VA_ARGS__))(base()+(rva)))
#define SDL(ret,iat,...) (*(ret (**)(__VA_ARGS__))(base()+(iat)))
#define OPT ((Options*)(base()+0x436500))
enum { PICK=1, ROTATE=2, PAN=4 };

static const char *chars(String *s) {
    return s->cap < 16 ? s->buf : *(char**)s->buf;
}
static void assign(void *s, const char *text) {
    U n=0;
    while (text[n]) ++n;
    FN(void,0x6f40,void*,const char*,U)(s,text,n);
}
static int russian(String *s) {
    B c = (B)*chars(s);
    return c==0xd0 || c==0xd1;
}

enum { KEY_PAGE=3, MOD_PAGE=0x434d, RESET_KEYS=0x434e, CAPTURE=0x28, ACTIONS=6 };
static const B defaults[ACTIONS]={20,21,26,4,22,7};

// Use physical SDL scancodes so switching the OS language preserves the keys.
static const char *keyName(int sc,char *s) {
    s[1]=0;
    if (sc>=4 && sc<=29) { s[0]='A'+sc-4; return s; }
    if (sc>=30 && sc<=39) { s[0]="1234567890"[sc-30]; return s; }
    if (sc>=45 && sc<=56 && sc!=50) { s[0]="-=[]\\#;'\x60,./"[sc-45]; return s; }
    if (sc>=58 && sc<=69 && sc!=59) { // F2 is reserved by the game.
        s[0]='F';
        int i=1;
        if (sc>=67) s[i++]='1';
        s[i++]='0'+(sc-57)%10;
        s[i]=0;
        return s;
    }
    if (sc>=84 && sc<=99 && sc!=88) {
        s[0]='K'; s[1]='P'; s[2]="/*-+ 1234567890."[sc-84]; s[3]=0;
        return s;
    }
    switch (sc) {
    case 42: return "Bksp";
    case 43: return "Tab";
    case 44: return "Space";
    case 73: return "Ins";
    case 74: return "Home";
    case 75: return "PgUp";
    case 76: return "Del";
    case 77: return "End";
    case 78: return "PgDn";
    case 79: return "Right";
    case 80: return "Left";
    case 81: return "Down";
    case 82: return "Up";
    default: return 0;
    }
}

static int validKeys(B *keys) {
    char tmp[4];
    for (int i=0;i<ACTIONS;i++) {
        if (!keyName(keys[i],tmp)) return 0;
        for (int j=0;j<i;j++) if (keys[i]==keys[j]) return 0;
    }
    return 1;
}
static int binding(Options *o,int i) {
    return o->keys[i]?o->keys[i]:defaults[i];
}
static int actionFor(Options *o,int sc) {
    for (int i=0;i<ACTIONS;i++)
        if (binding(o,i)==sc) return i;
    return -1;
}
static int modeFor(int action) {
    return action<0?0:action==0?PICK:action==1?ROTATE:PAN;
}

// Keep preferences outside the save files. SDL2 supplies a per-user path.
static void preferences(Options *o, int save) {
    char path[768];
    char *dir = SDL(char*,0x33e4e8,const char*,const char*)("CMTS","CMTS-enhanced");
    if (!dir) return;
    int i=0;
    for (; i<740 && dir[i]; ++i) path[i]=dir[i];
    SDL(void,0x33e518,void*)(dir);
    if (!i || i>=740) return;
    const char file[]="controls.bin";
    for (int j=0; j<(int)sizeof(file); ++j) path[i+j]=file[j];
    P stream=SDL(P,0x33e4b8,char*,const char*)(path,save?"wb":"rb");
    if (!stream) return;
    // First four bytes are the original 0.1.8/9 preference word.
    B record[10]={o->flags,0x54,0x4d,0x43};
    for (int i=0;i<ACTIONS;i++) record[4+i]=(B)binding(o,i);
    U n=(*(U (**)(P,void*,U,U))(stream+(save?24:16)))(stream,record,1,sizeof(record));
    SDL(int,0x33e508,P)(stream);
    if (!save && n>=4 && (AT(unsigned,record,0)&~7u)==0x434d5400) {
        o->flags=record[0];
        if (n==sizeof(record) && validKeys(record+4))
            for (int i=0;i<ACTIONS;i++) o->keys[i]=record[4+i];
    }
}
static Options *options(void) {
    Options *o=OPT;
    if (!o->initialized) {
        o->initialized=1;
        preferences(o,0);
    }
    return o;
}
// Menu::addMenu consumes both String arguments. Keep the original Back
// arguments for the original page, and give our page its own copy.
#define ADD_MENU FN(P,0x25d460,P,int,int,String*,String*,P)
static const char *actionName(int ru,int i) {
    switch (i) {
    case 0: return ru?"Пипетка (взять или купить)":"Pick or buy";
    case 1: return ru?"Повернуть предмет":"Rotate item";
    case 2: return ru?"Камера вверх":"Pan up";
    case 3: return ru?"Камера влево":"Pan left";
    case 4: return ru?"Камера вниз":"Pan down";
    default: return ru?"Камера вправо":"Pan right";
    }
}
API P keyboardMenu(P m,int page,int target,String *back,String *empty,P extra) {
    Options *o=options();
    const B *label=(const B*)chars(back);
    int ru=0;
    for (U j=0;j<back->len;j++)
        if (label[j]==0xd0 || label[j]==0xd1) ru=1;
    o->ru=ru;
    String title={{0},0,15}, value={{0},0,15};
    assign(&title,"CMTS-enhanced >");
    ADD_MENU(m,page,MOD_PAGE,&title,&value,0);
    for (int i=0;i<ACTIONS;i++) {
        char tmp[4];
        assign(&title,actionName(ru,i));
        assign(&value,keyName(binding(o,i),tmp));
        ADD_MENU(m,MOD_PAGE,CAPTURE,&title,&value,0);
    }
    assign(&title,ru?"Сбросить по умолчанию":"Restore defaults");
    ADD_MENU(m,MOD_PAGE,RESET_KEYS,&title,&value,0);
    assign(&title,chars(back));
    P link=ADD_MENU(m,MOD_PAGE,page,&title,&value,0);
    link[0x318]=1;
    return ADD_MENU(m,page,target,back,empty,extra);
}

// Menu drawing and mouse hit testing need exactly the same top coordinate.
API int keyboardTop(P m) {
    int top=FN(int,0x267620,P)(m);
    int page=INT(m,0x2cc);
    if (page!=KEY_PAGE && page!=MOD_PAGE) return top;
    P rows=FN(P,0xf11e0,P,P)(m+0x2d8,m+0x2cc);
    int count=(int)((PTR(rows,8)-PTR(rows,0))/8);
    int limit=INT(PTR(m,0x50),0x34)-count*FN(int,0x266d50,P)(m)-12;
    if (limit<top) top=limit;
    return top<0?0:top;
}

static void displayKey(P row,int sc) {
    char tmp[4];
    String name={{0},0,15};
    assign(&name,keyName(sc,tmp));
    FN(void,0x295d00,P,String*)(row+0x1b8,&name);
    FN(void,0x6b20,String*)(&name);
}

// Mouse, gamepad and keyboard share the same selection path.
API B selectMenu(P m,B mouse) {
    if (INT(m,0x2cc)!=MOD_PAGE || INT(m,0x2d0)!=ACTIONS)
        return FN(B,0x26feb0,P,B)(m,mouse);
    if (m[0x260]) return 1;
    P rows=FN(P,0xf11e0,P,P)(m+0x2d8,m+0x2cc);
    P list=PTR(rows,0);
    if (!list || PTR(rows,8)-list<(ACTIONS+2)*8 ||
        INT(PTR(list,8*ACTIONS),0)!=RESET_KEYS) return 1;
    Options *o=options();
    o->pending=o->held=0;
    for (int i=0;i<ACTIONS;i++) {
        o->keys[i]=defaults[i];
        displayKey(PTR(list,8*i),defaults[i]);
    }
    preferences(o,1);
    return 1;
}

// The native selection routine has set the capture flag and drawn "press a
// key". Return null after handling our page so vanilla bindings stay intact.
API P captureKey(P m,P event) {
    P row=FN(P,0x265890,P)(m);
    if (INT(m,0x2cc)!=MOD_PAGE) return row;
    int i=INT(m,0x2d0), sc=INT(event,16);
    if (!row || i<0 || i>=ACTIONS) { m[0x260]=0; return 0; }
    if (event[13]) return 0;
    Options *o=options();
    int previous=binding(o,i);
    char tmp[4];
    if (sc!=41 && INT(event,20)!=27 && keyName(sc,tmp) && sc!=previous) {
        int other=actionFor(o,sc);
        if (other>=0) {
            P rows=FN(P,0xf11e0,P,P)(m+0x2d8,m+0x2cc);
            o->keys[other]=(B)previous;
            displayKey(PTR(PTR(rows,0),8*other),previous);
        }
        o->keys[i]=(B)sc;
        o->held=o->pending=0;
        preferences(o,1);
    }
    displayKey(row,binding(o,i));
    m[0x260]=0;
    return 0;
}

static void pauseText(Options *o,int i,String *s) {
    char label[96], tmp[4];
    int p=0;
    for (int a=i;a<(i==2?ACTIONS:i+1);a++) {
        const char *key=keyName(binding(o,a),tmp);
        if (i==2 && key[1]) { p=0; break; }
        while (*key) label[p++]=*key++;
    }
    if (p) { label[p++]=' '; label[p++]=' '; }
    const char *text=i==0 ? (o->ru?"Взять или купить":"Pick or buy") :
                     i==1 ? (o->ru?"Повернуть":"Rotate") :
                            (o->ru?"Двигать карту":"Pan map");
    while (*text) label[p++]=*text++;
    label[p]=0;
    assign(s,label);
}

API P pauseLabel(P cache, String *label, int width) {
    OPT->ru=russian(label);
    return FN(P,0x294bf0,P,String*,int)(cache,label,width);
}
typedef int (*Check)(P,P,int,int*,int,B,B*,P,Rect*);
// The native auto-pause row already participates in panel height calculation.
API int settings(P cam,P mouse,int x,int *y,int width,B checked,B *hover,P label,Rect *box) {
    Check draw=(Check)(base()+0x70e0);
    int count=draw(cam,mouse,x,y,width,checked,hover,label,box);
    Options *o=options();
    P assets=PTR(mouse-0x20,0x10);
    String font={"contextMenu",11,15};
    P cache=FN(P,0x2984c0,P,String*,B)(assets,&font,1);
    for (int i=0;i<3;i++) {
        String s={{0},0,15};
        pauseText(o,i,&s);
        P t=FN(P,0x294bf0,P,String*,int)(cache,&s,0);
        B highlighted=0;
        Rect temp;
        int top=*y;
        count+=draw(cam,mouse,x,y,width,(o->flags>>i)&1,&highlighted,t,&temp);
        o->rows[i]=(Rect){x,top,width,*y-top-3};
        FN(void,0x6b20,String*)(&s);
    }
    return count;
}
// Use the rectangles that were actually drawn, including translated widths.
#define BUTTONS ((Rect*)(base()+0x436580))
API int resultButton(P button,Rect *box,P text,B *hover) {
    int result=FN(int,0x68cb0,P,Rect*,P,B*)(button,box,text,hover);
    P gs=PTR(base(),0x400838);
    if (gs && AT(float,gs,0xe30)>0 && hover) {
        U index=(U)hover-(U)(gs+0x4648);
        if (index<4) BUTTONS[index]=*box;
    }
    return result;
}
API B settingsClick(P w,P pos,int action) {
    Options *o=OPT;
    // The scenario result replaces the sliders and checkboxes. The native
    // handler still checks the normal settings page before looking at buttons.
    if (AT(float,w,0xe70)>0) {
        if (pos && action==1 && !w[0x468a]) {
            for (int i=0;i<4;i++) {
                if (i<2 && !w[0x463a]) continue;
                Rect b=BUTTONS[i];
                if ((unsigned)(INT(pos,0)-b.x)<(unsigned)b.w &&
                    (unsigned)(INT(pos,4)-b.y)<(unsigned)b.h) {
                    INT(w,0x4688)=1<<(8*i);
                    break;
                }
            }
        }
        int page=INT(w,0x46d0);
        INT(w,0x46d0)=1;
        B result=FN(B,0x3c0d0,P,P,int)(w,pos,action);
        INT(w,0x46d0)=page;
        return result;
    }
    if (action==1 && INT(w,0x46d0)==1 && !w[0x468a] && pos) {
        for (int i=0;i<3;i++) {
            Rect r=o->rows[i];
            int dx=INT(pos,0)-r.x, dy=INT(pos,4)-r.y;
            if (dx>=0 && dx<r.w && dy>=0 && dy<r.h) {
                o->flags^=1<<i;
                o->pending=o->held=0;
                preferences(o,1);
                FN(void,0x29c9b0,P)(PTR(w,0x30));
                return 1;
            }
        }
    }
    return FN(B,0x3c0d0,P,P,int)(w,pos,action);
}

// Scan only the unlocked shop section. Shop::findMatchingItem mutates
// rotated matches, which is correct in the garage but wrong for a catalogue.
static P stock(P w,P def) {
    P head=PTR(w,0x420);
    if (!head) return 0;
    P n=PTR(head,8);
    int type=INT(def,0x230);
    while (n && !n[0x19]) {
        int k=INT(n,0x20);
        if (type!=k) { n=PTR(n,type<k?0:16); continue; }
        P other=AT(U,def,0x148)?FN(P,0x169100,P,P)(w+0xe88,def+0x138):0;
        P alternate=0;
        for (P p=PTR(n,0x28); p!=PTR(n,0x30); p+=8) {
            P t=PTR(p,0);
            if (!t || PTR(t,0x58)!=PTR(t,0x60)) continue;
            if (PTR(t,0x28)==def) return t;
            if (other && PTR(t,0x28)==other) alternate=t;
        }
        return alternate;
    }
    return 0;
}
static P buyOne(P w,P t,double price) {
    P copy=FN(P,0x2ebdbc,U)(0x130);
    if (!copy) return 0;
    FN(void,0xba10,P,P)(copy,t);
    FN(void,0x1a12d0,P,double)(copy,AT(double,w,0x70));
    INT(copy,0x128)=++INT(w,0x4ac);
    FN(void,0xf1cf0,P,P,B)(w+0x7f8,copy,1);
    FN(void,0xaef40,P,double)(w,-price);
    return copy;
}
static void pick(P w,P item) {
    if (!item || !PTR(item,0x28)) return;
    if (FN(P,0xb86a0,P,P)(w,item)) return;
    P t=stock(w,PTR(item,0x28));
    if (!t) return;
    P gs=w+0x40;
    double usd=FN(double,0x19e160,P)(t);
    double price=FN(double,0x1b99c0,P,double)(gs,usd);
    if (!(price>0 && price<=FN(double,0x1b9bf0,P)(gs))) return;
    if (!buyOne(w,t,price)) return;
    FN(void,0x29cb20,P)(PTR(w,0x30));
    // Normal grab leaves the purchased item in the garage on cancellation.
    FN(P,0xb86a0,P,P)(w,item);
}
#include "gameplay.h"

#include "clipboard.h"
#include "preview.h"

static int shortcut(P w,P event) {
    int scan=INT(event,16);
    return !w[0x10b8] && (scan==6 || scan==25) && (AT(unsigned short,event,24)&0xc0)
        && !FN(B,0xfbd50,P)(w+0x45f8);
}
// Game::onKeyDown calls World::onKeyDown before key2input. Reserve the
// physical keys at both stages, including repeat events. Leave bindings intact.
API void worldKeyDown(P w,int sym,P event) {
    Options *o=options();
    int mode=modeFor(actionFor(o,INT(event,16)));
    if (!(mode & o->flags) && !shortcut(w,event))
        FN(void,0xc44b0,P,int)(w,sym);
}

static int key(P game,int sym,P event,int down) {
    P w=game+0x30;
    Options *o=options();
    if (down && shortcut(w,event)) {
        if (!event[13]) { o->pending=0; CLIP->request=INT(event,16); }
        return 0;
    }
    if (down && INT(event,16)==41) CLIP->request=CLIP->mode=CLIP->frames=0;
    int action=actionFor(o,INT(event,16));
    int mode=modeFor(action);
    int move=mode==PAN?1<<(action-2):0;
    if (!down) o->held &= ~move;
    if (!(mode & o->flags) || w[0x10b8])
        return FN(int,0x28dc10,P,int)(game,sym);
    if (down && !event[13] && !(AT(unsigned short,event,24)&0xfc0) &&
        !FN(B,0xfbd50,P)(w+0x45f8)) {
        if (move) o->held|=move;
        else o->pending|=mode;
    }
    return 0;
}
API int keyDown(P g,int sym,P ev) { return key(g,sym,ev,1); }
API int keyUp(P g,int sym,P ev) { return key(g,sym,ev,0); }

API B direction(P camera,int *out) {
    int h=OPT->held;
    if (!h) return FN(B,0x291e00,P,int*)(camera,out);
    out[0]=!!(h&8)-!!(h&2);
    out[1]=!!(h&1)-!!(h&4);
    return out[0] || out[1];
}
API void cameraUpdate(P w,P cam,float dt,P room) {
    Options *o=OPT;
    if (w[0x10b8] || (o->held && FN(B,0xfbd50,P)(w+0x45f8))) o->held=0;
    int *speed=&INT(PTR(w,0x30),0x1294);
    int old=*speed;
    if (o->held && !old) *speed=1;
    FN(void,0xe48f0,P,P,float,P)(w,cam,dt,room);
    *speed=old;
}

API B facility(P w,P room,int action) {
    Options *o=OPT;
    if ((CLIP->mode || CLIP->request) && clipAction(w,room,action)) return 1;
    if (action==0 && o->pending && !w[0x10b8] && FN(B,0x1cc300,P)(w+0x40)) {
        if ((o->pending & PICK) && !PTR(w,0xeb8)) {
            P top=PTR(room,0x198), child=PTR(room,0x1a0);
            if (top) pick(w,child?child:top);
        } else if ((o->pending & ROTATE) && PTR(w,0xeb8)) {
            action=2; // Native right-click path for a held object.
        }
        o->pending=0;
    }
    return FN(B,0x2b300,P,P,int)(w,room,action);
}
API B hoverFrame(P w,P pos,int action) {
    B handled=FN(B,0x24fe0,P,P,int)(w,pos,action);
    CLIP->request=0;
    clipStatus(w);
    OPT->pending=0; // Never replay a request after closing a dialog.
    return handled;
}

#define ENTRY 0x168
#define STAFF_VT 0x352e38
#define DEST_VT 0x352cb0
static P employee(P w,P src) {
    for (P i=PTR(src,0x180); i!=PTR(src,0x188); i+=8) {
        P person=PTR(i,0);
        if (person && INT(person,0) && FN(P,0x1ba7a0,P,P)(w+0x40,person)==src)
            return person;
    }
    return 0;
}
static const char *hint(int ru) {
    return ru?"Перевести всех сотрудников":"Transfer all employees";
}
static int marked(P e) {
    String *s=(String*)(e+0x88);
    const char *p=chars(s), *q=hint(russian(s));
    U i=0;
    while (i<s->len && q[i] && p[i]==q[i]) i++;
    return i==s->len && !q[i];
}
API void staffEntry(P menu,P item) {
    FN(void,0xaed70,P,P)(menu,item);
    P cb=PTR(item,0x100);
    if (!cb || PTR(cb,0)!=base()+STAFF_VT) return;
    P src=PTR(cb,8), w=menu-0xfb8;
    if (!src || src[0x90] || !employee(w,src)) return;
    P i=PTR(w,0x360);
    for (;i!=PTR(w,0x368);i+=8) {
        P room=PTR(i,0);
        if (room && room!=src && !room[0x90]) break;
    }
    if (i==PTR(w,0x368)) return;
    int ru=russian((String*)(item+8));
    FN(void,0xaed70,P,P)(menu,item);
    P e=PTR(menu,8)-ENTRY;
    assign(e+8,ru?"Перевести всех":"Move all staff");
    assign(e+0x88,hint(ru));
}
API P selectEntry(P menu,int idx) {
    P e=FN(P,0x21070,P,int)(menu,idx);
    if (!e || !marked(e)) return e;
    P cb=PTR(e,0x100), w=menu-0xfb8;
    if (!cb) return e;
    if (PTR(cb,0)==base()+STAFF_VT) {
        P src=PTR(cb,8), person=employee(w,src);
        if (!person) return 0;
        int ru=russian((String*)(e+8));
        FN(void,0xcb110,P,P)(w,person); // replaces entries and invalidates e
        for (P d=PTR(menu,0); d!=PTR(menu,8); d+=ENTRY) {
            P fn=PTR(d,0x100);
            if (fn && PTR(fn,0)==base()+DEST_VT && PTR(fn,8)!=src)
                assign(d+0x88,hint(ru));
        }
        return 0;
    }
    if (PTR(cb,0)!=base()+DEST_VT) return e;
    P dest=PTR(cb,8), src=FN(P,0x1ba7a0,P,P)(w+0x40,PTR(cb,16));
    if (src && dest && dest!=src && !src[0x90] && !dest[0x90]) {
        // Each vanilla relocation erases one vector element. Walk backwards.
        for (P i=PTR(src,0x188); i!=PTR(src,0x180);) {
            i-=8;
            P p=PTR(i,0);
            if (!p || !INT(p,0) || FN(P,0x1ba7a0,P,P)(w+0x40,p)!=src) continue;
            P args[]={base()+DEST_VT,dest,p};
            FN(B,0xae320,P*,P*)(args,&w);
        }
    }
    FN(B,0x1e7b0,P)(menu);
    return 0;
}
int _fltused;
