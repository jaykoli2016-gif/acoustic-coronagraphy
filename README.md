# Acoustic Coronagraphy

**A Roman-inspired research concept for adaptive acoustic interference suppression and weak-signal detection on Earth.**

[Read the white paper](docs/white-paper.md)

## Overview

NASA's Nancy Grace Roman Space Telescope carries a Coronagraph Instrument that demonstrates high-contrast optical suppression in space. On December 7, 2026, NASA reported that the instrument suppressed more than 99.9999% of the light from Beta Carinae during a technology demonstration. The process used coronagraphic masks, deformable mirrors, wavefront sensing and iterative "dark-hole digging" to measure and correct residual starlight.

This project asks a different question: **can the engineering principles behind iterative wavefront measurement, correction and residual suppression inspire an Earth-based acoustic system?**

The proposed research has two complementary tracks:

1. **Receive-side acoustic processing:** use microphone arrays, beamforming, adaptive reference cancellation and constrained residual suppression to improve a recorded signal.
2. **Active acoustic field control:** measure sound pressure at selected locations and iteratively control secondary loudspeakers to reduce interference in a defined suppression zone while preserving a desired sound field in a separate target zone.

The second track is the closer functional analogy to Roman's active wavefront-control loop. A loudspeaker array is not an acoustic deformable mirror: it injects secondary pressure waves into a room, with frequency-dependent and spatially limited effects. The project does not claim a direct physical equivalence or a transfer of Roman's optical performance.

The underlying building blocks—beamforming, adaptive noise cancellation and active sound-field control—are established research areas. This project will test whether organizing and combining them around a coronagraph-inspired, iterative residual-control architecture offers measurable practical value.

## What this project is — and is not

**It is:** an exploratory framework, research hypothesis, and proposed experimental program for weak-signal recovery in complex acoustic environments.

**It is not:** a claim that a new physical effect has been discovered, that existing adaptive noise cancellation is new, or that a working real-time system has already been demonstrated. The component techniques have substantial prior literature. The proposed contribution is to investigate a coherent, coronagraph-inspired way of combining them, with explicit attention to preserving the wanted signal.

## Proposed processing concepts

```mermaid
flowchart TD
    subgraph Receive-side DSP
      A[Primary microphone array] --> B[Spatial filtering / beamforming]
      R[Reference microphone or source feed] --> C[Adaptive interference estimate]
      B --> D[Residual analysis and constrained suppression]
      C --> D
      D --> E[Target-preserving audio output]
    end
    subgraph Active acoustic field control
      M[Control microphone array] --> W[Acoustic field / residual estimator]
      W --> O[Iterative constrained controller]
      O --> S[Secondary loudspeaker array]
      S --> F[Room acoustic field]
      F --> M
      T[Target-field reference] --> O
    end
    E --> Q[Quality, latency and stability evaluation]
    F --> Q
```

The two tracks solve related but different problems. Receive-side DSP changes the captured signals; it does not change the physical sound field in the room. Active field control drives secondary loudspeakers and can create localized suppression zones, but its effects are spatially limited and may increase sound elsewhere. A reference channel must contain useful information about the interference and as little of the desired source as practicable.

## First simulation prototype

The repository now includes **Simulation 01 — Active Acoustic Field Suppression**:

- [Python simulation](simulations/active_acoustic_control.py)
- [Simulation notes and assumptions](simulations/README.md)

An initial 500 Hz idealized free-field run produced approximately **25.5 dB RMS interference reduction** at the defined suppression-zone control points. The secondary field at the target-preservation points was approximately **47.7 dB below** the desired-source field there. These are outputs of a simplified model, not measured room-acoustic results, and they do not establish broadband or venue-wide performance.

Run it from the repository root:

```bash
python -m pip install -r requirements.txt
python simulations/active_acoustic_control.py
```

The script generates a diagnostic figure under `results/`. The current model is single-frequency and assumes perfectly known free-field transfer functions.

## Research questions

1. Can a spatial suppression stage reduce a dominant source without unacceptable loss of the target?
2. Can an adaptive reference channel estimate and remove coherent residual leakage?
3. Does a second, constrained residual-suppression stage improve interference rejection compared with a single-stage baseline?
4. How do source movement, room reflections, reverberation, low-frequency wavelengths, and latency affect performance?
5. Which live-sound applications are practical, and which are better handled by conventional microphone technique, system design, or feedback control?

## Status

**Status:** Concept / preprint — Version 0.2

This repository documents the concept and its proposed validation. No experimental performance claims are made yet. Results, code, audio examples, and revisions will be added as they are produced.

## Repository structure

- `docs/white-paper.md` — Roman-inspired conceptual white paper and validation plan

## Author

**Jay Koli**  
Independent research project in audio engineering and signal processing.

## Citation

If referencing this project, please cite the repository URL and the version or commit you used. A formal citation format can be added after the work has a stable release.

## NASA Roman reference

- [NASA: Roman Successfully Masks Glare of Nearby Star Beta Carinae (December 7, 2026)](https://science.nasa.gov/missions/roman-space-telescope/nasas-roman-successfully-masks-glare-of-nearby-star-beta-carinae/)
- [NASA: Roman Coronagraph Systems](https://science.nasa.gov/mission/roman-space-telescope/coronagraph-systems/)
- [Caltech/IPAC Roman User Documentation: Key Technologies](https://roman-docs.ipac.caltech.edu/roman-instruments/roman-coronagraph-instrument/key-technologies)

## References and foundations

- Lyot, B. (1939). [A Study of the Solar Corona and Prominences without Eclipses](https://adsabs.harvard.edu/pdf/1939MNRAS..99..580L). *Monthly Notices of the Royal Astronomical Society*, 99, 580–594.
- Widrow, B. et al. (1975). [Adaptive Noise Cancelling: Principles and Applications](https://doi.org/10.1109/PROC.1975.10036). *Proceedings of the IEEE*, 63(12), 1692–1716.
- Nelson, P. A. & Elliott, S. J. (1992). [Active Noise Control: A Tutorial Review](https://globals.ieice.org/en_transactions/fundamentals/10.1587/e75-a_11_1541/_p). *IEICE Transactions on Fundamentals*, E75-A(11), 1541–1554.
- Chiariotti, P., Martarelli, M. & Castellini, P. (2019). [Acoustic beamforming for noise source localization — Reviews, methodology and applications](https://doi.org/10.1016/j.ymssp.2018.09.019). *Mechanical Systems and Signal Processing*, 120, 422–448.

---

*This is an evolving research project. The Roman-to-acoustics connection is a research analogy, not a demonstrated equivalent. Critical feedback, reproducible experiments, and references to relevant prior work are welcome.*
