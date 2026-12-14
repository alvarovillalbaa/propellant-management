# Geometry-matched ideal-wave closure v1

This successor constructs prescribed-flow closures for the same ideal two-section
acoustic model. It asks whether the whole wave field can reach exact rest without
reopening, and certifies pressure during the complete transient as well as after
closure. All 17 inherited geometries receive both registered BOX and TRIANGLE
base designs; all 85 earlier step/ramp roles remain unchanged.

Read [protocol](protocol.json), [derivation](reference.md) and
[source review](source-review.md). New field containers carry complete temporal
polynomials, spatial snapshot cells and continuous pressure certificates.
The primary uses closed finite waves and polynomial antiderivatives. An
independent scattering queue must terminate, satisfy complete all-time delay
identities, and reconstruct the fields with interpolation and exact quadrature.

The four-transit BOX design can have signed delay weights while its actual
closing rate stays nonnegative. Reopening is checked on complete time intervals;
incompatible profiles remain explicit. The longer TRIANGLE recipe also covers
large impedance ratios in the written model. Zero residual energy does not remove
earlier pressure. The certified whole-line peak belongs to each declared shape;
no optimal waveform is claimed. Only BOX has the same duration as the old
four-transit linear-ramp comparison.

These are exact-geometry, lossless, normalized mathematical designs. They do not
identify physical valve response, dimensional pressure, robustness to geometry
error, calibrated uncertainty or tank/consumer applicability. No actual valve,
hardware or operating system is controlled. Source authentication, independent
transcription and compatible geometry/load/pressure/flow metrology remain open.

First inputs, code, fields and outcomes remain immutable after freeze. Replays
use existing Python 3.11/3.12 environments without installations; native checks
retain their existing reference runtime. Source export/fresh installation remains
unverified while the storage reserve fails. No recovered-laptop data is merged.
