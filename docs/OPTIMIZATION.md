# Budgeted physical-design optimization

The optimizer proposes and executes isolated changes through the existing seven-stage ORFS controller. It reuses valid checkpoints after interruption. A timing-closure campaign runs the independent DRC and LVS targets and evaluates setup and hold at the original clock. Full acceptance includes the additional schema 1 gates. A bring-up campaign can stop at an earlier verified checkpoint.

Install the base package on Linux or WSL2 for execution. The pinned image must already be cached. Use the [reference-index preparation steps](TIMING_DIAGNOSIS.md) to create a local GCD baseline copy. Keep its original evidence separate from the campaign directory.

~~~sh
autonomous-eda optimize plan experiments/gcd-search \
  --baseline .local/diagnosis-reference/gcd --utilization 30 46 24 34 42 52 \
  --strategy paired --max-candidates 4 --seconds 3600 --candidate-seconds 900 \
  --memory-mib 1200 --model qwen2.5-0.5b \
  --endpoint http://127.0.0.1:18117/v1/chat/completions
autonomous-eda optimize approve experiments/gcd-search --digest PLAN_DIGEST
autonomous-eda optimize run experiments/gcd-search
autonomous-eda optimize report experiments/gcd-search --json
autonomous-eda optimize frontier experiments/gcd-search --profile physical
autonomous-eda artifacts render experiments/gcd-search --all
autonomous-eda artifacts gallery experiments/gcd-search
~~~

The plan lists candidate settings and their digest before approval. Review the design, objectives, verification profile and resource limits. `status`, `compare` and `frontier` read the campaign database. `resume` continues the existing reservation. `cancel` records revocation and stops active execution at the next budget poll. A stopped campaign exports `report.json` and `report.md`. Rendering adds the PNGs and their manifests. The campaign database records Linux canonical paths, so inspect a WSL-created campaign from the same WSL mount.

With the `visuals` extra installed, `optimize run` and `resume` export campaign and run PNGs after execution. Use `--no-render` to defer that work. For standalone controller runs, use `verify RUN --render` after implementation or run the artifact renderer separately.

`grid` visits the supplied values in order. `random` shuffles that same finite set with `--seed`. `guided` asks a local model to choose among remaining legal values. `paired` runs the first half as a grid and uses guided selection for the remaining reservations. A disabled or rejected model response uses the next legal grid value and records the fallback. Proposal effects and resource estimates remain predictions. The evaluator reads measured outcomes from the controller and verification artifacts.

## Ibex bring-up

Use `--bringup-through` to check how the agent handles a larger design. Start with the [hash-verified Ibex reference](TIMING_DIAGNOSIS.md#reproduce-the-reference-runs) and a local model endpoint. This plan targets global routing with one candidate at Ibex's original 8 ns clock. The reference uses 50% core utilization.

~~~sh
autonomous-eda optimize plan experiments/ibex-bringup \
  --baseline .local/diagnosis-reference/ibex --bringup-through grt \
  --utilization 42 46 38 --strategy guided --max-candidates 1 \
  --seconds 1000 --candidate-seconds 900 --stage-seconds 600 \
  --memory-mib 2560 --storage-mib 768 --max-model-calls 1 \
  --model qwen2.5-0.5b-instruct --endpoint http://127.0.0.1:18117/v1/chat/completions --json
autonomous-eda optimize approve experiments/ibex-bringup --digest PLAN_DIGEST
autonomous-eda optimize run experiments/ibex-bringup --no-render
autonomous-eda optimize report experiments/ibex-bringup --json
~~~

Review the exact plan digest, stage target, legal utilization values and resource limits before approval. A bring-up run reports the verified stage sequence, model decision, terminal reason and available timing and PPA measurements. `VERIFIED_CHECKPOINT` means the requested native stage and its prerequisites rehashed. Physical feasibility still uses the existing gates. Use `--bringup-through finish` when the trial budget can cover detailed routing and stream-out.

See the [policy](OPTIMIZATION_POLICY.md), [schema](OPTIMIZATION_SCHEMA.md), [evaluation](OPTIMIZATION_EVALUATION.md) and [example gallery](EXAMPLE_GALLERY.md).
