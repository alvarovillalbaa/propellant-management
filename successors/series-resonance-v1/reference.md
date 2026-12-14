# Travel time is not the resonance period of an impedance step

The source is Lewandowski and Adamkowski,
[Applied Sciences 14(16),7173 (2024)](https://doi.org/10.3390/app14167173),
Tables1-3 and Section2/3. Its two water-filled copper sections have different
diameters. Table1 reports a passage-time-based speed in section2 and a
constitutive-ratio estimate in section1. Table3 also supplies speeds inferred
from the final oscillation period. Both methods share the ratio assumption;
the second uses the very period later compared. These are tabulated estimates,
not independent measurements of every parameter or a new validation set.

Only [normalized web exports](rendered-source-capture-v1.0.1.json) were retained.
They preserve all selected rows and original tokens, including signed percent
entries. The direct [HTTP acquisition failure](acquisition.json) and the first
export receipt remain; a separate correction records one appended LF per
export. No original HTML/PDF body digest or independent transcription review
is established. The supporting time series are offered on request by the
article; none were acquired or requested. The [search record](source-search.json)
retains other availability/domain limitations without admitting those sources.

## First mode of the stated ideal line

Use pressure perturbation p and volumetric flow q. In section i, with common
constant density rho, wave speed ai and area Ai, the linear lossless equations
are p_t+(rho*ai^2/Ai)*q_x=0 and q_t+(Ai/rho)*p_x=0. Define impedance Zi=rho*ai/Ai
and transit ti=Li/ai. A harmonic transfer over one section has diagonal cos(w*ti)
and off-diagonal terms proportional to Zi*sin(w*ti) and sin(w*ti)/Zi.
Pressure and volumetric flow are continuous at the interface. Upstream p=0
and downstream q=0 therefore give the characteristic equation

```
D(w)=cos(w*t1)*cos(w*t2)-r*sin(w*t1)*sin(w*t2)=0
r=Z1/Z2=a1*D2^2/(a2*D1^2).
```

This is the source Equation9 written without tangent poles. On the positive
branch before either w*ti=pi/2, it is equivalent to
`r*tan(w*t1)*tan(w*t2)=1`. The left side increases strictly from zero to
infinity as the first pole is approached, so exactly one first positive root
exists there. The registered rational upper bracket has w*max(ti)=3/2<pi/2;
its strict negative determinant must be established, not assumed for all inputs.

Replacing the line by a uniform section preserving total transit gives period
Tu=4*(t1+t2) and speed au=(L1+L2)/(t1+t2). If r=1, the characteristic reduces
to cos(w*(t1+t2)), so this replacement preserves the first period. At its
candidate root wu=pi/(2*(t1+t2)), however,

```
D(wu)=(1-r)*sin(wu*t1)*sin(wu*t2).
```

Thus for r<1 the true first root is larger than wu and its period smaller
than Tu. For r>1 the ordering reverses. Matching transit alone omits interface
impedance. The pressure reflection coefficient for incidence from section2
is (Z1-Z2)/(Z1+Z2); its nonzero value is a model descriptor, not a measured
echo amplitude, valve calibration or pressure-load prediction.

The independent audit uses
`2*D=(1+r)*cos(w*(t1+t2))+(1-r)*cos(w*(t1-t2))`, separate cosine Taylor
bounds, another pi identity and a separate parser for the retained source.
Every registered bisection sign and final root bracket is checked. Signed
period residuals use the exact printed period token as denominator. No
physical acceptance threshold, source uncertainty distribution or parameter
refit is introduced. Simple reductions from the printed passage time and
printed period are retained as diagnostics; rounded source estimates need
not equal reductions of rounded inputs. Original source percent tokens remain
unaltered rather than being silently replaced by recalculated numbers.

## Scope and attribution

All computed periods refer to this two-section linear model. Real friction,
wall/support dynamics, gas content, finite valve response, sensor transfer,
damping and period extraction may change observed behavior. They are not
separately identified here. Period-calibrated cards cannot establish predictive
accuracy on their calibration period. No old tank/consumer/native valve model
is requalified, and no dimensional surge, material strength, fuel property,
hardware instruction or operating authority is produced.

Attribution: Mariusz Lewandowski and Adam Adamkowski, Szewalski Institute of
Fluid-Flow Machinery, Polish Academy of Sciences. The captured article footer
declares CC BY4.0; [license](https://creativecommons.org/licenses/by/4.0/).
The source text is excerpted/normalized by the web tool, with the extra LF
documented above. The present code and tables are a new derived analysis;
no author endorsement or new primary measurement is claimed.
