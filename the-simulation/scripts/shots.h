struct Film:Brush {
#include "rain.h"
#include "human.h"
#include "ch1.h"
#include "ch2.h"
#include "ch3.h"
#include "ch4.h"
#include "ch5.h"
#include "ch6.h"
#include "ch7.h"
#include "ch8.h"
#include "ch9.h"
#include "ch10.h"
#include "ch11.h"
void shoot(float when){
 clean(when);
 if(t<40) act0(); else if(t<82) act1(); else if(t<116) act2(); else if(t<156) act3(); else if(t<190) act4(); else if(t<222) act5(); else if(t<268) act6(); else if(t<309) act7(); else if(t<352) act8(); else if(t<395) act9(); else if(t<431) act10(); else if(t<480) act11();
 finish();
}
};
