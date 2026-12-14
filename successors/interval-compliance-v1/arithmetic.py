"""Small directed Decimal boxes;transcendental correctness remains a stated trust."""
from decimal import Decimal as D,Context,ROUND_FLOOR,ROUND_CEILING,ROUND_HALF_EVEN
from fractions import Fraction as F
from functools import lru_cache
from math import factorial

PRECISION=80
DOWN=Context(prec=PRECISION,rounding=ROUND_FLOOR)
UP=Context(prec=PRECISION,rounding=ROUND_CEILING)
NEAR=Context(prec=PRECISION,rounding=ROUND_HALF_EVEN)

def decimal(x,context):
    if isinstance(x,F):return context.divide(D(x.numerator),D(x.denominator))
    if isinstance(x,D):return x
    if type(x) not in (int,str):raise TypeError('exact decimal string,integer or Fraction required')
    out=D(x)
    if not out.is_finite():raise ValueError('finite scalar required')
    return out

class I:
    def __init__(self,lo=0,hi=None):
        if isinstance(lo,I):self.lo,self.hi=lo.lo,lo.hi;return
        self.lo=decimal(lo,DOWN);self.hi=decimal(lo if hi is None else hi,UP)
        if not self.lo.is_finite() or not self.hi.is_finite() or self.lo>self.hi:raise ValueError('ordered finite interval required')
    def __add__(self,other):
        other=I(other);return I(DOWN.add(self.lo,other.lo),UP.add(self.hi,other.hi))
    __radd__=__add__
    def __neg__(self):return I(self.hi.copy_negate(),self.lo.copy_negate())
    def __sub__(self,other):return self+-I(other)
    def __rsub__(self,other):return I(other)+-self
    def __mul__(self,other):
        other=I(other);ends=[(a,b) for a in [self.lo,self.hi] for b in [other.lo,other.hi]]
        return I(min(DOWN.multiply(a,b) for a,b in ends),max(UP.multiply(a,b) for a,b in ends))
    __rmul__=__mul__
    def __truediv__(self,other):
        other=I(other)
        if other.lo<=0<=other.hi:raise ValueError('division through zero')
        return self*I(DOWN.divide(D(1),other.hi),UP.divide(D(1),other.lo))
    def __rtruediv__(self,other):return I(other)/self
    def square(self):
        lo=D(0) if self.lo<=0<=self.hi else min(DOWN.multiply(x,x) for x in [self.lo,self.hi])
        return I(lo,max(UP.multiply(x,x) for x in [self.lo,self.hi]))
    def sqrt(self):
        if self.lo<0:raise ValueError('nonnegative square root only')
        return I(D(0) if not self.lo else NEAR.next_minus(NEAR.sqrt(self.lo)),NEAR.next_plus(NEAR.sqrt(self.hi)))
    def exp(self):
        if self.lo==self.hi==0:return I(1)
        return I(NEAR.next_minus(NEAR.exp(self.lo)),NEAR.next_plus(NEAR.exp(self.hi)))
    def ln(self):
        if self.lo<=0:raise ValueError('positive logarithm only')
        if self.lo==self.hi==1:return I(0)
        return I(NEAR.next_minus(NEAR.ln(self.lo)),NEAR.next_plus(NEAR.ln(self.hi)))
    def abs(self):return I(0 if self.lo<=0<=self.hi else min(self.lo.copy_abs(),self.hi.copy_abs()),max(self.lo.copy_abs(),self.hi.copy_abs()))
    def dump(self):return [str(self.lo),str(self.hi)]
    def contains(self,x):return self.lo<=decimal(x,DOWN) and decimal(x,UP)<=self.hi

@lru_cache(None)
def pi():
    def atan(q):
        x=F(1,q);partial=sum((-1)**j*x**(2*j+1)/(2*j+1) for j in range(80));next_term=x**161/161
        return I(partial,partial+next_term)
    return 16*atan(5)-4*atan(239)

def trig(x,cos=False):
    x=I(x)
    if x.abs().hi>2:raise ValueError('registered short-phase bound exceeded')
    if x.lo==x.hi==0:return I(1 if cos else 0)
    term=I(1) if cos else x;total=term;xs=x.square()
    for j in range(1,40):
        term=-term*xs/((2*j-1)*(2*j) if cos else (2*j)*(2*j+1));total+=term
    order=80 if cos else 81;remainder=I(x.abs().hi)
    out=I(1)
    for _ in range(order):out*=remainder
    error=(out/factorial(order)).hi
    return I(max(D(-1),(total-I(error)).lo),min(D(1),(total+I(error)).hi))

