-- Pure-Lua failure-reporter smoke check; no emulator or game execution.
local f=assert(io.open(assert(arg[1]),'r'));local source=f:read('*a');f:close()
local snippet=assert(source:match('(local first_failure=nil\nlocal function need.-\nend)\nlocal function finish'))
local events={};local stops=0
local env={frame=37,phase='wake',finish_requested=false,tostring=tostring,error=error}
env.log=function(name,line)events[#events+1]='write:'..name..':'..line end
env.flush=function()events[#events+1]='flush'end
env.emu={stop=function()assert(events[#events]=='flush');assert(env.phase=='finish'and env.finish_requested);stops=stops+1;events[#events+1]='stop'end}
local need=assert(load(snippet..'\nreturn need','failure_guard','t',env))()
need(true,'PASS');assert(#events==0 and stops==0)
local ok,message=pcall(need,false,'FIRST');assert(not ok and message:find('RESET_LOAD_FIRST',1,true));assert(stops==1 and #events==3 and events[1]=='write:failures.tsv:37\tFIRST')
ok,message=pcall(need,false,'SECOND');assert(not ok and message:find('RESET_LOAD_FIRST',1,true));assert(stops==1 and #events==3)
print('PASS pure-Lua guard: first failure write -> flush -> stop -> error; repeat preserves first failure')
