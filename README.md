# Acoustic Coronagraphy

**A research concept for suppressing dominant acoustic interference to reveal weaker sound sources.**

[Read the white paper](docs/white-paper.md)

## Overview

In astronomy, a coronagraph suppresses the overwhelming light of a bright object so that faint nearby structures can be observed. This project explores whether the same *design principle* can guide a multi-stage audio-processing system: reduce a dominant acoustic source and its residual leakage while preserving a weaker signal of interest.

The proposed approach combines established ideas from:

- Microphone-array beamforming and spatial nulling
- Adaptive interference estimation and reference-signal cancellation
- Residual-field analysis and secondary suppression
- Target-preserving constraints and signal-quality monitoring

The goal is not to transfer an optical device directly into sound engineering. It is to develop and test an acoustic signal-processing architecture inspired by the problem coronagraphy solves.

## What this project is — and is not

**It is:** an exploratory framework, research hypothesis, and proposed experimental program for weak-signal recovery in complex acoustic environments.

**It is not:** a claim that a new physical effect has been discovered, that existing adaptive noise cancellation is new, or that a working real-time system has already been demonstrated. The component techniques have substantial prior literature. The proposed contribution is to investigate a coherent, coronagraph-inspired way of combining them, with explicit attention to preserving the wanted signal.

## Proposed processing concept

```mermaid
flowchart LR
    P[Primary microphone or array] --> S[Spatial suppression / beamforming]
    R[Reference microphone or source feed] --> A[Adaptive interference estimate]
    S --> X[Residual analysis and subtraction]
    A --> X
    X --> L[Secondary residual suppression]
    L --> T[Target-preserving output]
    T --> M[Quality, latency and stability monitoring]
```

The actual signal path will depend on the use case. A reference channel must contain useful information about the interference and should contain as little of the desired source as possible.

## Research questions

1. Can a spatial suppression stage reduce a dominant source without unacceptable loss of the target?
2. Can an adaptive reference channel estimate and remove coherent residual leakage?
3. Does a second, constrained residual-suppression stage improve interference rejection compared with a single-stage baseline?
4. How do source movement, room reflections, reverberation, low-frequency wavelengths, and latency affect performance?
5. Which live-sound applications are practical, and which are better handled by conventional microphone technique, system design, or feedback control?

## Status

<badge>Concept / preprint — Version 0.1</badge>

This repository documents the concept and its proposed validation. No experimental performance claims are made yet. Results, code, audio examples, and revisions will be added as they are produced.

## Repository structure

- `docs/white-paper.md` — full conceptual white paper and validation plan

## Author

**Jay Koli**  
Independent research project in audio engineering and signal processing.

## Citation

If referencing this project, please cite the repository URL and the version or commit you used. A formal citation format can be added after the work has a stable release.

## References and foundations

- Lyot, B. (1939). [A Study of the Solar Corona and Prominences without Eclipses](https://adsabs.harvard.edu/pdf/1939MNRAS..99..580L). *Monthly Notices of the Royal Astronomical Society*, 99, 580–594.
- Widrow, B. et al. (1975). [Adaptive Noise Cancelling: Principles and Applications](https://doi.org/10.1109/PROC.1975.10036). *Proceedings of the IEEE*, 63(12), 1692–1716.
- Nelson, P. A. & Elliott, S. J. (1992). [Active Noise Control: A Tutorial Review](https://globals.ieice.org/en_transactions/fundamentals/10.1587/e75-a_11_1541/_p). *IEICE Transactions on Fundamentals*, E75-A(11), 1541–1554.
- Chiariotti, P., Martarelli, M. & Castellini, P. (2019). [Acoustic beamforming for noise source localization — Reviews, methodology and applications](https://doi.org/10.1016/j.ymssp.2018.09.019). *Mechanical Systems and Signal Processing*, 120, 422–448.

---

*This is an evolving research project. Critical feedback, reproducible experiments, and references to relevant prior work are welcome.*
