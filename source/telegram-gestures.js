/* Native host gestures must be disabled before a finger starts rotating the core. */
const TELEGRAM_CORE=(()=>{
 function attach(tg,hasCore){
  const swipes=tg.isVerticalSwipesEnabled!==false,confirmation=tg.isClosingConfirmationEnabled===true;
  const supports=v=>tg.isVersionAtLeast?.(v)===true;
  let protectedCore=false;
  function sync(){const active=hasCore();if(active===protectedCore)return;protectedCore=active;
   if(supports('7.7')){if(active)tg.disableVerticalSwipes?.();else if(swipes)tg.enableVerticalSwipes?.()}
   if(supports('6.2')){if(active)tg.enableClosingConfirmation?.();else if(!confirmation)tg.disableClosingConfirmation?.()}
  }
  sync();return sync;
 }
 return {attach};
})();
