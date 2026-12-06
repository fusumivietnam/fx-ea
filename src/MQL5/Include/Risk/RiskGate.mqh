#ifndef FX_RISK_GATE_MQH
#define FX_RISK_GATE_MQH
// Observation increment: fail closed, including demo. No approved order route.
bool FxEnvironmentAllowed()
{
   return (MQLInfoInteger(MQL_TESTER)!=0 ||
           AccountInfoInteger(ACCOUNT_TRADE_MODE)==ACCOUNT_TRADE_MODE_DEMO);
}
bool FxMaySubmitOrders()
{
   return false;
}
#endif
