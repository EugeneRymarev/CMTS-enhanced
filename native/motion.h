// Static equipment is scoped to drawing the facility map. No simulation data changes.
typedef struct {
    int still;
} Motion;
#define MOTION ((Motion*)(base()+0x436d00))
API int drawMotors(P world,P camera,P item,P def,U center,P rect,int rotation,P color) {
    if (MOTION->still) return 0;
    return FN(int,0x796a0,P,P,P,P,U,P,int,P)(world,camera,item,def,center,rect,rotation,color);
}
API void drawItemFrame(P obj,P out,int facing,B front,double clock) {
    if (!MOTION->still || (unsigned)facing>=4) {
        FN(void,0x1a4690,P,P,int,B,double)(obj,out,facing,front,clock);
        return;
    }
    // Item::updateAnimation normally selects a 192-byte keyframe, then one of
    // four views on one of two layers. Keep the live powered/idle distinction.
    P def=PTR(obj,0x28);
    P run=def+0x158,idle=def+0x178;
    if(PTR(run,0)==PTR(run,8) && PTR(idle,0)==PTR(idle,8)) return;
    P seq=FN(double,0x19efe0,P)(obj)>0?run:idle;
    P first=PTR(seq,0);
    if(!first || (U)PTR(seq,8)<(U)first+192)return;
    P from=first+(front?0:96)+24*facing, to=out+24*facing;
    AT(U,to,0)=AT(U,from,0);
    AT(U,to,8)=AT(U,from,8);
    AT(U,to,16)=AT(U,from,16);
}
