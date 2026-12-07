#property strict
// Compiler metadata only; project maturity remains V0.1 observation-only.
#property version "1.00"
#property description "FX-EA V0.1 observation-only prototype"
#include <Core/MarketData.mqh>
#include <Core/BarSync.mqh>
#include <Core/StateManager.mqh>
#include <Core/InstanceLock.mqh>
#include <Risk/PositionSizing.mqh>
#include <Risk/RiskGate.mqh>
input string InpSymbols="";
input string InpStateScope=""; // unique local scope; blank disables persistence
input ENUM_TIMEFRAMES InpTimeframe=PERIOD_H1;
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
   if(!EventSetTimer(2)) return INIT_FAILED;
   Print("FX-EA observation only; orders disabled");
   return INIT_SUCCEEDED;
}
void OnDeinit(const int reason)
{
   EventKillTimer();
   FxReleaseObservationLock(g_lock);
}
void OnTimer()
{
   if(!FxEnvironmentAllowed() || g_state_fault) return;
   if(!MQLInfoInteger(MQL_TESTER) &&
      (AccountInfoInteger(ACCOUNT_LOGIN)!=g_account || AccountInfoString(ACCOUNT_SERVER)!=g_server))
   {
      g_state_fault=true;
      Print("FXSTATE account context changed; observation stopped");
      return;
   }
   ulong started=GetTickCount64();
   int n=ArraySize(g_symbols);
   for(int i=0;i<n;i++)
   {
      FxSnapshot snapshot;
      g_valid[i]=FxReadClosedBar(g_symbols[i],InpTimeframe,snapshot);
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
         PrintFormat("FXGAP symbol=%s previous=%s latest=%s (session gap or missed observation)",
            snapshot.symbol,TimeToString(g_seen[i]),TimeToString(snapshot.bar_time));
      if(StringLen(g_keys[i])>0 && !FxSaveCheckpoint(g_keys[i],snapshot.bar_time))
      {
         g_state_fault=true;
         Print("FXSTATE checkpoint failure; observation stopped");
         return;
      }
      g_seen[i]=snapshot.bar_time;
      PrintFormat("FXOBS symbol=%s bar=%s spread_points=%.2f",
         snapshot.symbol,TimeToString(snapshot.bar_time,TIME_DATE|TIME_MINUTES),snapshot.spread_points);
   }
   datetime aligned=FxAlignedBar(g_bars,g_valid);
   if(aligned>g_aligned)
   {
      g_aligned=aligned;
      PrintFormat("FXSYNC bar=%s symbols=%d",TimeToString(aligned),n);
   }
   ulong elapsed=GetTickCount64()-started;
   if(elapsed>=2000)
   {
      g_slow_cycles++;
      PrintFormat("FXSLOW elapsed_ms=%I64u count=%I64u",elapsed,g_slow_cycles);
   }
}
