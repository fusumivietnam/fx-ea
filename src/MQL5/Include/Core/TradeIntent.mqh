#ifndef FX_TRADE_INTENT_MQH
#define FX_TRADE_INTENT_MQH
// An intent is a proposal, never an executable trade request.
enum FxSide { FX_BUY=0, FX_SELL=1 };
struct FxTradeIntent
{
   string symbol;
   string strategy_id;
   datetime bar_time;
   FxSide side;
   double entry;
   double stop;
   double target;
};
bool FxIntentValid(const FxTradeIntent &x)
{
   if(StringLen(x.symbol)==0 || StringLen(x.strategy_id)==0 || x.bar_time<=0)
      return false;
   if(!MathIsValidNumber(x.entry) || !MathIsValidNumber(x.stop) ||
      !MathIsValidNumber(x.target) || x.entry<=0 || x.stop<=0 || x.target<=0)
      return false;
   if(x.side==FX_BUY) return x.stop<x.entry && x.entry<x.target;
   if(x.side==FX_SELL) return x.target<x.entry && x.entry<x.stop;
   return false;
}
#endif
