static P sdlFunction(const char*name) {
    P m=SDL(P,0x33e1b0,const unsigned short*)((const unsigned short*)L"SDL2.dll");
    return m?SDL(P,0x33e1a8,P,const char*)(m,name):0;
}
typedef int (*ScaleFn)(P,float,float);
static float factor(int level) { return level==1?0.75f:level==2?0.5f:1.f; }
API B zoomMore(P w,P room,P cam,int delta) {
    Extras *e=EX;
    if (AT(float,cam,0x48)!=1.f) e->zoom=0;
    if (AT(float,cam,0x48)==1.f && (delta<0 || (delta>0 && e->zoom))) {
        if (!e->scale) e->scale=sdlFunction("SDL_RenderSetScale");
        if (e->scale && room && PTR(cam,0x18)) {
            int next=e->zoom+(delta>0?-1:1);
            if (next<=2) {
                int xy[2];
                FN(void,0x291c90,P,int*,P)(cam,xy,0);
                float d=1.f/factor(next)-1.f/factor(e->zoom);
                INT(cam,0x40)-=(int)((xy[0]-INT(cam,0x30)/2)*d);
                INT(cam,0x44)+=(int)(xy[1]*d);
                e->zoom=next;
            }
            return 1;
        }
    }
    return FN(B,0xaf530,P,P,P,int)(w,room,cam,delta);
}
// Keep native integer grid projection, with a temporary larger logical viewport.
static int scene(P w,P cam,float dt,P room,int heat) {
    Extras *e=EX;
    ScaleFn scale=(ScaleFn)e->scale;
    int width=INT(cam,0x30),height=INT(cam,0x34),changed=0;
    P renderer=PTR(cam,0x18);
    float sx=1,sy=1;
    if (AT(float,cam,0x48)!=1.f) e->zoom=0;
    if (room && renderer && e->zoom && scale) {
        float f=factor(e->zoom);
        SDL(void,0x33e370,P,float*,float*)(renderer,&sx,&sy);
        if (sx>0 && sy>0 && !scale(renderer,sx*f,sy*f)) {
            changed=1;
            INT(cam,0x30)=(int)(width/f+0.5f);
            INT(cam,0x34)=(int)(height/f+0.5f);
        }
    }
    if(!heat) wallView(cam,room,changed?factor(e->zoom):1.f);
    // Lifetime is exactly one draw, including the placement preview.
    PTR(base(),0x436a08)=0;
    AT(U,base(),0x436a00)=1;
    Motion *fx=MOTION;
    // Only a successfully applied HD zoom changes the effective scale.
    // Re-evaluate on every draw so zooming never changes saved preferences.
    B flags=options()->flags;
    fx->still=(flags & STILL) || (changed && (flags & AUTO_STILL));
    int n=heat?FN(int,0x7df10,P,P,P)(w,cam,room):FN(int,0x75110,P,P,float,P)(w,cam,dt,room);
    fx->still=0;
    AT(U,base(),0x436a00)=0;
    if (changed) {
        scale(renderer,sx,sy);
        INT(cam,0x30)=width;
        INT(cam,0x34)=height;
    }
    return n;
}
API int mapDraw(P w,P cam,float dt,P room) { return scene(w,cam,dt,room,0); }
API int heatDraw(P w,P cam,P room) { return scene(w,cam,0,room,1); }
static void bar(P ren,int x,int y,int width,int height) {
    Rect r={x,y,width,height};
    FN(int,0x2c8211,P,Rect*)(ren,&r);
}
API int wheelIcon(P ren,Rect*field,P w,P cam) {
    int result=FN(int,0x2c8211,P,Rect*)(ren,field);
    P input=w+0x10b8,cb=PTR(input,0x210);
    int mode=INT(w,0x16e0);
    if (input[0] && cb && PTR(cb,0)==base()+0x344690 && PTR(cb,8)==w && (mode==2||mode==3)) {
        int x=field->x-25,y=field->y+(field->h-22)/2;
        unsigned col=0xfff7f8fa;
        FN(void,0x292630,P,unsigned*)(cam,&col);
        bar(ren,x+2,y,10,22);bar(ren,x,y+3,14,16);bar(ren,x+1,y+1,12,20);
        col=0xff24180a;
        FN(void,0x292630,P,unsigned*)(cam,&col);
        bar(ren,x+2,y+4,10,14);bar(ren,x+4,y+2,6,18);
        col=0xff3bdfff;
        FN(void,0x292630,P,unsigned*)(cam,&col);
        bar(ren,x+6,y+4,2,6);
        for (int i=0;i<4;i++) {
            bar(ren,x+18-i,y+4+i,1+2*i,1);
            bar(ren,x+18-i,y+17-i,1+2*i,1);
        }
        FN(void,0x292630,P,P)(cam,w+0xbaa);
    }
    return result;
}
