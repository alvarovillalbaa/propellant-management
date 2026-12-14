# Weighted evaluation kernels bound pressure at every position

Last updated: 2026-11-20

Reuse the [parent acoustic equations and derivative-energy theorem](../gradient-pressure-v1/reference.md).
For every positive ramp,E and F are conserved after closure. The pressure lies
in continuous piecewise H1 and has reservoir trace0. Steps have distributional
gradients and remain outside the following argument. No new PDE trajectory or
physical parameter is inferred.

For k>0,set s=1/k² and define the positive quadratic form
H_s[u]=sum_i integral(u²+s*u_r²)/Zi dr on u(0)=0. Its operator is
-(s/Z)u''+u/Z,with continuity of u and weighted derivative at the interface
and natural free-end condition. Let G_s be its Green evaluation kernel.
Integration by parts gives u(x)=<G_s(.,x),u>_Hs,and
||G_s(.,x)||_Hs²=G_s(x,x). Cauchy-Schwarz gives

```
|p(x,t)|² <= G_s(x,x) H_s[p] <= 2(E+sF) G_s(x,x), t>=gamma.
```

The second inequality discards the nonnegative flow contributions to E,F.
This reproducing-kernel argument is standard mathematical context;see
[Ilyin and Zelik2013,section2.3,Lemma2.1](https://arxiv.org/pdf/1303.0957).
Our two-section formulas and conservative covers are derived here. We do not
claim a new general inequality,a sharp trajectory maximum or a continuous-k
optimum. The kernel's free-end condition defines the evaluation norm;it is not
an extra physical valve law. Endpoint evaluation follows the continuous trace
limit of interior evaluation.

Concatenate travel lengths t1,t2 with sum1. Write ci=cosh(k ti),si=sinh(k ti).
Normalize the left homogeneous solution by L(0)=0,L'(0)=k. The right solution
has H(1)=1,H'(1)=0. In local section coordinate x:

```
section1: L=sinh(kx),
          H=c2*cosh(k(t1-x))+(Z1/Z2)*s2*sinh(k(t1-x));
section2: L=s1*cosh(kx)+(Z2/Z1)*c1*sinh(kx),
          H=cosh(k(t2-x));
W=(s/Z)(L'H-LH')=[c1*c2+(Z1/Z2)*s1*s2]/(k Z1)>0;
G_s(x,x)=L(x)H(x)/W.
```

Both values and weighted derivatives match at the interface. Everywhere
L increases and H decreases,with nonnegative values. Thus on each closed
spatial cell[a,b],G_s(x,x)<=L(b)H(a)/W. Taking the maximum across both sections
is a continuous upper certificate. Endpoint evaluations supply lower
witnesses. A grid of point evaluations alone is never the upper proof.
The interface is covered from both sides,with continuous matching value.

The primary uses128cells/section and fixed k=1/16,1/8,1/4,1/2,1,2,4,8,16.
Positive64term cosh/sinh recurrences are rounded outward to2^-128 at each
term. The next term times1/(1-r),with r the following decreasing positive
ratio, bounds the entire remaining tail. Here0<=argument<=16. Final kernel
bounds round outward to2^-80. Every finite-ramp case retains all nine
pressure-square candidates2(E+F/k²)Gbar;the smallest upper wins,with catalogue
order ties. Old exact square/fourth-power certificates and lower witnesses
remain available,so no previous cap/order conclusion is weakened.

The audit uses exp(+x),reciprocal exp(-x),and weighted-flux transfer matrices
with a=1/(k Z):M=[[cosh,sinh/a],[a*sinh,cosh]]. A positive80term reduced-exp
series with geometric tail and directed192bit squaring encloses the functions.
The interface W=Lflux*H+L*Hflux is computed through separate matrix propagation.
A nested256cell/section cover contains each primary global kernel interval
and independently checks its witness. Source E,F and finite lower evidence
are reconstructed from all85frozen bodies and340postclosure states. This
shares the written acoustic model,the Green identity and rational arithmetic;
it is not a proof assistant or an independent physical experiment.

Neither kernel cover width nor rational root bracket is physical uncertainty.
The nine-k minimum need not be the best energy/gradient bound,and that bound
need not equal the actual pressure supremum. Pressure during closure,steps,
dimensional surge,friction,convection,wall/phase/cavitation dynamics,measured
valve response,authenticated source/transcription,metrology and native
tank/consumer admission remain unqualified. Operating authority is none.
