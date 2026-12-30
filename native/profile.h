typedef struct {
    B initialized, flags, pending, held, ru;
    Rect rows[3];
    B keys[6];
    Rect effects[2];
    unsigned short sd;
    B page;
    Rect graphics;
} Options;
_Static_assert(sizeof(Options)<=0x80, "Overlaps scenario buttons");

#define OPT ((Options*)(base()+0x436500))
enum { PICK=1, ROTATE=2, PAN=4, STILL=8, AUTO_STILL=16, OPTION_ROWS=5, SD_ALL=4095 };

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
    B record[16]={(B)(o->flags&7),0x54,0x4d,0x43};
    record[10]=(o->flags&STILL)!=0;
    record[11]=(o->flags&AUTO_STILL)!=0;
    record[12]='G';record[13]=1;
    record[14]=(B)o->sd;record[15]=(B)(o->sd>>8);
    for (int i=0;i<ACTIONS;i++) record[4+i]=(B)binding(o,i);
    U n=(*(U (**)(P,void*,U,U))(stream+(save?24:16)))(stream,record,1,sizeof(record));
    SDL(int,0x33e508,P)(stream);
    if (!save && n>=4 && (AT(unsigned,record,0)&~7u)==0x434d5400) {
        o->flags=record[0];
        o->sd=n>=16 && record[12]=='G' && record[13]==1 && record[15]<16 ?
            record[14]+256*record[15] : 0;
        if (n>=11 && record[10]==1) o->flags|=STILL;
        if (n>=12 && record[11]==1) o->flags|=AUTO_STILL;
        if (n>=10 && validKeys(record+4))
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
