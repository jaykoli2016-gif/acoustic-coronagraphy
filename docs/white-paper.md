# Acoustic Coronagraphy
## A Roman-Inspired Framework for Adaptive Acoustic Wavefront Control and Weak-Signal Recovery

**Author:** Jay Koli  
**Project:** Independent research in audio engineering and signal processing  
**Version:** 0.4 — Broadband control and online-identification simulation update / concept preprint  
**Date:** December 2026  
**Status:** Exploratory; not peer reviewed

---

## Abstract

Astronomical coronagraphy addresses a high-dynamic-range observation problem: a very bright source can overwhelm much weaker nearby structure. NASA's Nancy Grace Roman Space Telescope carries a Coronagraph Instrument that demonstrates active optical suppression in space. In a December 7, 2026 update, NASA reported that the instrument suppressed more than 99.9999% of the light from Beta Carinae during a technology demonstration. The reported process uses coronagraphic masks, deformable mirrors, wavefront sensing and iterative "dark-hole digging" to measure and correct residual starlight.

This paper investigates whether the engineering principles behind that iterative measurement-and-correction loop can inspire an Earth-based acoustic system. The proposed concept, **acoustic coronagraphy**, has two complementary research tracks. The first is receive-side signal processing: microphone-array beamforming, adaptive reference cancellation and constrained residual suppression. The second—and the closer functional analogue to active optical wavefront control—is active acoustic field control: microphones measure residual sound pressure, a controller estimates the acoustic transfer paths, and a secondary loudspeaker array is iteratively adjusted to reduce unwanted pressure in a defined suppression zone while preserving a desired sound field in a separate target zone.

The analogy is conceptual, not a claim that a loudspeaker array is an acoustic deformable mirror or that optical performance can be transferred to sound. Acoustic propagation in rooms is frequency-dependent, reverberant and spatially constrained. Beamforming, adaptive noise cancellation and active sound-field control are established fields; the research question is whether a coordinated, target-preserving, iterative residual-control architecture offers measurable benefits over established baselines.

This paper defines the Roman-inspired engineering connection, proposes receive-side and active-field architectures, establishes mathematical models and limitations, and reports preliminary numerical simulations with a conventional suppression-only baseline. These simulation outputs are not physical acoustic measurements and do not establish real-room performance.

**Keywords:** acoustic wavefront control, acoustic coronagraphy, Roman Space Telescope, active sound-field control, beamforming, adaptive filtering, interference suppression, weak-signal detection, microphone arrays, secondary-source arrays.
---

## 1. Introduction

Audio systems often operate in environments where a wanted source is much quieter than one or more competing sources. Examples include a quiet speaker near a loud PA system, a close microphone receiving strong stage wash, a broadcast microphone in a noisy venue, or a measurement microphone attempting to observe a weak acoustic event while a known sound source dominates the room.

Conventional tools address parts of this problem. Directional microphones and microphone placement improve acoustic isolation. Equalization and filtering reduce energy in selected frequency regions. Beamforming uses multiple sensors to shape spatial sensitivity. Adaptive noise cancellation estimates interference from a correlated reference signal and subtracts that estimate from a primary signal. Source-separation algorithms attempt to distinguish overlapping sources.

The proposed research starts with a different organizing question:

**Can an audio system be designed specifically to suppress a dominant acoustic source and the residual energy associated with it, so that a weaker nearby source becomes more observable without being substantially damaged?**

This resembles the high-contrast imaging problem addressed by astronomical coronagraphy. The analogy is useful because it emphasizes that suppressing the main source is only part of the task. Residual energy, leakage, scattering, and unwanted side responses can continue to obscure the faint signal even after the strongest component has been reduced.

The project therefore investigates a staged architecture rather than a single filter.

A timely engineering reference is NASA's Nancy Grace Roman Space Telescope. On December 7, 2026, NASA reported a coronagraph technology demonstration in which the instrument suppressed more than 99.9999% of the light from Beta Carinae. NASA describes the procedure as iterative "dark-hole digging": the team measures residual starlight, determines corrections, and repeats the process. The Roman instrument combines optical masks, two deformable mirrors, wavefront sensing and control. This paper uses that architecture as inspiration for a terrestrial acoustic research program, while keeping the differences between optical and acoustic physics explicit.

## 2. The coronagraph analogy

### 2.1 Optical principle

Bernard Lyot developed the classical coronagraph to observe the solar corona without waiting for a natural solar eclipse. An occulting element blocks the bright solar disk in the instrument's image plane. Additional optical filtering, including the Lyot stop, reduces unwanted diffracted and scattered light that would otherwise obscure the much fainter corona.

Modern high-contrast coronagraphy applies related principles to the challenge of detecting faint structures close to bright stars. The essential design idea is not simply to lower the overall image brightness. It is to suppress the dominant source while controlling the residual light that leaks into the region where the faint signal is expected.

### 2.2 Acoustic interpretation

An acoustic system cannot simply place an optical-style mask in a sound field and expect the same result. Sound is a pressure wave in a medium. Its propagation depends on frequency, wavelength, source geometry, room boundaries, reflections, and the position and characteristics of the microphones.

The analogy can instead be mapped to signal-processing functions:

| Coronagraph concept | Possible acoustic analogue |
|---|---|
| Bright central source | Dominant sound source or interference field |
| Occulting mask | Primary spatial null, directional rejection, or reference-based cancellation |
| Diffracted / scattered residual light | Reflections, reverberation, sidelobes, and imperfect cancellation residuals |
| Lyot stop | A second constrained spatial or signal-domain suppression stage |
| Faint companion / corona | Weak desired source or acoustic event |
| High-contrast image | Output in which the target is more detectable relative to interference |

These are functional analogies, not one-to-one physical equivalents. In particular, an acoustic secondary stage must be designed around the room's transfer functions and the target's spatial and spectral characteristics.

### 2.3 Working definition

For this project, **acoustic coronagraphy** is a proposed signal-processing framework that:

1. Identifies a dominant acoustic interferer and the weaker signal of interest.
2. Reduces the dominant source using spatial, reference-based, or model-based processing.
3. Estimates and suppresses residual interference that remains after the first stage.
4. Constrains processing so that the desired signal is preserved as much as possible.
5. Measures suppression, target distortion, latency, and stability rather than optimizing interference reduction alone.

The name describes the design objective. It does not imply a new acoustic law or a replacement for established beamforming and noise-control methods.

### 2.4 NASA's Roman Coronagraph Instrument as a contemporary engineering reference

The Roman Coronagraph Instrument is a technology demonstration carried aboard NASA's Nancy Grace Roman Space Telescope. It is designed to demonstrate technologies for suppressing a bright host star so that much fainter nearby planets and circumstellar structures can eventually be observed directly.

In its December 7, 2026 report, NASA described a demonstration using Beta Carinae. The team selected this bright star as a suitable test target and reported suppressing more than 99.9999% of its light. NASA describes the procedure as "dark-hole digging": an iterative process in which the instrument's residual starlight is measured, corrections are calculated, and the process is repeated. The team reported carrying out dozens of hour-long iterations. The instrument uses coronagraphic masks and two deformable mirrors with thousands of actuators, guided by wavefront sensing and control. NASA also notes that calculations are processed on the ground between iterations because of their computational complexity.

This is an important modern example of a closed-loop, high-contrast control system. Its significance for this project is the engineering sequence:

1. Measure the residual field rather than relying only on the initial model.
2. Estimate the error that is still limiting the desired observation.
3. Calculate a constrained correction.
4. Apply the correction through controllable actuators.
5. Measure again and repeat.
6. Evaluate the final result against a defined contrast and noise requirement.

Roman's result is an optical technology demonstration. It does not demonstrate acoustic suppression, and the Beta Carinae observation is not a detection of an exoplanet. The Roman system's optical masks, deformable mirrors, detectors and wavefront-control algorithms cannot simply be transplanted into a room.

### 2.5 Translating the engineering principle—not the optical hardware

A possible acoustic translation is:

| Roman coronagraph system | Research analogue in an acoustic environment | Important distinction |
|---|---|---|
| Optical masks | Directional sensing, spatial filtering or signal-domain rejection | A digital filter is not a physical optical mask |
| Deformable mirrors and actuators | Secondary loudspeaker array and its control channels | Loudspeakers inject pressure waves; they do not reshape a mirror or directly correct an optical wavefront |
| Wavefront sensing | Calibrated microphone array measuring complex acoustic pressure | Microphones sample a room-dependent pressure field |
| Residual starlight measurement | Residual acoustic pressure and interference measurement | Room reflections and diffuse sound complicate attribution |
| Iterative "dark-hole digging" | Repeated measurement and optimization of a localized acoustic suppression zone | Acoustic control is frequency-dependent and spatially local |
| High-contrast imaging detector | Measurement microphones and audio analysis | Audio success must include target preservation, artifacts and latency |

The closest physical research analogue is **active acoustic field control**, where a secondary-source array is adjusted in a feedback loop using microphone measurements. A separate receive-side DSP track can apply the same iterative philosophy to recorded signals, but it changes the captured signal rather than the physical sound field.

The phrase *acoustic dark zone* may be used for a defined region where unwanted acoustic pressure is reduced. It should not be understood as silence throughout a venue. A localized reduction can coexist with increased sound pressure elsewhere, and a useful design must specify both suppression and target-preservation regions.

## 3. Design principles

### 3.1 Suppress the dominant source selectively

A useful system should reduce the interferer in the target's observation channel, not indiscriminately reduce all sound. Spatial information can help when the target and interferer arrive from different directions. A microphone array may be configured to maintain sensitivity toward the target while reducing sensitivity toward the interferer.

### 3.2 Model residual interference

A first-stage null or filter will rarely remove every component of a real acoustic source. Reflections, reverberation, sensor mismatch, movement, and changing propagation paths can leave residual energy. A second stage should work on this residual, using an appropriate reference or spatial model.

### 3.3 Preserve the target

Interference rejection is not a sufficient success criterion. A system that removes the target along with the interferer has failed. Target preservation must be measured explicitly, and the processing should be constrained or bypassed when confidence in the interference estimate is low.

### 3.4 Adapt carefully

An adaptive system may follow changing acoustic paths, but it can also converge toward an incorrect solution. If the reference channel contains the desired source, the algorithm may cancel part of the target. Adaptation should therefore be monitored, limited, and capable of freezing or reverting to a safer state.

### 3.5 Treat the room as part of the system

A live venue is not a free field. Reflections, reverberation, audience movement, loudspeaker coverage, stage geometry, and changing microphone positions all affect the signal. A practical design must be tested in representative rooms rather than only with idealized signals.

## 4. Proposed signal model

Consider a primary microphone signal:

```text
x_p[n] = s[n] + d[n] + v[n]
```

where:

- x_p[n] is the primary microphone signal.
- s[n] is the desired weak source.
- d[n] is the dominant interferer.
- v[n] represents other noise, diffuse sound, and unmodelled components.

A set of reference channels is represented by:

```text
r[n] = [r_1[n], r_2[n], ..., r_M[n]]^T
```

The reference channels should capture information correlated with the dominant interference. Ideally, they contain little of the desired signal.

An adaptive filter estimates the interference in the primary channel:

```text
d_hat[n] = w^H[n] r[n]
```

The first residual is:

```text
e[n] = x_p[n] - d_hat[n]
```

Here, w[n] is the adaptive filter coefficient vector and H denotes conjugate transpose. In a real implementation, the filter may operate in the time domain, frequency domain, or subband domain.

A basic complex LMS-style update can be written as:

```text
w[n+1] = w[n] + mu * r[n] * conj(e[n])
```

The exact update, step size, normalization, leakage, and stability controls would depend on the selected implementation. This equation is included to illustrate the adaptive-reference stage; it is not a complete implementation specification.

The residual e[n] is not automatically a clean target. It can still contain reverberant interference, uncorrelated noise, target distortion, and artifacts. The proposed second stage operates on this residual:

```text
y[n] = G_residual(e[n], spatial_data, reference_data)
```

where G_residual is a constrained residual-suppression process. Its design is an open research question.

## 5. Proposed processing architecture

The project separates two related architectures. They may eventually be combined, but they should first be developed and evaluated independently because they act on different parts of the electroacoustic system.

### 5.1 Receive-side acoustic coronagraphy

The receive-side track operates on microphone signals. It may combine spatial filtering, reference-based adaptive cancellation, residual analysis and target-preserving suppression. It can improve the signal delivered by a microphone system, but it does not physically cancel sound in the room or create a quiet zone for a listener.

This track is likely to be the most accessible first software prototype because it can begin with recorded multichannel audio and simulated room responses.

### 5.2 Active acoustic wavefront-inspired control

The active-field track is the closer functional analogue to Roman's iterative wavefront-control loop. A microphone array measures sound pressure at a set of control points. A controller uses a calibrated or continuously estimated acoustic transfer matrix to determine how secondary loudspeakers should be driven. The loudspeakers generate secondary pressure waves that alter the combined field.

At a given frequency, a simplified model is:

```text
p(f) = p_0(f) + G(f) u(f)
```

where:

- p(f) is the measured complex pressure vector after control.
- p_0(f) is the baseline pressure field without secondary control.
- G(f) is the acoustic transfer matrix from secondary loudspeakers to measurement microphones.
- u(f) is the vector of secondary-loudspeaker drive signals.

The baseline field p_0 may contain both the desired source and the unwanted interference. A research controller should not simply minimize pressure everywhere. Instead, it should define a **suppression zone** and a **target-preservation zone**.

One conceptual optimization is:

```text
u*(f) = argmin_u || W_s(f) [p_0(f) + G(f)u] ||^2
        + lambda ||u||^2

subject to:

|| W_t(f) [p_0(f) + G(f)u - p_target(f)] ||^2 <= epsilon
```

where:

- W_s selects or weights measurement points in the suppression zone.
- W_t selects or weights points in the target-preservation zone.
- p_target is the desired pressure field to preserve in that zone.
- lambda regularizes control effort.
- epsilon sets an allowed target-field deviation.

This is a simplified frequency-domain research model, not a finished controller. A practical implementation would need to account for actuator limits, sensor noise, model mismatch, causality, latency, stability, and the frequency-dependent behavior of the room.

### 5.3 Iterative residual-control loop

A Roman-inspired acoustic control experiment could follow this loop:

1. **Measure:** capture the baseline and current residual pressure field with a calibrated microphone array.
2. **Estimate:** identify the acoustic transfer paths from each secondary loudspeaker to each measurement point.
3. **Define constraints:** specify where interference should be reduced and where a desired sound field must be preserved.
4. **Calculate:** solve for a bounded update to the secondary-loudspeaker drive signals.
5. **Apply:** reproduce the updated control signals through the secondary-source array.
6. **Re-measure:** capture the resulting pressure field and compare it with the model.
7. **Iterate safely:** update the model and control signals only while stability, target preservation and actuator limits remain satisfied.

This is analogous to the *process* of iterative dark-hole digging, not a literal acoustic version of Roman's optical algorithm. The number of iterations, update rate and control strategy must be determined experimentally. Roman's hour-long optical iterations should not be interpreted as a required or appropriate audio update rate.

### 5.4 Hybrid architecture

A future hybrid system could use active field control to reduce interference in a physical region and receive-side DSP to improve a particular microphone channel. The two loops would need to be coordinated: a secondary loudspeaker may reduce pressure at one microphone while increasing it at another, and an adaptive microphone processor could otherwise misinterpret the controlled field as a changing source. Hybrid development should therefore follow, not precede, separate validation of each track.

### Stage 1 — Acoustic observation and calibration

Capture the primary signal and any available reference channels. For an array-based system, measure or estimate microphone positions, channel gains, phase consistency, and timing alignment. Calibration errors can compromise spatial nulls and cancellation.

Possible inputs include:

- A primary microphone or microphone array.
- One or more reference microphones positioned to observe the interferer.
- A direct digital reference, such as a known playback or PA feed.
- Optional system metadata, including source direction, room impulse responses, and array geometry.

A direct digital feed may be a particularly useful reference when the dominant source is generated by a known playback or reinforcement system. It still requires modelling the acoustic path from loudspeaker to microphone.

### Stage 2 — Primary suppression

The first stage attempts to reduce the dominant source.

Candidate methods include:

- Delay-and-sum beamforming.
- Minimum-variance distortionless response (MVDR) beamforming.
- Linearly constrained minimum-variance (LCMV) beamforming.
- Fixed or adaptive spatial nulling.
- Reference-based adaptive interference cancellation.

The method should be selected according to the number and placement of sensors, the target/interferer geometry, available references, and latency constraints.

### Stage 3 — Residual analysis

Estimate what remains after primary suppression. The residual may include:

- Reflected copies of the dominant source.
- Reverberant energy.
- Beamformer sidelobes.
- Incomplete adaptive cancellation.
- Diffuse noise and unrelated sources.
- Desired-signal components that must not be removed.

This stage should distinguish between residual energy that is correlated with the dominant source and energy that cannot safely be attributed to it.

### Stage 4 — Secondary suppression

Apply a second constrained filter or spatial operation to the residual. Candidate approaches include a second spatial weighting stage, a multichannel adaptive filter, a time-frequency suppression mask, or a combination of these.

The secondary stage should not simply maximize attenuation. It should optimize a trade-off between interference reduction and target preservation. A confidence measure can limit processing when the residual model is unreliable.

### Stage 5 — Target-preservation and safety control

A practical implementation should monitor:

- Target-direction gain or target-reference correlation.
- Residual interference level.
- Target distortion or loss.
- Adaptive-filter convergence and coefficient growth.
- Processing latency.
- Clipping, overload, and unstable behavior.

When the system cannot distinguish target from interference with sufficient confidence, it should reduce the amount of suppression, freeze adaptation, or bypass the relevant stage.

### Stage 6 — Output and measurement

The output should be accompanied by diagnostic information. A useful research prototype should expose both the processed signal and the measurements needed to determine whether it is actually better than a conventional baseline.

## 6. Mathematical objectives and performance measures

A simplified interference-suppression measure is:

```text
Suppression_dB = 10 * log10(P_interference_before / P_interference_after)
```

where the interference power is measured under a controlled test in which the target and interferer can be evaluated separately.

Target preservation can be expressed as:

```text
Target_change_dB = 10 * log10(P_target_after / P_target_before)
```

A value near 0 dB indicates that target power has been preserved, although power alone does not describe waveform distortion or perceptual quality.

The broader objective is therefore multi-dimensional:

- Reduce interference power.
- Preserve target level and waveform.
- Maintain speech intelligibility or musical fidelity.
- Avoid objectionable artifacts.
- Keep latency within the intended application budget.
- Remain stable as sources and acoustic paths change.

For array processing, one possible constrained optimization is to minimize output interference-plus-noise power while maintaining a specified response toward the target. In an MVDR formulation, the beamformer weights are selected to minimize output power subject to a distortionless target-direction constraint. LCMV extends this idea to multiple linear constraints, including spatial nulls.

These established formulations provide possible building blocks. The research question is how to combine them with reference-based residual estimation and a second suppression stage without making the complete system fragile or overly complex.

## 7. Potential applications in audio engineering

### 7.1 Live sound reinforcement

A possible application is reducing dominant stage or PA spill in a microphone channel while preserving the intended source. A microphone array or auxiliary reference could help characterize the interfering field, while adaptive processing estimates correlated leakage.

This is challenging in practice. Stage sources may move, the room is reverberant, and the desired performer and interferers may occupy overlapping directions and frequencies. A close microphone, careful placement, polar-pattern selection, stage-volume control, and appropriate system design may remain more effective and reliable than complex processing.

### 7.2 Monitor and stage environments

In monitor-world scenarios, a weak source may be masked by loud wedges, side fills, backline, or nearby performers. A coronagraph-inspired system could be investigated as an assistive analysis or recording tool. It should not be assumed to replace good stage layout, directional microphones, monitor-system optimization, or appropriate gain structure.

### 7.3 Recording and broadcast

In controlled recording or broadcast environments, reference signals may be easier to obtain. A known playback feed, guide track, or auxiliary microphone could help estimate interference that leaks into a primary microphone. This may be a more tractable first application than a fully dynamic live stage.

### 7.4 Acoustic measurement and monitoring

A measurement system may need to detect a weak event in the presence of a known loud source. Reference-based cancellation and spatial filtering could help reveal the event, provided the desired signal is not correlated with the reference in a way that causes it to be removed.

### 7.5 Environmental and machine acoustics

The framework may also be relevant to monitoring weak mechanical or environmental sounds near a dominant, repeatable noise source. The suitability depends on whether the interfering source can be measured or modelled reliably.

## 8. What acoustic coronagraphy does not solve

The proposed framework has important physical and algorithmic limits.

### 8.1 Sources with overlapping spatial signatures

If the target and interferer arrive from effectively the same direction and have similar spatial characteristics, a microphone array may not be able to separate them reliably. Additional information, such as a clean reference, temporal structure, or source-specific model, may be required.

### 8.2 Reference contamination

If the reference channel contains the desired source, adaptive cancellation can remove part of that source. Reference placement and target-leakage monitoring are essential.

### 8.3 Reverberation and multipath

A dominant source can reach the microphone through many reflected paths. A simple spatial null may suppress the direct arrival while leaving reflected energy. Adaptive filters can model some correlated paths, but performance depends on filter length, channel stability, sensor geometry, and available reference information.

### 8.4 Low-frequency limitations

At low frequencies, wavelengths are long relative to typical microphone-array dimensions. Spatial separation becomes more difficult unless the array aperture is sufficiently large or other information is available.

### 8.5 Source movement and changing paths

A moving performer, microphone, loudspeaker, or audience changes the acoustic transfer paths. Adaptation may lag behind these changes or become unstable. Tracking and conservative adaptation may be necessary.

### 8.6 Latency and artifacts

Long adaptive filters, frequency-domain processing, and multi-stage algorithms can introduce latency. Time-varying suppression can also create musical noise, transient smearing, or unnatural timbre. These effects must be measured and listened to, not inferred from attenuation numbers alone.

### 8.7 Spatial locality and spillover in active field control

Active acoustic cancellation is generally effective only over a defined region and frequency range. A pressure minimum at one microphone does not imply a quiet area throughout a room. Spatial gradients, reflections, source movement and the finite number of secondary sources can produce substantial spillover outside the controlled zone. A controller must map both the suppression zone and surrounding areas, and must avoid creating unacceptable increases elsewhere.

### 8.8 Control effort, stability and safety

Secondary loudspeakers have finite excursion, power and thermal limits. A controller that attempts to compensate for a poorly conditioned or inaccurate acoustic model may demand excessive output or become unstable. Regularization, output limiting, model-confidence checks, conservative adaptation and a reliable bypass are essential. Active control must not compromise safe sound levels or the normal operation of the venue.

### 8.9 Feedback is a different problem

Acoustic feedback is a closed-loop stability problem involving the microphone, signal chain, loudspeaker, room, and return path. The proposed framework may help observe or characterize dominant resonant energy, but it is not a substitute for feedback control, system tuning, microphone placement, gain management, or stable electroacoustic design.

## 9. Experimental validation plan

The concept should be evaluated against established baselines before claims of practical benefit are made.

### 9.1 Experiment A — Receive-side DSP

Begin with offline multichannel audio processing. Use recorded or simulated signals with separately available target and interference stems. This allows the target and interferer to be measured independently.

Compare:

1. Unprocessed primary microphone signal.
2. Conventional fixed filtering.
3. Single-stage beamforming.
4. Single-stage adaptive reference cancellation.
5. A proposed two-stage, target-constrained residual-suppression architecture.

The exact algorithms and parameters should be documented so that tests can be reproduced.

### 9.2 Experiment B — Active acoustic field control

Build a small controlled test area with a primary target source, a separate interference source, a secondary loudspeaker array, and a grid of measurement microphones. First measure the uncontrolled field and the transfer paths from each secondary loudspeaker to each microphone. Then define a suppression zone and a separate target-preservation zone.

Compare:

1. No active control.
2. A conventional single-zone active noise-control baseline.
3. A model-based constrained controller.
4. An iterative residual-measurement and correction controller inspired by the Roman control-loop philosophy.

Measure the pressure reduction inside the suppression zone, target-field deviation in the preservation zone, sound-pressure changes outside both zones, secondary-source effort, convergence behavior, stability and latency. Repeat the tests at multiple frequencies and with different source positions and room conditions. A result at one microphone position must not be presented as room-wide cancellation.

### 9.3 Combined and hybrid testing

Only after the two tracks have been evaluated independently should a hybrid test combine active field control with receive-side DSP. The test should examine whether the loops interact, whether the microphone processor remains stable as the acoustic field changes, and whether the combined system improves the overall target/interference trade-off.

### 9.4 Test conditions

Vary one factor at a time before testing combinations:

- Target-to-interference ratio.
- Angular separation between target and interferer.
- Reverberation time and room geometry.
- Fixed versus moving sources.
- Direct versus reflected interference.
- Reference-channel quality and target leakage.
- Microphone spacing and array geometry.
- Processing latency and adaptation speed.

Tests should include both controlled simulations and real-room recordings. Simulated results alone are not sufficient evidence of live-sound performance.

### 9.5 Metrics

Report at least:

| Metric | What it evaluates |
|---|---|
| Interference attenuation (dB) | Reduction of the known interferer |
| Target level change (dB) | Whether the wanted source is attenuated |
| SI-SDR or an appropriate source-separation metric | Target reconstruction quality |
| STOI or listening tests for speech | Speech intelligibility |
| Frequency-response deviation | Tonal change to the target |
| Latency (ms) | Suitability for real-time use |
| Convergence time | How quickly adaptation becomes useful |
| Stability / recovery behavior | Response to movement and changing conditions |

No single metric is sufficient. A system that achieves high interference attenuation but damages the target or adds unacceptable latency should not be considered successful.

### 9.6 Proposed hypotheses

- **H1:** Under conditions where the reference channel captures interference with limited target leakage, adaptive cancellation will reduce residual interference compared with a spatial-only baseline.
- **H2:** A second constrained suppression stage may improve rejection of residual interference, but may also reduce target preservation if its constraints are inadequate.
- **H3:** Performance will decline as target/interferer spatial separation decreases, reverberation increases, or sources move more rapidly.
- **H4:** A conservative mode with confidence monitoring and adaptation freeze will be more robust than unrestricted adaptation in changing live environments.

These are hypotheses to test, not results.

### 9.7 Success criteria

Success should be defined before experiments begin. At minimum, a proposed method should demonstrate repeatable interference reduction over a clearly specified baseline while maintaining an acceptable target-quality threshold and application-specific latency. Thresholds should be selected for the intended use case rather than invented in advance of measurement.

## 10. Prototype 02: preliminary numerical simulation

A second numerical prototype was developed to move beyond the single-frequency free-field baseline. It introduces a simplified rectangular room, specular reflections, a larger secondary-source array, two interference sources, a moving source, and repeated residual-measurement updates.

### 10.1 Model configuration

The simulated room measures 8 m × 6 m × 3.5 m. A finite image-source model is used with a scalar pressure-reflection coefficient of 0.78 and reflection order 2 along each axis. The propagation term is proportional to:

```text
H(r, f) = exp(-j k r) / r
```

The model includes specular image-source reflections, but not frequency-dependent wall impedance, diffraction, scattering, air absorption, diffuse reverberation, or measured room modes.

The source arrangement is:

- Desired source at (1.0, 4.75, 1.2) m.
- Static interferer at (1.0, 1.0, 1.2) m.
- Moving interferer following a path from approximately (1.0, 1.65, 1.2) m to (0.89, 3.01, 1.2) m, with a relative complex amplitude of 0.62 and phase offset of 0.55 radians.
- Secondary array consisting of 48 idealized monopole sources in an 8 × 6 planar grid at x = 4.15 m, spanning y = 0.7–3.5 m and z = 0.55–2.85 m.

The suppression zone is centered at (6.35, 2.2, 1.2) m and measures 1.0 m × 0.9 m. The target-preservation zone is centered at (6.35, 4.65, 1.2) m and measures 1.0 m × 0.8 m.

The controller is optimized using 5 × 4 measurement points in each zone. Results are evaluated on a denser 11 × 9 grid in each zone to avoid reporting only the exact points used by the optimizer.

### 10.2 Iterative controller

At each iteration, the simulated plant produces a new residual measurement. The controller updates secondary-source drive phasors using a fixed estimated transfer matrix. The estimated transfer matrix is deliberately perturbed with 1.5% amplitude-error standard deviation and 1° phase-error standard deviation. Simulated measurement noise is added at 0.05% of the initial interference RMS level.

The objective is:

```text
J(u) = ||p_i,s + G_s u||²
     + alpha ||u||²
     + beta ||G_t u||²
```

with alpha = 0.0002 and beta = 1.5.

The first term reduces the interference field in the suppression zone. The second limits secondary-source drive effort. The third penalizes the secondary array's contribution in the target-preservation zone.

An important idealization is that the controller receives an interference-only field estimate at the suppression-zone points. A physical system would need to obtain this through suitable reference microphones, a known source feed, or a robust interference estimator. A normal microphone does not inherently separate the wanted and unwanted components.

### 10.3 Preliminary numerical results

The frequency sweep uses 28 logarithmically spaced frequencies from 100 Hz to 8 kHz. The moving-source test uses nine source positions at 500 Hz.

| Measurement | Simulation result |
|---|---:|
| Median suppression-zone reduction from 100–600 Hz | 17.01 dB |
| Best suppression-zone reduction | 21.43 dB at 163 Hz |
| Median secondary-field level relative to desired-source level in target zone, 100–600 Hz | −20.02 dB |
| Median suppression-zone reduction across the full 100 Hz–8 kHz sweep | 1.75 dB |
| Median secondary-field level relative to desired-source level across the full sweep | −7.60 dB |
| Median suppression-zone reduction across nine moving-source snapshots at 500 Hz | 13.86 dB |
| Median secondary-field level relative to desired-source level during moving-source test | −20.07 dB |

The present geometry shows useful simulated suppression in a limited lower-frequency band. Performance deteriorates above approximately 700 Hz and becomes poor or negative at many higher-frequency points. The overall 100 Hz–8 kHz median is only 1.75 dB, so this configuration must not be described as a broadband solution.

The moving-source test maintains a median simulated reduction of 13.86 dB across nine positions at 500 Hz. The controller re-measures the residual and updates its drive at each iteration, using the previous snapshot's drive as the starting point.

The target-zone metric is the RMS secondary-control field divided by the RMS desired-source field. It indicates the relative level of the control contribution in that zone; it is not a complete measure of perceptual target distortion or total-field fidelity.

### 10.4 Interpretation and limitations

The frequency-dependent decline indicates that the current array geometry and controller do not provide uniform spatial control across the audio band. Finite aperture, element spacing, spatial sampling, room-transfer conditioning, and the simplified control objective are all possible contributors. The next step is to investigate denser or differently arranged arrays, frequency-dependent control regions, and improved optimization.

These outputs are numerical simulations, not measurements from a physical room. The image-source model uses idealized monopoles and a frequency-independent scalar wall-reflection coefficient. It omits loudspeaker directivity, actuator limits, amplifier limits, nonlinearities, microphone calibration errors beyond the imposed transfer mismatch, real-time latency, and hardware-loop stability.

The controller uses a fixed imperfect plant estimate; it does not yet identify the acoustic transfer paths online. The simulation's access to an interference-only reference is also an idealization that must be addressed in a practical design.

### 10.5 Reproducibility

The simulation code and run instructions are available in the repository:

- `simulations/active_acoustic_room_control.py`
- `simulations/README.md`
- `results/prototype02_summary.md`
- `results/prototype02_frequency_sweep.csv`
- `results/prototype02_moving_source_tracking.csv`

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python simulations/active_acoustic_room_control.py
```

The simulation uses a fixed random seed. The script generates CSV data and diagnostic figures under `results/`.

## 11. Prototype 03: broadband control, array optimization, and online identification

Prototype 03 extends the frequency-domain simulation with three linked engineering elements: multi-frequency secondary-source placement, frequency-dependent target-preserving control, and online estimation of changing secondary-source transfer paths. It also introduces a conventional suppression-only ANC baseline.

### 11.1 Geometry and frequency design

Thirty-five candidate secondary-source positions are defined on a plane at x = 4.2 m. Twelve positions are selected using a two-stage procedure:

1. A greedy search rewards spatial diversity in the suppression-zone transfer vectors across multiple design frequencies and penalizes excessive target-zone coupling.
2. A direct best-improvement swap search evaluates the actual constrained-control objective at six design frequencies (125, 250, 500, 1,000, 1,500 and 2,000 Hz).

The direct placement objective rewards suppression and penalizes target-zone control leakage above −12 dB relative to the desired-source field. The final layout is compared with a deterministic, evenly distributed 12-source candidate layout.

The performance sweep uses 14 logarithmically spaced frequency bins from 125 Hz to 2 kHz. Each bin receives its own complex control solution. This is a multi-bin frequency-domain study, not yet a causal broadband time-domain filter.

### 11.2 Frequency-dependent target-preserving control

At each frequency, the proposed controller solves:

```text
J_f(u_f) = ||p_i,f + G_s,f u_f||²
         + alpha ||u_f||²
         + beta(f) ||G_t,f u_f||²
```

where the first term minimizes interference in the suppression zone, the second limits control effort, and the third penalizes the secondary array's contribution in the target-preservation zone. The target penalty increases gradually with frequency.

The comparison baseline uses the same optimized array and the same interference reference but sets beta = 0, minimizing suppression-zone residual without an explicit target-zone preservation constraint. This is a simplified conventional suppression-only baseline, not a claim to represent every established ANC algorithm.

### 11.3 Online transfer-path identification

The controller's secondary-source-to-microphone transfer matrix is estimated using exponentially weighted least squares (EWLS). For each probe snapshot:

```text
R_xx[n] = lambda R_xx[n-1] + x[n] x[n]^H
R_yx[n] = lambda R_yx[n-1] + y[n] x[n]^H
G_hat[n] = R_yx[n] R_xx[n]^-1
```

The simulated identification uses 260 multichannel probe snapshots per frequency bin. Halfway through the sequence, each secondary channel receives a simulated 3% RMS gain change and 2° RMS phase change. EWLS continues updating with a forgetting factor of 0.985. This represents a simplified channel-gain/phase drift, not a full physical change in room acoustics.

### 11.4 Preliminary numerical results

Medians are calculated over the tested frequency bins that fall within each stated band.

| Metric | Simulation result |
|---|---:|
| Target-preserving interference reduction, 125–500 Hz | 17.84 dB |
| Conventional ANC reduction, 125–500 Hz | 20.45 dB |
| Target-preserving control field / desired field, 125–500 Hz | −17.51 dB |
| Conventional ANC control field / desired field, 125–500 Hz | −0.02 dB |
| Target-preserving reduction, 500 Hz–1 kHz | 1.97 dB |
| Target-preserving reduction, 1–2 kHz | −0.44 dB |
| Target-preserving reduction, 125 Hz–2 kHz | 6.35 dB |
| Conventional ANC reduction, 125 Hz–2 kHz | 6.09 dB |
| Target-preserving control field / desired field, 125 Hz–2 kHz | −8.77 dB |
| Conventional ANC control field / desired field, 125 Hz–2 kHz | +2.00 dB |
| Median transfer estimate error before simulated drift | 0.0365% |
| Median transfer estimate error after EWLS tracks drift | 0.6207% |
| Target-preserving reduction, optimized layout, 125 Hz–2 kHz | 6.35 dB |
| Target-preserving reduction, uniform layout, 125 Hz–2 kHz | 6.12 dB |

In the 125–500 Hz band, the target-preserving controller gives up approximately 2.6 dB of median interference reduction compared with the suppression-only baseline, while reducing the secondary control field in the target zone by approximately 17.5 dB relative to the desired-source field. Across 125 Hz–2 kHz, the median target-zone control contribution is approximately 10.8 dB lower than the baseline.

The geometry search improves the full-band median suppression by only 0.23 dB over the tested uniform layout. This is a modest result. The search improves the low-frequency median more clearly, but it has not demonstrated a generally superior array geometry.

The 1–2 kHz band remains a weakness: the median target-preserving reduction is −0.44 dB, meaning the residual interference is slightly higher than the uncontrolled reference. This points to spatial sampling, aperture, source placement, and model limitations as major research issues.

### 11.5 Interpretation and limitations

The most useful result is not a claim of broadband cancellation. It is the quantified trade-off between local interference reduction and preservation of a separate target zone. The target-preserving constraint can reduce control-field leakage substantially, but the performance depends on frequency and array geometry.

The EWLS result shows that an online estimator can track a small simulated per-channel gain/phase drift under known probe excitation. It does not prove robust adaptation to moving sources, changing room impulse responses, microphone noise, nonlinear loudspeakers, or real program audio.

The model assumes that an interference-only reference field is available. A real system must obtain this from reference sensors, a known source feed, or a reliable estimator; an ordinary microphone does not inherently separate wanted and unwanted sound.

All reported values are numerical simulation outputs. The room uses a finite image-source approximation and idealized point sources. There are no measured room impulse responses, loudspeaker directivity, amplifier or excursion limits, real-time latency, causal filter constraints, acoustic feedback-stability tests, or physical measurements. Negative suppression values are retained and reported rather than hidden.

### 11.6 Reproducibility

Code and data are available in the repository:

- `simulations/prototype03_broadband_intelligence.py`
- `results/prototype03_summary.md`
- `results/prototype03_optimized_array.csv`
- `results/prototype03_uniform_array.csv`
- `results/prototype03_array_selection.csv`

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python simulations/prototype03_broadband_intelligence.py
```

The simulation uses fixed random seeds and paired random sequences for the optimized-versus-uniform layout comparison.

## 12. Development roadmap

**Phase 1 — Literature and problem definition**
- Review coronagraphy, adaptive filtering, beamforming, source separation, and active noise control.
- Select one narrow use case and define the desired source and dominant interferer.
- Establish baseline algorithms and evaluation metrics.

**Phase 2 — Receive-side offline simulation**
- Generate or collect multichannel test signals.
- Simulate array geometry and room impulse responses.
- Compare beamforming and adaptive-reference methods.
- Log target preservation and interference rejection separately.

**Phase 3 — Active-field simulation and small-scale rig**
- Model a secondary loudspeaker array and microphone grid.
- Estimate acoustic transfer paths and test constrained control in simulation.
- Build a low-power controlled experiment with separate suppression and target-preservation zones.
- Map the controlled zone and spillover outside it.

**Phase 4 — Measured-room experiments**
- Record controlled tests in a dry room and a reverberant venue.
- Introduce source movement, model mismatch and reference contamination.
- Evaluate robustness, target preservation and repeatability.

**Phase 5 — Real-time feasibility**
- Profile processing load and latency.
- Test safe adaptation, bypass behavior, and recovery.
- Determine whether the approach is appropriate for a plugin, standalone processor, or analysis tool.

**Phase 6 — Publication and reproducibility**
- Publish code, test signals where licensing permits, configurations, and measurement results.
- Document negative results and failure conditions.
- Revise the framework based on evidence and external review.

## 13. Discussion

The value of the coronagraph analogy is that it encourages a system designer to think beyond suppressing the loudest component. In high-contrast imaging, residual light around the blocked source can still hide the faint object. In an acoustic environment, reducing a dominant source may leave reflections, reverberation, sidelobes, and correlated leakage that continue to mask a weak signal.

However, the analogy must not obscure the extensive existing work in adaptive noise cancellation, beamforming, and active control of sound. These techniques already address many related problems. The proposed project should therefore be judged by whether its particular combination, constraints, and evaluation method produce a useful improvement over established approaches.

The numerical prototypes show that a target-preserving constraint can reduce the secondary control field in a separate target zone, but the trade-off and achievable suppression depend strongly on frequency. Prototype 03 adds an online EWLS estimator and a direct multi-frequency array-placement search. The geometry gain over the uniform candidate layout is modest, and suppression remains poor in the upper tested band. These results are useful for guiding the next experiments, but they do not establish real-world performance. The next work should focus on causal time-domain MIMO filtering, measured room impulse responses, realistic reference-sensor models, and physical validation.

## 14. Conclusion

Acoustic coronagraphy is proposed as a conceptual framework for high-contrast acoustic processing inspired by the iterative measurement-and-correction philosophy demonstrated by NASA's Roman Coronagraph Instrument. The terrestrial research program has two tracks: receive-side DSP that improves captured signals, and active acoustic field control that uses microphones, a calibrated acoustic model and secondary loudspeakers to reduce unwanted pressure in a defined zone while preserving a desired field elsewhere.

The active-field track is the closer functional analogy to Roman's wavefront sensing and deformable-mirror control loop, but the physical implementation is fundamentally different. A loudspeaker array injects pressure waves into a room; it does not reproduce an optical deformable mirror. Acoustic control is frequency-dependent, spatially local and constrained by room reflections, actuator limits and stability.

The underlying methods are established. The preliminary simulations demonstrate only that an idealized frequency-domain model can produce localized suppression and a lower control contribution in a separate target zone; they do not prove a practical acoustic coronagraph. The comparison with a simplified suppression-only baseline reveals a measurable target-preservation trade-off, while the geometry optimizer produces only a modest gain over the uniform layout. A causal time-domain controller, measured room impulse responses, realistic source references, actuator constraints, and a controlled physical experiment are still required.

---

## References

### Roman Coronagraph Instrument

1. NASA. (2026, December 7). [NASA's Roman Successfully Masks Glare of Nearby Star Beta Carinae](https://science.nasa.gov/missions/roman-space-telescope/nasas-roman-successfully-masks-glare-of-nearby-star-beta-carinae/). NASA Science. Reports the Beta Carinae technology demonstration, the reported starlight suppression, and the iterative "dark-hole digging" procedure.
2. NASA. [Roman Coronagraph Systems](https://science.nasa.gov/mission/roman-space-telescope/coronagraph-systems/). Instrument overview covering masks and optics, deformable mirrors, and wavefront sensing and control.
3. Caltech/IPAC. [Roman Coronagraph Instrument: Key Technologies](https://roman-docs.ipac.caltech.edu/roman-instruments/roman-coronagraph-instrument/key-technologies). Technical overview of wavefront control, deformable mirrors, coronagraphic masks and control methods.

### Acoustics and signal processing

4. Lyot, B. (1939). “A Study of the Solar Corona and Prominences without Eclipses.” *Monthly Notices of the Royal Astronomical Society*, 99, 580–594. [NASA ADS full-text scan](https://adsabs.harvard.edu/pdf/1939MNRAS..99..580L).
5. Lyot, B. (1939). “Observation of the Sun's Corona and Prominences without Eclipses.” *Nature*, 143, 842–844. [https://doi.org/10.1038/143842a0](https://doi.org/10.1038/143842a0).
6. Widrow, B., Glover, J. R., McCool, J. M., Kaunitz, J., Williams, C. S., Hearn, R. H., Zeidler, J. R., Dong, E. & Goodlin, R. C. (1975). “Adaptive Noise Cancelling: Principles and Applications.” *Proceedings of the IEEE*, 63(12), 1692–1716. [https://doi.org/10.1109/PROC.1975.10036](https://doi.org/10.1109/PROC.1975.10036).
7. Nelson, P. A. & Elliott, S. J. (1992). “Active Noise Control: A Tutorial Review.” *IEICE Transactions on Fundamentals*, E75-A(11), 1541–1554. [Publisher page](https://globals.ieice.org/en_transactions/fundamentals/10.1587/e75-a_11_1541/_p).
8. Nelson, P. A. & Elliott, S. J. (1992). *Active Control of Sound*. Academic Press.
9. Chiariotti, P., Martarelli, M. & Castellini, P. (2019). “Acoustic beamforming for noise source localization — Reviews, methodology and applications.” *Mechanical Systems and Signal Processing*, 120, 422–448. [https://doi.org/10.1016/j.ymssp.2018.09.019](https://doi.org/10.1016/j.ymssp.2018.09.019).

---

## Research integrity statement

This document presents an exploratory framework and preliminary numerical simulation results from three prototypes. It does not report completed physical acoustic experiments, validated real-room performance, or peer-reviewed findings. The Roman Coronagraph Instrument's optical demonstration is described using NASA's published material; its optical performance is not an acoustic benchmark. Adaptive noise cancellation, beamforming, and active noise control are established areas of research; this paper does not claim to have invented those methods. Any future claim of acoustic improvement will be supported by reproducible comparisons against clearly identified baselines.
