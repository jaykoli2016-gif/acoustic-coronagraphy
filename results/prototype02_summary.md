# Prototype 02 — Preliminary Simulation Results

**Project:** Acoustic Coronagraphy  
**Version:** 0.2 simulation prototype  
**Test date:** December 7, 2026  
**Status:** Numerical simulation only; no physical measurements.

## Model

- Rectangular room: 8 m × 6 m × 3.5 m.
- Image-source reflection order: 2 per axis.
- Scalar pressure-reflection coefficient: 0.78.
- Secondary array: 48 idealized monopoles in an 8 × 6 planar grid.
- One desired source, one static interferer, and one moving interferer.
- Separate suppression and target-preservation zones.
- Controller: iterative residual-measurement updates using a fixed, slightly mismatched transfer estimate.
- Frequency sweep: 28 logarithmically spaced points from 100 Hz to 8 kHz.
- Moving-source test: nine positions at 500 Hz.

## Results

| Test | Result |
|---|---:|
| Median suppression-zone reduction, 100–600 Hz | 17.01 dB |
| Best suppression-zone reduction | 21.43 dB at 163 Hz |
| Median secondary-field / desired-source level in target zone, 100–600 Hz | −20.02 dB |
| Median suppression-zone reduction, full 100 Hz–8 kHz sweep | 1.75 dB |
| Median secondary-field / desired-source level across the full sweep | −7.60 dB |
| Median reduction across nine moving-source snapshots at 500 Hz | 13.86 dB |
| Median secondary-field / desired-source level during moving-source test | −20.07 dB |

## Interpretation

The current simulated geometry provides useful interference reduction in a limited lower-frequency band. Performance deteriorates above approximately 700 Hz and is poor or negative at many higher-frequency test points. The current 48-element array and controller are therefore not broadband solutions.

The moving-source test maintains a median simulated reduction of 13.86 dB across nine source positions at 500 Hz. The controller uses the measured residual at each iteration, but its transfer-path estimate is fixed during each test.

The target-zone metric compares the RMS secondary-control field with the RMS desired-source field. It does not fully characterize perceptual target distortion.

## Important limitations

The model is an idealized image-source simulation. It does not include measured room impulse responses, frequency-dependent wall absorption, diffuse reverberation, loudspeaker directivity, physical actuator limits, nonlinearities, real-time latency, or hardware stability. The controller is also given an interference-only reference that a real system would need to obtain through reference sensors, known source feeds, or a reliable estimator.

These results are not evidence of real-world performance and should not be described as a validated acoustic breakthrough. They define the next engineering questions: array geometry, spatial sampling, reference-signal quality, model robustness, and experimental validation.
