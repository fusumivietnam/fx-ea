#ifndef FX_POSITION_SIZING_MQH
#define FX_POSITION_SIZING_MQH
#include <Core/TradeIntent.mqh>
// Estimate account-currency loss with broker contract metadata.
// No permission to trade is granted by this calculation.
bool FxSizeForBudget(const FxTradeIntent &x,const double budget,double &volume)
{
   volume=0;
   if(!FxIntentValid(x) || !MathIsValidNumber(budget) || budget<=0) return false;
   double minv=0,maxv=0,step=0;
   if(!SymbolInfoDouble(x.symbol,SYMBOL_VOLUME_MIN,minv) ||
      !SymbolInfoDouble(x.symbol,SYMBOL_VOLUME_MAX,maxv) ||
      !SymbolInfoDouble(x.symbol,SYMBOL_VOLUME_STEP,step)) return false;
   if(!MathIsValidNumber(minv) || !MathIsValidNumber(maxv) || !MathIsValidNumber(step)) return false;
   if(minv<=0 || maxv<minv || step<=0) return false;
   ENUM_ORDER_TYPE type=x.side==FX_BUY ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
   double profit=0;
   if(!OrderCalcProfit(type,x.symbol,minv,x.entry,x.stop,profit) ||
      !MathIsValidNumber(profit) || profit>=0) return false;
   double raw=MathMin(maxv,budget*minv/(-profit));
   if(!MathIsValidNumber(raw) || raw<minv) return false;
   double candidate=NormalizeDouble(minv+MathFloor((raw-minv)/step)*step,8);
   if(!MathIsValidNumber(candidate) || candidate<minv || candidate>maxv || candidate>raw) return false;
   if(!OrderCalcProfit(type,x.symbol,candidate,x.entry,x.stop,profit) ||
      !MathIsValidNumber(profit) || profit>=0 || -profit>budget) return false;
   volume=candidate;
   return true;
}
#endif
