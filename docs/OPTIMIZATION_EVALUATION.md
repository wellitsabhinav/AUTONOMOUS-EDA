# Optimization evaluation

## Bounded GCD campaign

Campaign `3563e8e28ec145239fc5f6f1a0ab9f69` used the retained GCD baseline at 1.1 ns, Sky130HD corner `tt_025C_1v80`, and the pinned Linux image. The same controller, physical profile, two cores, 1,200 MiB memory allocation, and 900-second per-candidate cap applied to all proposals. The approved pool was 30, 46, 24, 34, 42, and 52% `CORE_UTILIZATION`. The campaign permitted four new implementations and one running candidate at a time.

| Proposal | Utilization | Setup slack, ns | Hold slack, ns | Cell area, µm² | Power estimate, mW | Wirelength, µm | Controller + deck time, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Retained baseline | 38% | −1.20488 | +0.429847 | 4414.23 | 5.28940 | 7425 | Unavailable |
| Grid | 30% | −1.17831 | +0.431021 | 4463.03 | 5.32243 | 7500 | 162.23 |
| Grid | 46% | −1.33046 | +0.453976 | 4309.13 | 5.36263 | 8617 | 187.94 |
| Deterministic fallback | 24% | −1.20969 | +0.432164 | 4239.07 | 5.02826 | 7439 | 152.53 |
| Live model | 42% | −1.22107 | +0.421083 | 4376.70 | 5.49309 | 7500 | 167.36 |

All four reached final timing, independently reopened GDS, and passed hold, router checks, platform DRC and LVS. Final global-route overflow was zero. All four failed setup and are **infeasible**. The physical and full-acceptance frontiers are empty. Full signoff evidence, including equivalence and timing coverage, remains unavailable. The best infeasible setup candidate gained 0.02657 ns and used 48.80 µm² more cell area. The smallest-area candidate saved 175.16 µm² and lost 0.00481 ns of setup slack. Peak memory was unmeasured.

The search stopped at `MAX_CANDIDATES_REACHED`. Four reservations consumed 729.84 seconds of candidate wall time and 783.70 seconds of campaign wall time against a 3,600-second budget. Controller and deck runtime totaled 670.06 seconds. Candidate reservations, report hashes, status changes and model events remain in `experiments/optimization-gcd-m8`.

Two local proposer evaluations were rejected before model dispatch because the initial sensitive-text check matched serialized JSON protocol syntax. The 24% fallback ran to completion. The campaign was interrupted around the next proposal and resumed within the existing approval. The live journal has four candidate reservations and no interrupted physical stage. After fixing the check to inspect untrusted content fields, CPU Qwen2.5-0.5B-Instruct Q4_K_M selected 42% in 11.36 s with 1,300 input and 9 output tokens over loopback. Paid cost was zero. The guided result reduced area by 37.53 µm² and lost 0.01619 ns of setup slack relative to the baseline. This single guided implementation provides no evidence of general search superiority.

## Milestone 8 Ibex planning

The retained 8 ns Ibex evidence records −0.377013 ns setup slack, +0.426791 ns hold margin, zero platform DRC violations and matched LVS. Milestone 8 generated typed utilization candidates against the pinned 50% default and limited approval to GCD.

## Milestone 13 guided Ibex bring-up

The first run for [issue #47](https://github.com/wellitsabhinav/AUTONOMOUS-EDA/issues/47) targeted native global routing at the original 8 ns clock. It used the pinned Sky130HD image, Ibex config, RTL and SDC. The normalized synthesis SDC matched the retained reference. The plan offered 42%, 46% and 38% core utilization, with one candidate, two CPUs, 2,560 MiB of container memory, 600 s per stage and 900 s per candidate.

Local Qwen2.5-0.5B-Instruct selected 42% in 6.81 s with 562 input tokens and 16 output tokens. The controller validated the choice, reserved the candidate and rehashed its outputs. The campaign completed in 776.39 s with `VERIFIED_CHECKPOINT`. The peak measured container memory was 538 MiB during clock-tree synthesis. All five native stages exited successfully and Docker reported no OOM kills.

| Verified stage | Wall time (s) |
| --- | ---: |
| Synthesis | 108.00 |
| Floorplan | 101.78 |
| Placement | 112.83 |
| Clock-tree synthesis | 160.79 |
| Global route | 252.17 |

Yosys and OpenROAD reported 14,043 mapped standard cells at synthesis and 21,771 at global route. Global-route estimates were −0.512707 ns setup slack and +0.422126 ns hold slack. The campaign recorded these observations without ranking PPA. Detailed routing, final extraction, timing coverage, extracted STA, platform DRC, LVS and GDS reopening await qualification.

The full run, journal and logs are under `experiments/m13-ibex-bringup-01/campaign`. The compact receipt binds the plan, chosen action, native logs, resource reports and checkpoint hashes. This trial exercised one guided selection and one native implementation through global route. [Native receipt](evidence/ibex-bringup.json)

## Ibex memory characterization

OpenDB reopened the exact synthesis and global-route databases from the bring-up candidate and found zero hard macros in both. Ibex uses `ibex_register_file_ff` with 32 architectural words of 32 bits, two asynchronous read ports and one rising-edge write port. Register `x0` reads zero and discards writes. A falling edge on reset clears the 31 writable words. Both databases contained the same 992 `sky130_fd_sc_hd__dfrtp_1` storage flops, totaling 24,823.808 µm² for the flops. The core's worst global-route setup path ends at one of those flops, with the decode and write-data logic on the path. [Ibex register-file specification](https://ibex-core.readthedocs.io/en/latest/03_reference/register_file.html) · [Native receipt](evidence/ibex-memory-characterization.json)

An isolated remap of the pinned RTL measured 3,626 cells and 51,574.464 µm² of cell area for the complete soft register file. Under cell-only timing at the typical corner, the two address-to-data paths were 4.456 ns and 4.519 ns with a 0.1 ns input slew and 20 fF output load.

### Standalone 32×32 prototype

The pinned OpenROAD RAM generator placed a separate `ibex_rf_32x32_2r1w` candidate with 992 storage flops, two asynchronous read ports, one synchronous write port, active-low asynchronous reset and hardwired `x0`. Icarus compared the generated behavioral model and the placed gate netlist against the pinned Ibex RTL. Each simulation passed 576 paired-read checks covering reset, both read ports, writes, reads before and after the write edge, and writes to `x0`. The gate run used functional cell models derived from the pinned Liberty and no-signal models for 1,188 physical tap instances. [OpenROAD generator](https://openroad.readthedocs.io/en/latest/main/openroad/ram/README.html)

| Typical-corner observation at 1.8 V, 25 °C | Placed prototype |
| --- | ---: |
| Placed outline | 717.140 × 89.760 µm |
| Outline area | 64,370.486 µm² |
| Standard-cell area from the timing model | 55,616.945 µm² |
| Address-to-data delay, read ports A and B | 2.416327 ns and 2.416584 ns |
| Worst write-path setup and hold slack in the 8 ns probe | +3.826416 ns and +0.891041 ns |
| Gate-trace modeled power | 7.628633 mW |

OpenSTA used placement-estimated wire parasitics, 0.1 ns input slew, 20 fF output load and zero external delays. A 2,113 ns gate trace annotated 20,680 pins and left one pin unannotated for power. The earlier vectorless activity propagation failed to converge. OpenSTA wrote and independently reopened the placement timing Liberty. The separate detailed-route attempt reached its 540 s cap. Its last visible log line reported pin-query initialization. Final routing, extracted STA, GDS, DRC, LVS and Ibex integration await qualification.

### Shipped hard macros

Both shipped macros use a shared read/write port and a second read port. Their clocked outputs and port sharing differ from Ibex's simultaneous two-read, one-write interface. OpenROAD and KLayout read the LEF and GDS, and OpenSTA loaded both typical-corner Liberty files.

| Shipped macro | Organization | LEF area (µm²) | Native view findings |
| --- | --- | ---: | --- |
| `RAM32_1RW1R` | 32×64 | 217,606.422 | LEF and GDS extents agree. The Liberty lists 10.9 ns rising clock-to-output delay. |
| `sky130_sram_1rw1r_44x64_8` | 64×44 | 105,706.655 | Liberty lists 0.317–0.462 ns falling clock-to-output and 3.998 µW nominal leakage. The GDS bounding box is 0.490 µm wider and 0.500 µm taller than the LEF outline. |

The KLayout metal-connectivity scan found two nets joining VDD and ground labels in the pinned 44×64 OpenRAM GDS. The same met1–met4 scan found zero joined supply labels in `RAM32_1RW1R`. These scans record direct metal connectivity. Extracted LVS and full electrical qualification remain open. [Upstream OpenRAM report](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/issues/4752)

Native scripts, model views, timing and power reports, simulation traces and the timed-out route attempt are retained in `experiments/m13-ibex-memory-01`. [Hash-bound characterization receipt](evidence/ibex-memory-characterization.json)

### Open-source register-file options

The comparison uses the pinned Ibex contract. The architectural depth is 32, `x0` is fixed at zero, and all 31 writable words clear asynchronously. Read A and B must remain available while the write address and data are independent.

| Source | Fit for the pinned Sky130HD experiment |
| --- | --- |
| OpenROAD `generate_ram` | The selected prototype uses 2R1W, unregistered read addresses, word zero and reset-capable storage. The Sky130HD behavioral and placed-gate comparisons passed. [Generator](https://openroad.readthedocs.io/en/latest/main/openroad/ram/README.html) |
| AUCOHL `DFFRF_2R1W` | The closest alternate generator supports Sky130HD 32×32, two combinational reads, a clocked write and hardwired `x0`. Its exposed interface and storage cells lack the required asynchronous reset. Reset-capable storage would require new characterization and physical views. [RTL model](https://raw.githubusercontent.com/AUCOHL/DFFRAM/main/models/rf/model.v) · [Sky130HD cells](https://raw.githubusercontent.com/AUCOHL/DFFRAM/main/platforms/sky130A/sky130_fd_sc_hd/block_definitions.v) |
| VLSIDA OpenRAM and SRAM22 | The reviewed Sky130 examples use clocked access and a shared read/write port. They cannot serve Ibex's two independent asynchronous reads while completing a write. [OpenRAM model](https://raw.githubusercontent.com/VLSIDA/sky130_sram_macros/main/sky130_sram_1kbyte_1rw1r_32x256_8/sky130_sram_1kbyte_1rw1r_32x256_8.v) · [SRAM22 model](https://raw.githubusercontent.com/ucb-substrate/sram22_sky130_macros/main/sram22_64x32m4w8/sram22_64x32m4w8.v) |
| ORFS `AUTO_MEMORIES` Ibex example | The ASAP7 example implements the exact logical register-file contract and illustrates integration. Its physical views target ASAP7. [ORFS memory integration](https://openroad-flow-scripts.readthedocs.io/en/latest/user/AutoMemories.html#platform-support) |

The [routing follow-up](IBEX_MACRO_ROUTING.md) records current native route evidence and remaining gates. The [license inventory](../THIRD_PARTY_NOTICES.md) identifies the upstream terms.

## Reproduction

The [optimization guide](OPTIMIZATION.md) provides the CLI sequence. Use the retained baseline referenced by the [GCD index](evidence/gcd-sky130hd-index.json). The [example gallery](EXAMPLE_GALLERY.md) includes the measured area/slack plot, feasibility matrix, budget summary and source-backed layout views.
