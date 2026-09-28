#include <cstdio>
#include <cstring>
#include <cstdint>
#define private public
#include "Snes_Spc.h"
#undef private
static Snes_Spc spc;
static long long total=0;
static FILE* trace=nullptr;
extern "C" void rs1_cpu(int pc,int a,int x,int y,int s,unsigned char* ram,int t) {
 if(trace && (pc==0x0a62||pc==0x0a8f||pc==0x100f||pc==0x0f31))
  fprintf(trace,"C,%lld,%04x,%d,%d,%d,%d,%d,%d,%d\n",total+t,pc,a,x,y,s,ram[0x05],ram[0x57+x],ram[0x07+x]+256*ram[0x08+x]);
}
extern "C" void rs1_dsp(int t,int r,int v) {
 if(trace && ((r&15)<=7 || r==0x4c||r==0x5c||r==0x4d||r==0x6c||r==0x7d||r==0x6d||r==0x0d||r==0x2c||r==0x3c || (r&15)==15))
  fprintf(trace,"D,%lld,%02x,%d\n",total+t,r,v);
}
extern "C" {
const char* init_spc(const unsigned char* data,int size) {total=0;const char* e=spc.init();if(e)return e;return spc.load_spc(data,size);}
const char* play_spc(short* out,int samples) {const char* e=spc.play(samples,out);total+=(long long)samples*16;return e;}
int get_port(int p){return spc.read_port(0,p);}
void put_port(int p,int v){spc.write_port(0,p,v);}
unsigned char* get_ram(){return spc.smp_ram();}
void set_trace(const char* path){if(trace)fclose(trace);trace=path?fopen(path,"w"):nullptr;}
int get_pc(){return spc.smp_regs().pc;}
void snapshot(unsigned char* out){
 memset(out,0,0x10200);memcpy(out,"SNES-SPC700 Sound File Data v0.30",33);out[33]=out[34]=26;out[35]=26;out[36]=30;
 auto r=spc.smp_regs();out[37]=r.pc;out[38]=r.pc>>8;out[39]=r.a;out[40]=r.x;out[41]=r.y;out[42]=r.psw;out[43]=r.sp;
 memcpy(out+0x100,spc.smp_ram(),65536);
 memcpy(out+0x1f0,spc.m.smp_regs[0],16);
 for(int i=0;i<4;i++)out[0x1f4+i]=spc.m.smp_regs[1][4+i];
 for(int i=0;i<3;i++)out[0x1fd+i]=spc.m.timers[i].counter;
 for(int i=0;i<128;i++)out[0x10100+i]=spc.dsp.read(i);
 memcpy(out+0x101c0,spc.m.rom,64);
}
}
