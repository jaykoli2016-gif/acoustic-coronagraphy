# Simulation 01 — Active Acoustic Field Suppression

This first prototype explores a Roman-inspired **measure / model / correct** idea using a simplified acoustic field model.

## What it models

- One coherent desired point source.
- One coherent dominant interfering point source.
- Eight secondary loudspeaker sources.
- A rectangular suppression zone.
- A separate target-preservation zone.
- A single-frequency, steady-state complex pressure field.
- A regularized controller that selects secondary-source drive phasors.

The controller minimizes a weighted objective:

```text
J(u) = ||G_s u + p_i,s||²
     + alpha ||u||²
     + beta ||G_t u||²
```

where:

- `G_s` maps secondary-source drives to the suppression-zone microphones.
- `p_i,s` is the unwanted source field in that zone.
- `G_t` maps secondary-source drives to the target-preservation zone.
- `alpha` penalizes excessive secondary-source effort.
- `beta` discourages the secondary array from disturbing the target zone.

A complex conjugate-gradient solver iteratively finds the model-based drive solution. This numerical optimizer loop is not yet a physical closed-loop experiment: the current model assumes its transfer functions are known exactly. A later prototype must apply corrections, re-measure the acoustic field, update the model, and repeat.

## Run it

From the repository root:

```bash
python -m pip install -r requirements.txt
python simulations/active_acoustic_control.py
```

To test a different single frequency:

```bash
python simulations/active_acoustic_control.py --frequency 750
```

The script writes a diagnostic figure under `results/`.

## How to read the figure

1. **Uncontrolled interference field:** the dominant source without secondary control.
2. **Controlled interference field:** the same interferer plus the secondary-source field.
3. **Total field after control:** desired source, interferer, and secondary sources together.
4. **Optimizer convergence:** numerical objective reduction during the model-based solve.

The reported suppression-zone reduction is calculated from the RMS complex pressure at the control points. The target-zone metric compares secondary-source pressure with the desired-source pressure in the target-preservation zone. Neither metric is a room-wide or perceptual performance guarantee.

## Important assumptions and limitations

This is an educational proof-of-concept model, not a validated active-noise-control system.

- One frequency only; all sources are coherent steady-state phasors.
- Free-field propagation using an ideal monopole transfer term.
- A two-dimensional horizontal geometry with a simplified (e^{-jkr}/r) propagation model.
- Perfectly known source and secondary-source transfer functions.
- No room reflections, reverberation, scattering, air absorption, or room modes.
- No loudspeaker directivity, delay, excursion, power, thermal, or nonlinear limits.
- No microphone noise, calibration error, feedback-loop delay, or real-time implementation.
- Suppression is local to the defined control region; pressure can increase elsewhere.

The Roman Coronagraph Instrument uses optical masks, deformable mirrors, and wavefront sensing. A secondary loudspeaker array is not an acoustic deformable mirror. This simulation explores an analogous iterative control philosophy, not a direct hardware equivalence.

## Next experiments

1. Sweep frequency and plot the usable suppression bandwidth.
2. Add a room impulse response and reflected paths.
3. Add sensor noise and transfer-function mismatch.
4. Compare a one-point controller with a multi-point zone controller.
5. Implement repeated simulated measurements and controller updates.
6. Build a low-power physical test rig only after simulation stability and safety constraints are established.
