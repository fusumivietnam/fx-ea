#ifndef FX_BAR_SYNC_MQH
#define FX_BAR_SYNC_MQH
// Latest-only observation barrier; never forward-fill missing symbols.
datetime FxAlignedBar(const datetime &bars[],const bool &valid[])
{
   int n=ArraySize(bars);
   if(n<1 || ArraySize(valid)!=n || !valid[0] || bars[0]<=0) return 0;
   for(int i=1;i<n;i++)
      if(!valid[i] || bars[i]!=bars[0]) return 0;
   return bars[0];
}
#endif
