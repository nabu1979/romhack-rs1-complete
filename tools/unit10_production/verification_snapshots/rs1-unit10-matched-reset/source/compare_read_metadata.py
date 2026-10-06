"""Compare existing public counter/selected-read samples without emulator activity."""
from pathlib import Path
import json,hashlib
from check import selected,counters,rows,diagnostics
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    data={v:selected(ROOT/v/'selected_reads.tsv')for v in ['original','candidate']}
    mapped={v:{(x['epoch'],x['offset']):x for x in xs}for v,xs in data.items()}
    assert mapped['original'].keys()==mapped['candidate'].keys()
    semantic=[];metadata=[]
    for key,x in mapped['original'].items():
        y=mapped['candidate'][key]
        d={k:[x[k],y[k]]for k in ['value','callback_cpu_pc','x','d','db']if x[k]!=y[k]}
        if d:semantic.append(dict(epoch=key[0],offset=key[1],differences=d))
        d={k:[x[k],y[k]]for k in ['read_count','write_count']if x[k]!=y[k]}
        if d:metadata.append(dict(epoch=key[0],offset=key[1],differences=d))
    public={}
    for v in data:
        tr=rows(ROOT/v/'trace.tsv');cs=counters(ROOT/v/'counters.tsv');reset=next(x for x in tr if x['tag']=='CONSOLE_RESET_REQUEST');native=next(x for x in tr if x['tag']=='NATIVE_RESET_CLEAR'and x['frame']>reset['frame'])
        sample=[x for x in cs if x['tag']=='native_reset_clear'and x['frame']==native['frame']]
        public[v]=dict(first_exec=tr[0],console_reset=reset,native_reset_clear=native,selected_native_reset_counts=sample,zero_read_write_samples=sum(x['read_count']==x['write_count']==0 for x in sample),all_selected_reset_counts_zero=all(x['read_count']==x['write_count']==0 for x in sample),diagnostics=diagnostics(ROOT/v))
    out=dict(status='BOUNDED_SELECTED_PUBLIC_METADATA_COMPARISON',runtime_launches=0,sampled_reads_each={v:len(x)for v,x in data.items()},paired_sample_keys_equal=True,sampled_read_values_all_equal=all(x['value']==mapped['candidate'][k]['value']for k,x in mapped['original'].items()),selected_callback_context_differences=semantic,selected_counter_value_differences=metadata,public_clock_and_reset_evidence=public,limits=['Callback CPU PC is not asserted to be instruction-start PC.','post_reset_call epoch begins when reset is queued; native_reset_clear at the following frame is the actual reset evidence.','The16 diagnostic addresses are not the selected history-sample addresses. Their exact warning instruction-start PCs were not collected by this observer, so no per-warning causal or harmlessness conclusion is made.','Detector private enabled state was not sampled. Public clocks/counts plus pinned semantics do not replace that missing observation.','Different cumulative counts may reflect the intentional LOAD trampoline. All samples and differences are retained, not equated to uninitialized-memory defects.'])
    (ROOT/'read_metadata.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(status=out['status'],sampled_reads_each=out['sampled_reads_each'],semantic_differences=len(semantic),counter_differences=len(metadata),all_selected_reset_counts_zero={v:r['all_selected_reset_counts_zero']for v,r in public.items()})))
if __name__=='__main__':main()
