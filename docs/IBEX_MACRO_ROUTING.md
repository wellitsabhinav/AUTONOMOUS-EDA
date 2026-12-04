# Ibex register-file routing

The experiment routes the standalone 32×32 register file characterized in the
[optimization evaluation](OPTIMIZATION_EVALUATION.md#ibex-memory-characterization).
It uses the cached Sky130HD ORFS image, the verified logical interface and
the original reset and zero-register behavior.

## Route the generated macro

The [manual](../README.md#characterize-and-route-the-memory-block) runs
[the pinned generator recipe](../examples/ibex-register-file/generate-rf.tcl)
in an attached Linux or WSL terminal. The separate experiment uses two cores
and 2,560 MiB of container memory. The recipe calls OpenROAD directly, with no
wall-clock timeout. The pinned executable reports a CPU build.

Preserve the console and container disposition along with each run. The first
prototype attempt reached its 540 s controller cap in detailed routing.
A later uncapped detached attempt lost its WSL daemon and returned Docker
exit 255, with OOMKilled false. The recovered uncapped attempt uses an attached
WSL launcher. At the recorded observation it was in detailed routing and using
about 554 MiB of its 2,560 MiB memory limit. The last visible message was
`DRT-0179`. OpenROAD's smaller 8×8 regression also stops reporting router
progress at this message. Check the process exit and saved outputs to determine
the result. [Upstream Sky130 regression log](https://github.com/The-OpenROAD-Project/OpenROAD/blob/master/src/ram/test/make_8x8_2r1w_sky130.ok)

## Independent signal routing

A separate trial loaded the characterized placement read-only, created the
Sky130HD routing tracks and placed the signal pins. OpenROAD globally routed
**4,699 nets with zero overflow** and saved the checkpoint and routing guides.
At this outline, global routing found capacity for the modeled signal demand.
Detailed pin access and spacing still need their own checks.

The first command exited after global routing because the pinned build rejects
the deprecated `-bottom_routing_layer` argument. The detail retry reopened the
saved checkpoint and guides, configured `met1–met5` with `set_routing_layers`,
and invoked `detailed_route` with DRC and guide-coverage reports enabled. The
330 s diagnostic attempt reached 80% of its initial iteration. The 8,520
violations reported at that point were intermediate router markers. A separate
uncapped retry uses the same saved inputs and a one-core, 768 MiB container.
It completed the initial detail pass with 173,169 µm of preliminary wire and
43,083 vias, then entered search and repair with 11,115 markers. Of those,
8,050 were `met1` shorts. The first two repair iterations reduced the marker
count to 7,155 and 6,664. At the second repair, 5,201 markers were `met1`
shorts. Global capacity was sufficient in the signal probe, and local shorts
dominate the detailed router's repair workload. A terminal violation report
and reopened checkpoint determine whether those repairs converge.

This signal-routing probe uses the reset-capable prototype before power-grid
construction and clock-tree synthesis. The external DFFRF generator needs
reset-capable storage and regenerated physical views for the pinned Ibex
interface. [Route receipt](evidence/ibex-macro-routing.json) ·
[External candidates](OPTIMIZATION_EVALUATION.md#open-source-register-file-options)

## Read the results

A completed detailed-route stage yields the native routing summary, a routed
OpenDB checkpoint and any generated abstract views. The placed macro's Liberty
uses placement-estimated parasitics. Evaluate an extracted timing model,
power and ground connectivity, GDS, platform DRC and LVS on the routed block
before integration. Replay the memory interface tests after integration into
the pinned Ibex configuration.

The [characterization receipt](evidence/ibex-memory-characterization.json)
binds the placed database, behavioral and gate tests, timing and switching
trace. The [open-source options](OPTIMIZATION_EVALUATION.md#open-source-register-file-options)
document the contract differences of the available Sky130 memory candidates.

## Reproduce the manual figures

Use the exact checkpoints referenced by the
[figure provenance](images/ibex-bringup/provenance.json) and verify their SHA-256
digests. Open the two checkpoints with the pinned image and
[the geometry exporter](../examples/ibex-register-file/manual-placement.tcl).
Mount each checkpoint read-only. Set `AEDA_MANUAL_ODB` to its container path
and `AEDA_MANUAL_GEOMETRY` to `ibex-placement.tsv` or `rf-placement.tsv`
with the shared figure output directory mounted at `/work`.

Run the [figure renderer](../examples/ibex-register-file/render_figures.py)
with the workspace-relative export directory as its argument after installing
the `visuals` extra. It verifies the retained checkpoints, checks the 992
storage cells in both layouts and writes PNGs plus their provenance.
