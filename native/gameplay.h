// Win64 CMTS 5.3.1. Session state lives in the spare tail of the data page.
// Only the game's own transaction and placement functions change the simulation.
#define DBL(p,n) AT(double,p,n)
#define SHORT(p,n) AT(short,p,n)
typedef struct {
    int salary;
    int contributors;
    double finish, sampled, circulation, start;
    P coin;
    P searched,scale;
    int zoom;
} Extras;
#define EX ((Extras*)(base()+0x436600))

static char *append(char *p,const char *s) {
    while (*s) *p++=*s++;
    *p=0;
    return p;
}
static char *digits(char *p,U n,int grouped) {
    char reverse[32];
    int i=0;
    do { reverse[i++]='0'+n%10; n/=10; } while (n);
    while (i) {
        *p++=reverse[--i];
        if (grouped && i && !(i%3)) *p++=',';
    }
    *p=0;
    return p;
}
// World::onMouseActionUI has already formatted the localized area. Its
// width/height getters read facility + 8 + 0x18/0x1c for that same area.
API String *roomDimensions(String *label,const char *suffix,U length,P world) {
    P room=PTR(world,0x96c8);
    char buf[40];
    if (room && length==1 && suffix[0]==')') {
        int width=INT(room,0x20), height=INT(room,0x24);
        if (width>0 && height>0) {
            char *p=digits(append(buf,") · "),width,0);
            p=digits(append(p," × "),height,0);
            suffix=buf;
            length=p-buf;
        }
    }
    return FN(String*,0x6e90,String*,const char*,U)(label,suffix,length);
}

static void formatAmount(char *text,double value,int grouped) {
    if (!(value>0)) value=0;
    if (value>1e12) value=1e12;
    U whole=(U)value;
    unsigned frac=(unsigned)((value-whole)*1e8+0.5);
    if (frac==100000000) { frac=0; whole++; }
    char *p=digits(text,whole,grouped);
    if (frac) {
        *p++='.';
        for (unsigned k=10000000;k;k/=10) *p++='0'+(frac/k)%10;
        while (p[-1]=='0') --p;
        *p=0;
    }
}
static void printAmount(String *s,double value) {
    char text[40];
    formatAmount(text,value,0);
    assign(s,text);
}

// Keep the full precision of manual entries. Integer trades need no
// trailing decimal zeros, particularly with a thirteen-digit quantity.
API String *tradeAmount(String *out,double amount,int places,B separator) {
    if (amount>=100000 && amount<=1e12 && amount==(double)(U)amount) {
        out->buf[0]=0;
        out->len=0;
        out->cap=15;
        char buf[32];
        digits(buf,(U)amount,1);
        assign(out,buf);
        return out;
    }
    return FN(String*,0x233690,String*,double,int,B)(out,amount,places,separator);
}
API U resetCandidates(P hr) {
    EX->searched=0;
    return FN(U,0x1af3a0,P)(hr);
}
API P searchCaption(P cache,String *text,int width,P hr) {
    if (hr[0xe0]) {
        int ru=russian(text);
        OPT->ru=ru;
        char buf[100], *p=append(buf,ru?"Поиск · ЗП до ":"Search · max ");
        if (EX->salary) p=digits(p,EX->salary,0);
        else p=append(p,"-");
        append(p,ru?" (Ctrl+колесо)":" (Ctrl+wheel)");
        assign(text,buf);
    }
    return FN(P,0x294bf0,P,String*,int)(cache,text,width);
}
API void candidate(P hr,P person) {
    EX->searched=hr;
    int cap=EX->salary;
    if (cap && hr[0xe0] && FN(double,0x1b99c0,P,double)(PTR(hr,0),DBL(person,0x30))>cap+0.000001)
        return;
    FN(void,0x1a5190,P,P)(hr,person);
}
static void refreshSearch(P hr) {
    // Rebuild the visible list from the existing pool. Do not refill the
    // market, start a new scouting timer or change the requested skills.
    P gs=PTR(hr,0);
    if (EX->searched!=hr) return;
    // Match HRUI's search call at 0x1a508e. The optional Person** is
    // written when a staff member has scouting skill. We only need the level.
    int scout=FN(int,0x1baba0,P,P*)(gs,(P*)0);
    INT(hr,0x16c)=INT(hr,0x178)=-1;
    PTR(hr,0x2c0)=PTR(hr,0x2b8);
    for (P a=PTR(gs,0x340);a!=PTR(gs,0x348);a+=8) {
        P person=PTR(a,0);
        if (person && INT(person,0x40)<=scout) candidate(hr,person);
    }
    INT(hr,0x280)=INT(hr,0x284)=0;
}
// Match the purchase checks at 0x2891b and 0x2895b. The exchange
// records a coin-specific position limit when the buy form opens.
static double buyUpTo(P ui,P coin,double price,double ceiling) {
    P gs=PTR(ui,0x3b8);
    if (!gs || !coin || !(price>0)) return 0;
    double available=ceiling-DBL(coin,0x88);
    double cost=price*(1.0+DBL(gs,0x38));
    double funds=DBL(gs,8);
    if (!(available>0 && cost>0 && funds>0 && DBL(gs,0)>0)) return 0;
    if (available>1e12) available=1e12;
    double affordable=funds/cost;
    // Remove division noise at exact step boundaries (e.g. 110 / 1.1).
    if (affordable<1e12) {
        double next=(U)affordable+1;
        if (next-affordable<=next*3e-16) affordable=next;
    }
    if (available>affordable) available=affordable;
    // Keep the fractional part separate to avoid overflowing 64 bits.
    U whole=(U)available;
    unsigned frac=(unsigned)((available-whole)*1e8+0.5);
    double n=whole+frac/1e8;
    if (n>available && frac) n=whole+(frac-1)/1e8;
    if (n>available) n=available;
    return n;
}
static double buyLimit(P ui,P coin,double price) { return buyUpTo(ui,coin,price,DBL(ui,0x50)); }
static double currentLimit(P ui,P coin) {
    P gs=PTR(ui,0x3b8);
    if (!gs || !coin) return 0;
    double price=FN(double,0x1eece0,P,double)(coin,DBL(gs,0x30));
    return buyLimit(ui,coin,price);
}
API void maximum(P ui) {
    if (INT(ui,16)!=2) { FN(void,0x46d20,P)(ui); return; }
    P coin=FN(P,0x20e00,P)(ui);
    DBL(ui,0x40)=0;
    DBL(ui,0x48)=currentLimit(ui,coin);
}
API void wheel(P w,P camera,int delta) {
    if (PTR(base(),0x436800)) return;
    P ui=w+0x16d0, input=w+0x10b8, hr=w+0x22d8;
    P callback=input[0]?PTR(input,0x210):0;
    int editor=callback && PTR(callback,0)==base()+0x344690 && PTR(callback,8)==w;
    if (delta && (editor || (!input[0] && ui[0x458])) &&
        (INT(ui,16)==2 || INT(ui,16)==3) && FN(B,0x23d00,P)(ui)) {
        P coin=FN(P,0x20e00,P)(ui);
        if (!coin) return;
        double price=FN(double,0x1eece0,P,double)(coin,DBL(w,0x70));
        if (!(price>0)) return;
        double amount=0, fiat=0;
        if (editor) amount=FN(double,0x23c470,P)(input+0x78);
        else FN(void,0x20930,P,P,double*,double*)(ui,coin,&amount,&fiat);
        double step=price<1?100000.0:price<100?10000.0:1000.0;
        double limit=INT(ui,16)==2?buyLimit(ui,coin,price):DBL(coin,0x88);
        if (!(limit>0)) limit=0;
        if (limit>1e12) limit=1e12;
        if (!(amount>0)) amount=0;
        if (amount>1e12) amount=1e12;
        double base=(U)(amount/step)*step;
        // Down from a manual amount or Maximum lands on the previous tick.
        if (delta<0 && base<amount) base+=step;
        amount=base+delta*step;
        if (amount>limit) amount=(U)(limit/step)*step;
        if (!(amount>0)) amount=0;
        if (editor) printAmount((String*)(input+0x78),amount);
        else { DBL(ui,0x40)=0; DBL(ui,0x48)=amount; }
        return;
    }
    P assets=PTR(w,0x30);
    if (!input[0] && hr[0xd0] && hr[0xe0] && assets[0x1299] && delta) {
        int value=EX->salary;
        if (delta<0 && !value) value=assets[0x1298]?110:101;
        int step=assets[0x1298]?10:1;
        value+=(delta>0?step:-step);
        EX->salary=value<0?0:value>999999?999999:value;
        refreshSearch(hr);
        return;
    }
    FN(void,0xc5610,P,P,int)(w,camera,delta);
}

static int line(P assets,const char *message,int x,int y,int maxWidth,int backdrop) {
    String font={"thin12",6,15}, text={{0},0,15};
    P cache=FN(P,0x2984c0,P,String*,B)(assets,&font,1);
    assign(&text,message);
    P label=FN(P,0x294bf0,P,String*,int)(cache,&text,0);
    FN(void,0x6b20,String*)(&text);
    if (!label || INT(label,0x4c)>maxWidth) return 0;
    if (backdrop) {
        P cam=PTR(assets,0x11e0);
        if (cam && PTR(cam,0x18)) {
            Rect back={x-6,y-4,INT(label,0x4c)+12,INT(label,0x50)+8};
            unsigned color=0xff211709;
            FN(void,0x292630,P,unsigned*)(cam,&color);
            FN(void,0x2c8211,P,Rect*)(PTR(cam,0x18),&back);
        }
    }
    return FN(int,0x2947e0,P,int,int)(label,x,y);
}
API int coinInfo(P ui,P cam,Rect *panel,P pos,P coin,int pad) {
    int count=FN(int,0x71170,P,P,Rect*,P,P,int)(ui,cam,panel,pos,coin,pad);
    Extras *e=EX;
    double now=DBL(PTR(ui,0x3b8),0x30);
    // The native minting history iterates over days from launch. Cache by
    // coin, launch and time so it does not run on every rendering pass.
    if (coin!=e->coin || DBL(coin,0xa0)!=e->start || now<e->sampled || now-e->sampled>=600) {
        e->coin=coin;
        e->sampled=now;
        e->start=DBL(coin,0xa0);
        e->circulation=FN(double,0x1ee110,P,double)(coin,now);
    }
    if (e->circulation>=0 && e->circulation<1.8e19) {
        char buf[160], *p=append(buf,OPT->ru?"В обороте  ":"Circulating  ");
        p=digits(p,(U)e->circulation,1);
        int buy=INT(ui,16)==2;
        double limit=buy?currentLimit(ui,coin):buyUpTo(ui,coin,
            FN(double,0x1eece0,P,double)(coin,now),e->circulation*0.9-DBL(coin,0x90));
        {
            p=append(p,OPT->ru?"   Доступно для покупки  ":"   Available to buy  ");
            formatAmount(p,limit,1);
        }
        int x=panel->x+pad*2+FN(int,0xa3f20,P)(ui+0x308)+30;
        int width=panel->x+panel->w-x-32;
        int drawn=line(PTR(ui,8),buf,x,panel->y+124,width,0);
        if (!drawn) {
            p=append(buf,OPT->ru?"В обороте ":"Supply ");
            p=digits(p,(U)e->circulation,0);
            p=append(p,OPT->ru?"   Доступно ":"   Buy ");
            formatAmount(p,limit,0);
            drawn=line(PTR(ui,8),buf,x,panel->y+124,width,0);
        }
        count+=drawn;
    }
    return count;
}

typedef double (*Progress)(P,P,double*,double*);
API double progress(P person,P job,double *remaining,double *bonus) {
    Progress measure=(Progress)(base()+0x15fb90);
    double pct=measure(person,job,remaining,bonus);
    Extras *e=EX;
    e->contributors=0;
    if (!remaining || !job || INT(job,8)!=8 || !(*remaining>0)) return pct;
    P gs=PTR(base(),0x400838);
    if (!gs) return pct;
    double rate=1.0 / *remaining;
    int task=INT(person,0x88), workers=1;
    // Only company technologies share progress. Personal skills are private.
    if ((unsigned)(task-0x97)<=0x4b) {
        for (P a=PTR(gs,0x320);a!=PTR(gs,0x328);a+=8) {
            P room=PTR(a,0);
            if (!room) continue;
            for (P b=PTR(room,0x180);b!=PTR(room,0x188);b+=8) {
                P other=PTR(b,0);
                if (!other || other==person || INT(other,0x88)!=task) continue;
                P active=FN(P,0x194600,P,P)(room+0x120,other);
                if (!active || INT(active,8)!=8) continue;
                double seconds=0, boost=0;
                measure(other,active,&seconds,&boost);
                if (seconds>0) { rate+=1.0/seconds; workers++; }
            }
        }
    }
    if (rate>0) {
        *remaining=1.0/rate;
        e->finish=DBL(gs,0x30)+*remaining;
        e->contributors=workers;
    }
    return pct;
}
API String *estimate(String *out,U seconds) {
    Extras *e=EX;
    int n=e->contributors;
    e->contributors=0;
    if (!n || !(e->finish>0 && e->finish<2.5e11))
        return FN(String*,0x233890,String*,U)(out,seconds);
    U date[8];
    FN(void,0x13b00,P,double)((P)date,e->finish);
    FN(String*,0x4fbe0,P,String*)((P)date,out);
    char buf[80], *p=append(buf,"~");
    p=append(p,chars(out));
    p=append(p," ");
    if (INT(date,0x1c)<10) *p++='0';
    p=digits(p,INT(date,0x1c),0);
    *p++=':';
    if (INT(date,0x20)<10) *p++='0';
    p=digits(p,INT(date,0x20),0);
    p=append(p," (");
    p=digits(p,n,0);
    append(p,")");
    assign(out,buf);
    return out;
}

API B repeatPlace(P w,P pair,P result,P parent) {
    P placed=PTR(pair,8)?PTR(pair,8):PTR(pair,0);
    if (!placed || !PTR(placed,0x28)) return 0;
    // The native shelf branch can suggest a different item or leave the
    // cursor empty. Shift always requests the same model, including tiles.
    pick(w,placed);
    return PTR(w,0xeb8)!=0;
}


API P repeatComponent(P w,P part) {
    pick(w,part);
    return PTR(w,0xeb8);
}
API P repeatFloor(P w,P tile) {
    if (!PTR(w,0x30)[0x1298]) return FN(P,0xb86a0,P,P)(w,tile);
    return repeatComponent(w,tile);
}
