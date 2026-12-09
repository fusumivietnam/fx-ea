#property strict
// Compiler metadata only; project maturity remains V0.1 observation-only.
#property version "1.00"
#property description "FX-EA V0.1 observation-only prototype"
#include <Core/MarketData.mqh>
#include <Core/PerformanceMonitor.mqh>
#include <Core/BarSync.mqh>
#include <Core/StateManager.mqh>
#include <Core/InstanceLock.mqh>
#include <Risk/PositionSizing.mqh>
#include <Risk/RiskGate.mqh>
input string InpSymbols="";
input string InpStateScope=""; // unique local scope; blank disables persistence
input ENUM_TIMEFRAMES InpTimeframe=PERIOD_H1;
input bool InpPerformanceTelemetry=false;
FxPerfWindow g_perf;
bool g_perf_ready=false;
string g_symbols[];
datetime g_seen[];
string g_keys[];
bool g_state_fault=false;
int g_lock=INVALID_HANDLE;
long g_account=0;
string g_server="";
datetime g_aligned=0;
ulong g_slow_cycles=0;
datetime g_bars[];
bool g_valid[];
int OnInit()
{
   if(!FxEnvironmentAllowed()) return INIT_FAILED;
   if(!MQLInfoInteger(MQL_TESTER))
   {
      g_account=AccountInfoInteger(ACCOUNT_LOGIN);
      g_server=AccountInfoString(ACCOUNT_SERVER);
      if(g_account<=0 || StringLen(g_server)==0) return INIT_FAILED;
      g_lock=FxAcquireObservationLock();
      if(g_lock==INVALID_HANDLE)
      {
         Print("FXSTATE exclusive observation lock unavailable");
         return INIT_FAILED;
      }
   }
   string raw=InpSymbols;
   if(StringLen(raw)==0) raw=_Symbol;
   int n=StringSplit(raw,',',g_symbols);
   if(n<1 || n>32) return INIT_PARAMETERS_INCORRECT;
   if(ArrayResize(g_seen,n)!=n || ArrayResize(g_keys,n)!=n ||
      ArrayResize(g_bars,n)!=n || ArrayResize(g_valid,n)!=n) return INIT_FAILED;
   ArrayInitialize(g_seen,0);
   for(int i=0;i<n;i++)
   {
      StringTrimLeft(g_symbols[i]); StringTrimRight(g_symbols[i]);
      if(StringLen(g_symbols[i])==0 || !SymbolSelect(g_symbols[i],true)) return INIT_FAILED;
      for(int j=0;j<i;j++) if(g_symbols[j]==g_symbols[i]) return INIT_PARAMETERS_INCORRECT;
      if(StringLen(InpStateScope)>0 && !MQLInfoInteger(MQL_TESTER))
      {
         g_keys[i]=FxStateKey(InpStateScope,g_symbols[i],InpTimeframe);
         if(!FxLoadCheckpoint(g_keys[i],g_seen[i])) return INIT_FAILED;
      }
   }
   FxPerfReset(g_perf);
   if(!EventSetTimer(2)) return INIT_FAILED;
   g_perf_ready=InpPerformanceTelemetry;
   Print("FX-EA observation only; orders disabled");
   return INIT_SUCCEEDED;
}
void OnDeinit(const int reason)
{
   EventKillTimer();
   if(g_perf_ready) FxPerfEmit(g_perf);
   g_perf_ready=false;
   FxReleaseObservationLock(g_lock);
}
bool FxObserve(ulong &market,ulong &checkpoint,ulong &sync,ulong &logging)
{
   ulong phase=0;
   if(!FxEnvironmentAllowed() || g_state_fault) return false;
   if(!MQLInfoInteger(MQL_TESTER) &&
      (AccountInfoInteger(ACCOUNT_LOGIN)!=g_account || AccountInfoString(ACCOUNT_SERVER)!=g_server))
   {
      g_state_fault=true;
      if(g_perf_ready) phase=GetMicrosecondCount();
      Print("FXSTATE account context changed; observation stopped");
      if(g_perf_ready) logging+=GetMicrosecondCount()-phase;
      return false;
   }
   ulong started=GetTickCount64();
   int n=ArraySize(g_symbols);
   for(int i=0;i<n;i++)
   {
      FxSnapshot snapshot;
      if(g_perf_ready) phase=GetMicrosecondCount();
      g_valid[i]=FxReadClosedBar(g_symbols[i],InpTimeframe,snapshot);
      if(g_perf_ready) market+=GetMicrosecondCount()-phase;
      g_bars[i]=0;
      if(!g_valid[i]) continue;
      if(snapshot.bar_time<g_seen[i])
      {
         g_valid[i]=false;
         continue;
      }
      g_bars[i]=snapshot.bar_time;
      if(snapshot.bar_time<=g_seen[i]) continue;
      if(g_seen[i]>0 && snapshot.bar_time-g_seen[i]>PeriodSeconds(InpTimeframe))
      {
         if(g_perf_ready) phase=GetMicrosecondCount();
         PrintFormat("FXGAP symbol=%s previous=%s latest=%s (session gap or missed observation)",
            snapshot.symbol,TimeToString(g_seen[i]),TimeToString(snapshot.bar_time));
         if(g_perf_ready) logging+=GetMicrosecondCount()-phase;
      }
      if(StringLen(g_keys[i])>0)
      {
         if(g_perf_ready) phase=GetMicrosecondCount();
         bool saved=FxSaveCheckpoint(g_keys[i],snapshot.bar_time);
         if(g_perf_ready) checkpoint+=GetMicrosecondCount()-phase;
         if(!saved)
         {
            g_state_fault=true;
            if(g_perf_ready) phase=GetMicrosecondCount();
            Print("FXSTATE checkpoint failure; observation stopped");
            if(g_perf_ready) logging+=GetMicrosecondCount()-phase;
            return false;
         }
      }
      g_seen[i]=snapshot.bar_time;
      if(g_perf_ready) phase=GetMicrosecondCount();
      PrintFormat("FXOBS symbol=%s bar=%s spread_points=%.2f",
         snapshot.symbol,TimeToString(snapshot.bar_time,TIME_DATE|TIME_MINUTES),snapshot.spread_points);
      if(g_perf_ready) logging+=GetMicrosecondCount()-phase;
   }
   if(g_perf_ready) phase=GetMicrosecondCount();
   datetime aligned=FxAlignedBar(g_bars,g_valid);
   if(g_perf_ready) sync+=GetMicrosecondCount()-phase;
   if(aligned>g_aligned)
   {
      g_aligned=aligned;
      if(g_perf_ready) phase=GetMicrosecondCount();
      PrintFormat("FXSYNC bar=%s symbols=%d",TimeToString(aligned),n);
      if(g_perf_ready) logging+=GetMicrosecondCount()-phase;
   }
   ulong elapsed=GetTickCount64()-started;
   if(elapsed>=2000)
   {
      g_slow_cycles++;
      if(g_perf_ready) phase=GetMicrosecondCount();
      PrintFormat("FXSLOW elapsed_ms=%I64u count=%I64u",elapsed,g_slow_cycles);
      if(g_perf_ready) logging+=GetMicrosecondCount()-phase;
   }
   return true;
}
void OnTimer()
{
   ulong market=0,checkpoint=0,sync=0,logging=0;
   ulong started=0;
   if(g_perf_ready) started=GetMicrosecondCount();
   bool completed=FxObserve(market,checkpoint,sync,logging);
   if(!g_perf_ready) return;
   ulong elapsed=GetMicrosecondCount()-started;
   FxPerfRecord(g_perf,completed,elapsed,market,checkpoint,sync,logging);
   if(FxPerfReady(g_perf)) FxPerfEmit(g_perf);
}
