# Prototype 03 — Broadband Acoustic Wavefront Intelligence

**Project:** Acoustic Coronagraphy  
**Prototype:** 03  
**Status:** Reproducible numerical simulation; no physical acoustic measurements  
**Frequency range:** 125 Hz–2 kHz  
**Secondary array:** 12 selected sources from 35 candidate locations

## What was added

1. **Array placement optimization:** a multi-frequency greedy diversity search followed by direct best-improvement swaps. The direct objective evaluates actual constrained-control performance at six design frequencies and penalizes target-zone control leakage above −12 dB.
2. **Frequency-dependent control:** a separate complex control solution is calculated at each frequency bin. The target-zone penalty increases with frequency.
3. **Online transfer-path identification:** exponentially weighted least squares (EWLS) updates a complex secondary-source-to-microphone transfer estimate at every probe snapshot.
4. **Plant-drift test:** after half the identification snapshots, simulated secondary-channel gains drift by 3% RMS and phases by 2° RMS. EWLS continues adapting.
5. **Baseline comparison:** conventional suppression-only ANC (target penalty = 0) is compared with target-preserving constrained control on the same optimized array. A uniform 12-source layout is also evaluated.

## Numerical results

The table reports medians over the frequency bins falling within each band.

| Metric | Result |
|---|---:|
| Target-preserving interference reduction, 125–500 Hz | 17.84 dB |
| Conventional ANC interference reduction, 125–500 Hz | 20.45 dB |
| Target-preserving control field / desired field, 125–500 Hz | −17.51 dB |
| Conventional ANC control field / desired field, 125–500 Hz | −0.02 dB |
| Target-preserving interference reduction, 500 Hz–1 kHz | 1.97 dB |
| Target-preserving interference reduction, 1–2 kHz | −0.44 dB |
| Target-preserving reduction, 125 Hz–2 kHz | 6.35 dB |
| Conventional ANC reduction, 125 Hz–2 kHz | 6.09 dB |
| Target-preserving control field / desired field, 125 Hz–2 kHz | −8.77 dB |
| Conventional ANC control field / desired field, 125 Hz–2 kHz | +2.00 dB |
| Median transfer estimate error before simulated drift | 0.0365% |
| Median transfer estimate error after EWLS tracks simulated drift | 0.6207% |
| Target-preserving reduction, optimized layout, 125 Hz–2 kHz | 6.35 dB |
| Target-preserving reduction, uniform layout, 125 Hz–2 kHz | 6.12 dB |

Negative suppression reduction means the residual interference was slightly higher than the uncontrolled reference in that band. In this run, the target-preserving controller does not provide useful suppression across 1–2 kHz.

## Interpretation

The main trade-off is visible in the low-frequency band. Conventional ANC produces 20.45 dB median interference reduction, while the target-preserving controller produces 17.84 dB. However, the secondary control field falls from approximately the same level as the desired field (−0.02 dB relative) to 17.51 dB below it in the target zone. The controller gives up about 2.6 dB of suppression to substantially reduce control-field leakage into the protected zone.

Across the full 125 Hz–2 kHz range, the target-preserving controller's median suppression is 6.35 dB, compared with 6.09 dB for conventional ANC. Its median target-zone control contribution is 10.77 dB lower.

The direct geometry search improves the full-band median by only 0.23 dB relative to the tested uniform layout. This is a modest gain, not evidence that the placement optimizer has found a generally superior array. It improves the low-band result more clearly, but the array geometry remains inadequate at higher frequencies.

EWLS reduces the median transfer-estimation error from 0.0365% before the simulated channel change to 0.6207% after tracking a 3% gain / 2° phase drift. The remaining error is small in this idealized probe-and-noise model, but it does not establish performance with real microphones, loudspeakers, room changes, or limited calibration time.

## Important interpretation and limitations

- “Broadband” here means multiple independently solved frequency bins. This prototype does **not** yet synthesize a causal time-domain MIMO FIR controller or demonstrate real-time audio processing.
- The frequency-domain model assumes access to the interference-only reference field. A practical system needs reference microphones, source feeds, or a robust interference estimator.
- The room uses a finite image-source model with one scalar reflection coefficient. It is not a measured room impulse response or a complete reverberation model.
- Sources and receivers are idealized point monopoles and microphones.
- No loudspeaker directivity, power/excursion limits, nonlinearities, amplifier response, latency, acoustic feedback stability, or safety limits are modeled.
- The EWLS probe signals and simulated plant drift are idealized. The model does not yet estimate a full time-varying room response under real program material.
- The control zone is spatially local. Pressure may increase elsewhere.
- All values are simulated, not physical measurements, and must not be presented as validated venue performance.

## Reproduce

From the repository root:

```bash
python -m pip install -r requirements.txt
python simulations/prototype03_broadband_intelligence.py
```

Outputs:

- `results/prototype03_optimized_array.csv`
- `results/prototype03_uniform_array.csv`
- `results/prototype03_array_selection.csv`
- `results/prototype03_broadband_benchmark.png`

The run uses fixed random seeds for reproducibility. The optimized and uniform array benchmarks use paired random seeds for the simulated noise and channel-drift sequences.

## Next engineering steps

1. Implement a causal multichannel FIR controller, such as a constrained filtered-x LMS / frequency-domain adaptive filter.
2. Replace the idealized image-source transfer functions with measured room impulse responses.
3. Model reference-sensor contamination and desired-signal leakage.
4. Add loudspeaker directivity, actuator limits, latency, and stability monitoring.
5. Test denser and non-planar arrays for higher-frequency control.
6. Validate against conventional ANC and sound-field-control baselines in a physical low-power rig.
