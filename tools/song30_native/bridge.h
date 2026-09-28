#pragma once
#include <stdint.h>
extern "C" void rs1_cpu(int,int,int,int,int,unsigned char*,int);
extern "C" void rs1_dsp(int,int,int);
#define SPC_CPU_OPCODE_HOOK(pc,op) rs1_cpu(pc,a,x,y,sp,RAM,m.spc_time+rel_time)
#define SPC_DSP_WRITE_HOOK(t,r,v) rs1_dsp(t,r,v)
