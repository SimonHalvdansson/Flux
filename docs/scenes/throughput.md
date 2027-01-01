# Timing the scene queue

Use one worker per checkout. To see what is already running, open [the local status page](http://127.0.0.1:8765/status) or use `python tools/scene_queue.py list` for the built-in worker. A separate batch can also report to the page. Leave an active worker alone and choose its options at the start of the next run.

## Choosing the worker

| Machine | Start a worker in its own terminal |
| --- | --- |
| MacBook with Metal, Linux, or a machine with little spare memory | `python tools/scene_queue.py run` |
| Windows workstation with spare system RAM | `python tools/scene_queue.py run --overlap` |
| Windows with one NVIDIA GPU and spare system and video memory, experimental | `python tools/scene_queue.py run --stagger` |

The ordinary worker already lets the next job start when rendering releases the GPU. A painting can encode while the model is being lit. Mesh packing and texture encoding continue while the next scene starts. The Windows options add two opportunities to use the CPU during a city bake.

1. While lighting the current model, build the next city's wide depth grid and motion mask. If there is still enough available memory, prepare its portrait in a separate temporary Blender file. On claim, verify the scene, shared code, design and output file stamps. Reopen the prepared portrait for its masks and five lighting frames. If the checks fail, build the affected camera in the usual way. A script, an old saved model or a previous release alone never qualifies.
2. Once the current terrain has been written, start the surface layout in another Blender process. With `--overlap`, it waits for the environment lighting to finish before starting its own GPU work. With `--stagger`, the two lighting passes may run together. Both must succeed before the model packer releases the GPU.

Checks use available physical memory **and** Windows commit headroom. Preparation and the new model schedule require at least 8 GiB of each, with 9 GiB for the extra portrait and a second check for 6 GiB before opening the mapping session. Concurrent lighting also needs 8 GiB of both and at least 7 GiB reported free by `nvidia-smi` on exactly one GPU. These checks take place at handoff and cannot reserve memory. Missing telemetry disables that optimization. The worker ignores the extra options on macOS and Linux. Metal continues to use unified memory and the existing preview and render locks.

For a single city, `python tools/pack_models.py --bake bern --overlap` or `--stagger` applies the model portion only. Bake the paintings first. For review, always use the same `--destination build/iteration/stage` on both packers. The quality, samples, camera extents and five lighting times are the same for all schedules. The portable queue exports the studio models as part of finishing. Continue with the [visual review](../../tools/studio/README.md) before publication.

## Workstation measurements, 1 January 2027

This run used Windows, a Ryzen 7 9800X3D, 32 GB RAM, an RTX 5070 Ti with 16 GB VRAM and Blender 5.2.1 LTS. The existing batch was already rendering. Each group below used **different consecutive cities** from that queue, without repeating any lighting work for the benchmark. The batch included visual checks and lossless mesh compression. A background studio export, geometry checks, Chrome previews and other work also used the workstation.

A completion here is one finished staged scene, including validation and compression, even if an artist needs to address a warning. Each city has two camera grids, five shared paintings, one model and its textures. The individual experiments used the same rendering functions as the queue. The original batch waited for both painting cameras to finish encoding before starting model lighting. The first row measures that batch alone. There was no Mac hardware in this trial.

| Schedule | Cities | Launches/h | Completions/h | Including final wait/h | Peak RAM / VRAM, GiB | Mean GPU | GPU below 20% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original batch | 4 | 14.53 | 14.67 | 12.47 | 27.99 / 6.78 | 30.7% | 63.9% |
| Early wide view and overlapping CPU layout | 4 | 17.30 | 17.41 | 14.63 | 24.24 / 6.12 | 30.2% | 64.4% |
| Also staggered lighting | 5 | 18.74 | 18.95 | 16.15 | 24.79 / 7.10 | 35.4% | 58.3% |
| Prepare both cameras, overlap painting encoding and CPU layout | 5 | 22.34 | 21.94 | 18.83 | 24.51 / 7.06 | 41.8% | 49.6% |
| Both cameras, encoding, layout and staggered lighting | 5 | 23.70 | 23.17 | 19.80 | 24.20 / 7.18 | 44.3% | 48.7% |

Launches use the interval through the next group's first start. Completions use the interval from the first completion to the last. The third rate counts all jobs from the first start through the final compression, including the tail. CPU, GPU, VRAM and available RAM are whole-machine samples at one-second intervals across that last window. Shorter peaks can be missed. Low utilization is a diagnostic signal and includes GPU setup, teardown and CPU work. The comparisons show actual cadence under load. Scene complexity and other programs prevent attributing the entire difference to scheduling.

The [per-city timings](throughput.csv) include actual camera reuse, layer count, concurrent lighting, low-utilization samples and a comparison with the painting. Start and finish times are in seconds relative to the first launch in each group. The stages from claim through compression sum to elapsed time apart from rounding. Overlap columns report work hidden within those stages. System samples for successive cities can overlap. Use the full group windows above for rates and averages.

| Average wall seconds per city | Geometry and masks | Five paintings | Wait for model start | Environment | Layout still waiting | Remaining surface lighting | Pack and match | Checks | Compress |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 9.6 | 48.6 | 48.7 | 71.1 | 38.0 | 29.2 | 133.1 | 9.2 | 25.1 |
| CPU layout | 21.0 | 45.1 | 46.4 | 62.5 | 5.4 | 25.3 | 122.9 | 8.2 | 25.6 |
| Staggered lighting | 16.8 | 45.5 | 43.2 | 76.1 | 0.0 | 7.4 | 133.0 | 8.6 | 26.9 |
| Both cameras and early encoding | 11.2 | 46.1 | 1.2 | 72.1 | 1.5 | 26.1 | 128.6 | 8.6 | 20.6 |
| All, including staggered lighting | 6.3 | 47.5 | 1.5 | 74.8 | 4.6 | 13.0 | 129.8 | 8.7 | 20.4 |

Stage boundaries are approximate. They use the process logs, output write times and status changes observed every two seconds. Geometry includes any wait for a batch slot. The environment, layout and lighting columns count only time that extends the sequence. Packing through compression often overlaps the next scene. Across the four original cities, all 194 one-second GPU samples between the last painting and model start were below 20%. That interval included the portrait encoder and any outstanding wide camera. Concurrent lighting overlapped for about 23 seconds per city in its five-city trial.

* The original cities were L’Hospitalet, Zielona Góra, Turku and Geneva.
* The layout trial used Gaia, Würzburg, Stara Zagora and Loures. Two reused prepared wide geometry. The first had no predecessor doing preparation and a changed source signature invalidated another camera.
* The lighting trial used Seixal, Albacete, Almería, Angers and Annecy. All five actually staggered. Annecy rebuilt its wide view normally when the optional preparation was unavailable.
* Bern, Cagliari, Elche, Santa Maria da Feira and Heidelberg reused both prepared views. The five-second batch scheduler still had to wait for a free CPU worker on some handoffs. Its longest continuous period below 20% GPU usage went from 64 seconds in the original group to 29 seconds here.
* Jyväskylä, Klaipėda, Kraków, Magdeburg and Marbella reused both views. Four overlapped lighting and the average across all five was 17.4 seconds of concurrent lighting. Kraków needed 82 seconds for surface layout, so the environment had finished by the time the second pass could start. The longest continuous period below 20% GPU use was 19 seconds.

For a busy Windows desktop, use `--overlap` first. Most of the measured improvement came from keeping CPU work off the GPU’s critical path. For this workstation with plenty of headroom, `--stagger` had the highest observed rate and is worth enabling on long city batches. The additional 1.23 completions per hour is small relative to variation between cities. Do not plan on that gain for every batch. Neither option starts a second full copy of the scene queue. The next cost to investigate is packing and matching, which now takes almost as long as the combined rendering steps.

## Checking the result

* For an isolated packing comparison, running the old and updated colour matcher on the **same** L’Hospitalet geometry and five lossless paintings took 74.72 and 51.68 seconds. Peak process memory dropped from 3,386 to 2,443 MiB. The texture lookup and all five full-resolution RGB outputs matched byte for byte before encoding. This is the matcher only.
* Loading Gaia, Würzburg and Seixal from saved portrait geometry took 4.6–5.7 seconds including the depth and mask pass. The 52,698-byte depth grids and 983,040-byte motion masks matched their originals exactly in all three cases.
* Independent CPU-only serial surface layout on the same saved models and terrain reproduced every byte in all nine arrays for Gaia (64,978 faces), Seixal (66,912), Bern (74,118), Jyväskylä (43,121), Kraków (83,050) and Klaipėda (32,910). A layout comparison does not test Cycles noise or compression.
* The two camera views of all five lighting times were compared against their own paintings. The per-city error is the mean of ten mean absolute RGB differences on the 0–255 scale after a sixfold area reduction, rounded to one decimal per view by the acceptance check. Group means in table order were 1.81, 1.60, 1.62, 1.53 and 1.56. No group needed a change to the render settings. The checks still found local defects, including a gap under the trim of Kraków’s church and a break near Klaipėda’s moat. Their layouts matched the serial runs. Check the edge tests, warnings and contact sheets separately. A low average error can hide a narrow hole, a missing cable or a reflection that changes with the camera.

## Rechecking after a change

Run `python -m unittest discover -s tools -p "test*.py"` and `blender -b --factory-startup --python-exit-code 1 -P tools/test_surface_charts.py`. The small subprocess tests exercise success, failure, synchronization, scarce memory, stale camera receipts and the unchanged Metal choice without starting the live worker. The Blender tests cover surface visibility and layout.

For another performance measurement, take consecutive scenes with similar layer counts and record the start, final painting, model start, surface-map completion, coverage and final completion. Compare the same end point for every schedule. Include the last job's CPU time. Read the queue logs in `build/queue/logs` and sample the whole machine separately if available. Compare full camera pairs and their decoded textures before accepting an optimization. Keep the output and traces under `build` and record the small summary here.
