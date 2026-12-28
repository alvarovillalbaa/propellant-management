"""First two-section acoustic mode with exact sign-certified root brackets."""
from fractions import Fraction as Q
from functools import lru_cache


def outward(a,bits=80):
    n=2**bits;return [Q(a[0].numerator*n//a[0].denominator,n),Q(-((-a[1].numerator*n)//a[1].denominator),n)]


def product(a,b):
    v=[x*y for x in a for y in b];return [min(v),max(v)]


@lru_cache(maxsize=1)
def pi_bounds():
    def atan(x):
        a=sum(((-1)**k*x**(2*k+1)/Q(2*k+1) for k in range(48)),Q(0));return [a,a+x**97/97]
    a,b=atan(Q(1,5)),atan(Q(1,239));return outward([16*a[0]-4*b[1],16*a[1]-4*b[0]],120)


def trig(x):
    if not 0<=x<=Q(3,2):raise ValueError('first positive tangent branch')
    sine=cosine=Q(0);st=x;ct=Q(1)
    for k in range(24):
        sine+=(-1)**k*st;cosine+=(-1)**k*ct
        st*=x*x/((2*k+2)*(2*k+3));ct*=x*x/((2*k+1)*(2*k+2))
    return [outward([sine-st,sine+st],96),outward([cosine-ct,cosine+ct],96)]


def determinant(w,tau1,tau2,r):
    if min(tau1,tau2,r)<=0:raise ValueError('positive section data')
    a,b=trig(w*tau1),trig(w*tau2);c=product(a[1],b[1]);s=product(a[0],b[0])
    return outward([c[0]-r*s[1],c[1]-r*s[0]])


def solve(tau1,tau2,r,protocol):
    if min(tau1,tau2,r)<=0:raise ValueError('positive section data')
    lo=Q(0);hi=Q(3,2)/max(tau1,tau2);queries=[]
    assert pi_bounds()[0]>3
    def query(w):
        f=determinant(w,tau1,tau2,r);sign='POSITIVE' if f[0]>0 else 'NEGATIVE' if f[1]<0 else 'UNRESOLVED'
        row={'omega_rad_s':w,'determinant_interval':f,'sign':sign};queries.append(row);return sign
    if query(lo)!='POSITIVE' or query(hi)!='NEGATIVE':raise ValueError('first-branch bracket not established')
    for _ in range(protocol['maximum_bisections']):
        if hi-lo<=Q(protocol['omega_bracket_width_rad_s']):break
        mid=(lo+hi)/2;sign=query(mid)
        if sign=='POSITIVE':lo=mid
        elif sign=='NEGATIVE':hi=mid
        else:raise ValueError('unresolved registered root query')
    if hi-lo>Q(protocol['omega_bracket_width_rad_s']):raise ValueError('root refinement cap')
    pi=pi_bounds();frequency=[lo/(2*pi[1]),hi/(2*pi[0])];period=[2*pi[0]/hi,2*pi[1]/lo]
    return {'omega_bracket_rad_s':[lo,hi],'frequency_interval_Hz':outward(frequency),'period_interval_s':outward(period),'queries':queries,
        'first_positive_mode':True,'positive_tangent_branch_proved':True}
