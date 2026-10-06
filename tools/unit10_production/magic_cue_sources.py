"""Source-emitted96 confiscation cue preserving native audio parameters."""
from magic_prefix_sources import Code
def emit_cue():
 side="candidate"
 q=Code(0xe300);q.mark('cue_entry');q.p('08c23048da5a8b0be220');q.p('ad0017');q.br('D0','fail');q.p('adad112902');q.br('D0','fail');q.p('adc016');q.br('D0','fail')
 # Caller status/A/X/Y/DB/DP and native request parameters have stack lifetime.
 q.p('ad031748ad021748');q.mark('audio_saved');q.jump('restore_parameters') if side=='control' else q.p('eaeaea')
 q.mark('packet_begin');q.p('a9018d0017a9968d0117a90f8d0217a92f8d0317');q.mark('driver_call');q.p('22048004');q.mark('native_return');q.p('ad0017');q.br('D0','fail');q.mark('restore_parameters');q.p('688d0217688d03172babc2307afa6828');q.mark('cue_return');q.p('6b');q.mark('fail');q.p('80fe')
 data=q.done()
 return data,q.labels
