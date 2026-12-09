#ifndef FX_PERFORMANCE_MONITOR_MQH
#define FX_PERFORMANCE_MONITOR_MQH
struct FxPerfWindow
{
   ulong entries,completed,early_exit,overruns;
   ulong total_us,max_us,market_us,checkpoint_us,sync_us,logging_us;
};
void FxPerfReset(FxPerfWindow &w)
{
   ZeroMemory(w);
}
bool FxPerfReady(const FxPerfWindow &w)
{
   return w.entries>=60;
}
void FxPerfRecord(FxPerfWindow &w,const bool completed,const ulong elapsed,
                  const ulong market,const ulong checkpoint,const ulong sync,const ulong logging)
{
   w.entries++;
   if(completed) w.completed++; else w.early_exit++;
   if(elapsed>=2000000) w.overruns++;
   w.total_us+=elapsed;
   if(elapsed>w.max_us) w.max_us=elapsed;
   w.market_us+=market;
   w.checkpoint_us+=checkpoint;
   w.sync_us+=sync;
   w.logging_us+=logging;
}
void FxPerfEmit(FxPerfWindow &w)
{
   if(w.entries==0) return;
   PrintFormat("FXPERF entries=%I64u completed=%I64u early_exit=%I64u overruns=%I64u total_us=%I64u max_us=%I64u market_us=%I64u checkpoint_us=%I64u sync_us=%I64u logging_us=%I64u",
      w.entries,w.completed,w.early_exit,w.overruns,w.total_us,w.max_us,
      w.market_us,w.checkpoint_us,w.sync_us,w.logging_us);
   FxPerfReset(w);
}
#endif
