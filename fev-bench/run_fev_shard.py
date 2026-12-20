"""fev-bench (AWS, github.com/autogluon/fev): run Atlas-TS on one shard of the 100 tasks, exactly as models/evaluate.py.

The loop, the summary call and the extra columns are those of fev's models/evaluate.py; only the task list is split
(tasks[shard::shards]) so that the benchmark fits in several Kaggle sessions. `--merge` joins the shards back in the
benchmark's task order into one results CSV (benchmarks/fev_bench/results/atlas-ts.csv).

  python run_fev_shard.py --fev /kaggle/working/fev --shard 0 --shards 4 --out /kaggle/working
"""
import argparse, importlib.util, json, os, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--fev", required=True, help="a clone of github.com/autogluon/fev containing models/atlas-ts")
ap.add_argument("--shard", type=int, required=True)
ap.add_argument("--shards", type=int, default=4)
ap.add_argument("--out", default=".")
ap.add_argument("--model-kwargs", default="{}")
ap.add_argument("--merge", default="", help="join the shard CSVs in --out into this results file and stop")
a = ap.parse_args()
if a.merge:
    import glob
    import pandas as pd
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(a.out, "atlas-ts_shard*.csv")))], ignore_index=True)
    df = df.sort_values("task_index").drop(columns=["task_index"]).drop_duplicates("task_name")
    df.to_csv(a.merge, index=False); print(f"{len(df)} tasks -> {a.merge}"); sys.exit(0)

import pandas as pd  # noqa: E402
import fev  # noqa: E402

spec = importlib.util.spec_from_file_location("models.atlas-ts", os.path.join(a.fev, "models", "atlas-ts", "model.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
model = fev.ForecastingModel.get_model_cls("atlas-ts")(**json.loads(a.model_kwargs))
bench = fev.Benchmark.from_yaml(os.path.join(a.fev, "benchmarks", "fev_bench", "tasks.yaml"))
tasks = list(enumerate(bench.tasks))[a.shard::a.shards]
extra = {"model_class": "atlas-ts", "model_kwargs": a.model_kwargs}
f_out = os.path.join(a.out, f"atlas-ts_shard{a.shard}.csv")
done = set(pd.read_csv(f_out)["task_name"]) if os.path.exists(f_out) else set()
rows = [pd.read_csv(f_out)] if done else []
print(f"shard {a.shard}/{a.shards}: {len(tasks)} tasks, {len(done)} already done", flush=True)
for i, task in tasks:
    if task.task_name in done:
        continue
    t0 = time.time()
    preds = model.fit_predict(task)
    s = task.evaluation_summary(preds, model_name="atlas-ts", training_time_s=model.training_time,
                                inference_time_s=model.inference_time,
                                trained_on_this_dataset=task.dataset_config in model.trained_on_datasets, extra_info=extra)
    s["task_index"] = i
    rows.append(pd.DataFrame([s]))
    pd.concat(rows, ignore_index=True).to_csv(f_out, index=False)            # written after every task (resumable)
    print(f"[{i:3d}] {task.task_name}: {task.eval_metric} {s['test_error']:.4f} MASE {s.get('MASE', float('nan')):.4f} "
          f"train {model.training_time:.0f}s infer {model.inference_time:.1f}s ({time.time() - t0:.0f}s)", flush=True)
print(f"SHARD-DONE {a.shard}", flush=True)
