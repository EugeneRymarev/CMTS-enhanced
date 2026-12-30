// CMTS 5.3.1. Projection uses logical mouse positions, including fractional camera zoom.
typedef struct {
    P map,room;
    int mx,my,seen,drag,axis,side,edge,lo,hi,delta;
    float ox,oy,step,anchor;
    int count,buy,valid;
    double amount;
    P modState,focus;
    char reason[256];
} Wall;
#define WALL ((Wall*)(base()+0x436e00))
_Static_assert(sizeof(Wall)<=512,"session data page");
static void wallView(P cam,P room,float scale) {
    Wall *v=WALL;
    v->map=room;
    if (!room) return;
    v->step=24.f*(int)AT(float,cam,0x48)*scale;
    v->ox=(INT(cam,0x30)/2-INT(cam,0x40))*scale;
    v->oy=INT(cam,0x44)*scale;
}
