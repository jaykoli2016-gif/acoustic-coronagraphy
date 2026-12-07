#!/usr/bin/env python3
"""Prototype 02: Roman-inspired active acoustic field-control simulation.

Features:
- Rectangular-room image-source model (finite reflection order).
- Frequency sweep with a separate constrained controller at each frequency.
- Two coherent interference sources, one moving through the room.
- Repeated residual measurement and control updates using an imperfect plant model.
- Separate suppression and target-preservation zones.

This is a research simulation, not a validated room-acoustics or real-time ANC system.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle


@dataclass(frozen=True)
class Room:
    dimensions: tuple[float, float, float] = (8.0, 6.0, 3.5)
    wall_reflection: float = 0.78
    max_reflection_order: int = 2
    speed_of_sound: float = 343.0


@dataclass(frozen=True)
class Geometry:
    desired_source: tuple[float, float, float] = (1.0, 4.75, 1.2)
    static_interferer: tuple[float, float, float] = (1.0, 1.0, 1.2)
    # An 8-by-6 planar secondary-source array (48 idealized monopoles).
    # The vertical aperture provides more spatial degrees of freedom than a line array.
    secondary_sources: tuple[tuple[float, float, float], ...] = tuple(
        (4.15, float(y), float(z))
        for y in np.linspace(0.7, 3.5, 8)
        for z in np.linspace(0.55, 2.85, 6)
    )
    suppression_center: tuple[float, float, float] = (6.35, 2.2, 1.2)
    target_center: tuple[float, float, float] = (6.35, 4.65, 1.2)


def as_array(value: tuple[float, ...] | np.ndarray) -> np.ndarray:
    return np.asarray(value, dtype=float)


def make_zone(center: tuple[float, float, float], width: float, height: float,
              nx: int = 5, ny: int = 4) -> np.ndarray:
    """Create a rectangular horizontal microphone grid at the centre height."""
    cx, cy, cz = center
    xs = np.linspace(cx - width / 2, cx + width / 2, nx)
    ys = np.linspace(cy - height / 2, cy + height / 2, ny)
    xx, yy = np.meshgrid(xs, ys)
    zz = np.full(xx.size, cz)
    return np.column_stack((xx.ravel(), yy.ravel(), zz))


def image_source_positions(source: np.ndarray, room: Room) -> tuple[np.ndarray, np.ndarray]:
    """Return rectangular-room image sources and their reflection weights.

    For each axis and integer image index n, x_image = 2*n*L + (-1)^n*x.
    The simplified wall model uses one scalar pressure-reflection coefficient.
    """
    Lx, Ly, Lz = room.dimensions
    order = room.max_reflection_order
    indices = range(-order, order + 1)
    images: list[np.ndarray] = []
    weights: list[float] = []
    rho = room.wall_reflection
    for nx in indices:
        for ny in indices:
            for nz in indices:
                image = np.array([
                    2 * nx * Lx + ((-1) ** nx) * source[0],
                    2 * ny * Ly + ((-1) ** ny) * source[1],
                    2 * nz * Lz + ((-1) ** nz) * source[2],
                ])
                weight = rho ** (abs(nx) + abs(ny) + abs(nz))
                images.append(image)
                weights.append(weight)
    return np.vstack(images), np.asarray(weights)


def room_transfer(source: np.ndarray, receivers: np.ndarray, frequency: float,
                  room: Room, cache: dict | None = None) -> np.ndarray:
    """Complex transfer from one monopole source to receivers via image sources.

    Uses exp(-j*k*r)/r with a finite image-source sum. This is a simplified
    free-field Green-function model with specular reflections, not a complete
    room-acoustic model (no frequency-dependent wall impedance, diffraction,
    scattering, air absorption, or modal correction).
    """
    key = None
    if cache is not None:
        key = (tuple(np.round(source, 8)), float(frequency))
        if key in cache:
            images, weights = cache[key]
        else:
            images, weights = image_source_positions(source, room)
            cache[key] = (images, weights)
    else:
        images, weights = image_source_positions(source, room)

    k = 2 * np.pi * frequency / room.speed_of_sound
    delta = receivers[:, None, :] - images[None, :, :]
    distances = np.maximum(np.linalg.norm(delta, axis=2), 0.08)
    contributions = weights[None, :] * np.exp(-1j * k * distances) / distances
    return np.sum(contributions, axis=1)


def transfer_matrix(sources: np.ndarray, receivers: np.ndarray, frequency: float,
                    room: Room, cache: dict | None = None) -> np.ndarray:
    return np.column_stack([
        room_transfer(source, receivers, frequency, room, cache)
        for source in sources
    ])


def source_field(sources: list[np.ndarray], amplitudes: list[complex],
                 receivers: np.ndarray, frequency: float, room: Room,
                 cache: dict | None = None) -> np.ndarray:
    field = np.zeros(receivers.shape[0], dtype=np.complex128)
    for source, amplitude in zip(sources, amplitudes):
        field += amplitude * room_transfer(source, receivers, frequency, room, cache)
    return field


def perturb_transfer(matrix: np.ndarray, rng: np.random.Generator,
                     amplitude_error: float = 0.015,
                     phase_error_degrees: float = 1.0) -> np.ndarray:
    """Create a slightly mismatched estimated transfer matrix."""
    amp = 1.0 + rng.normal(0.0, amplitude_error, matrix.shape)
    phase = np.deg2rad(rng.normal(0.0, phase_error_degrees, matrix.shape))
    return matrix * amp * np.exp(1j * phase)


def iterative_controller(
    interference_suppression: np.ndarray,
    Gs_true: np.ndarray,
    Gt_true: np.ndarray,
    Gs_est: np.ndarray,
    Gt_est: np.ndarray,
    initial_drive: np.ndarray | None = None,
    effort_weight: float = 0.0002,
    target_weight: float = 1.5,
    iterations: int = 90,
    measurement_noise_ratio: float = 0.001,
    rng: np.random.Generator | None = None,
) -> tuple[np.ndarray, list[float]]:
    """Iteratively measure true residuals and update drives using estimated paths.

    The measured suppression-zone residual is p_i + G_true*u. The target-zone
    measurement is Gt_true*u, so the controller penalizes the secondary array's
    contribution in the target zone. Gradients use imperfect estimated plant
    matrices, representing calibration/model error. Simulated sensor noise is
    added at each iteration.
    """
    if rng is None:
        rng = np.random.default_rng(0)
    n_secondary = Gs_true.shape[1]
    u = (np.zeros(n_secondary, dtype=np.complex128) if initial_drive is None
         else initial_drive.astype(np.complex128).copy())

    H_est = (Gs_est.conj().T @ Gs_est
             + effort_weight * np.eye(n_secondary)
             + target_weight * (Gt_est.conj().T @ Gt_est))
    largest_eigenvalue = float(np.max(np.linalg.eigvalsh(H_est)).real)
    step_size = 0.82 / max(largest_eigenvalue, 1e-12)

    noise_scale = measurement_noise_ratio * max(
        float(np.sqrt(np.mean(np.abs(interference_suppression) ** 2))), 1e-10
    )
    objective_history: list[float] = []

    for _ in range(iterations):
        # Re-measure the simulated residual after the current loudspeaker drive.
        measured_suppression = (
            interference_suppression + Gs_true @ u
            + noise_scale / np.sqrt(2) * (
                rng.standard_normal(Gs_true.shape[0])
                + 1j * rng.standard_normal(Gs_true.shape[0])
            )
        )
        measured_target_contribution = (
            Gt_true @ u
            + noise_scale / np.sqrt(2) * (
                rng.standard_normal(Gt_true.shape[0])
                + 1j * rng.standard_normal(Gt_true.shape[0])
            )
        )

        gradient = (
            Gs_est.conj().T @ measured_suppression
            + effort_weight * u
            + target_weight * Gt_est.conj().T @ measured_target_contribution
        )
        u = u - step_size * gradient

        residual = interference_suppression + Gs_true @ u
        target_contribution = Gt_true @ u
        objective = (
            np.vdot(residual, residual).real
            + effort_weight * np.vdot(u, u).real
            + target_weight * np.vdot(target_contribution, target_contribution).real
        )
        objective_history.append(float(objective))

    return u, objective_history


def db20(numerator: float, denominator: float, floor: float = 1e-12) -> float:
    return float(20 * np.log10(max(numerator, floor) / max(denominator, floor)))


def build_sources(moving_position: np.ndarray,
                  static_position: tuple[float, float, float] = (1.0, 1.0, 1.2)
                  ) -> tuple[list[np.ndarray], list[complex]]:
    static = as_array(static_position)
    return [static, moving_position], [1.0 + 0j, 0.62 * np.exp(1j * 0.55)]


def run_frequency_sweep(room: Room, geometry: Geometry, rng: np.random.Generator,
                        frequencies: np.ndarray) -> list[dict[str, float]]:
    suppression_points = make_zone(geometry.suppression_center, 1.0, 0.9)
    target_points = make_zone(geometry.target_center, 1.0, 0.8)
    secondary = as_array(geometry.secondary_sources)
    desired_source = as_array(geometry.desired_source)
    moving_source = np.array([1.0, 2.45, 1.2])
    interferers, amplitudes = build_sources(moving_source, geometry.static_interferer)
    rows: list[dict[str, float]] = []

    for frequency in frequencies:
        cache: dict = {}
        pi_s = source_field(interferers, amplitudes, suppression_points,
                            float(frequency), room, cache)
        Gs = transfer_matrix(secondary, suppression_points, float(frequency), room, cache)
        Gt = transfer_matrix(secondary, target_points, float(frequency), room, cache)
        Gs_est = perturb_transfer(Gs, rng)
        Gt_est = perturb_transfer(Gt, rng)
        u, history = iterative_controller(
            pi_s, Gs, Gt, Gs_est, Gt_est,
            effort_weight=0.0002, target_weight=1.5,
            iterations=260, measurement_noise_ratio=0.0005, rng=rng,
        )

        # Validate on a denser grid than the controller microphones.
        dense_suppression = make_zone(geometry.suppression_center, 1.0, 0.9, 11, 9)
        dense_target = make_zone(geometry.target_center, 1.0, 0.8, 11, 9)
        pi_dense = source_field(interferers, amplitudes, dense_suppression,
                                float(frequency), room, cache)
        Gs_dense = transfer_matrix(secondary, dense_suppression,
                                   float(frequency), room, cache)
        Gt_dense = transfer_matrix(secondary, dense_target,
                                   float(frequency), room, cache)
        desired_dense = room_transfer(desired_source, dense_target,
                                       float(frequency), room, cache)
        before = float(np.sqrt(np.mean(np.abs(pi_dense) ** 2)))
        after = float(np.sqrt(np.mean(np.abs(pi_dense + Gs_dense @ u) ** 2)))
        secondary_field = float(np.sqrt(np.mean(np.abs(Gt_dense @ u) ** 2)))
        desired_level = float(np.sqrt(np.mean(np.abs(desired_dense) ** 2)))
        rows.append({
            "frequency_hz": float(frequency),
            "suppression_reduction_db": db20(before, after),
            "secondary_field_relative_to_desired_db": db20(secondary_field, desired_level),
            "secondary_drive_rms": float(np.sqrt(np.mean(np.abs(u) ** 2))),
            "iterations": float(len(history)),
        })
    return rows


def run_moving_source_tracking(room: Room, geometry: Geometry, rng: np.random.Generator,
                               frequency: float = 500.0) -> list[dict[str, float]]:
    suppression_points = make_zone(geometry.suppression_center, 1.0, 0.9)
    target_points = make_zone(geometry.target_center, 1.0, 0.8)
    secondary = as_array(geometry.secondary_sources)
    moving_positions = [
        np.array([1.0 + 0.12 * np.sin(t * 0.65), 1.65 + 0.17 * t, 1.2])
        for t in range(9)
    ]
    cache: dict = {}
    Gs = transfer_matrix(secondary, suppression_points, frequency, room, cache)
    Gt = transfer_matrix(secondary, target_points, frequency, room, cache)
    Gs_est = perturb_transfer(Gs, rng)
    Gt_est = perturb_transfer(Gt, rng)
    dense_suppression = make_zone(geometry.suppression_center, 1.0, 0.9, 11, 9)
    dense_target = make_zone(geometry.target_center, 1.0, 0.8, 11, 9)
    Gs_dense = transfer_matrix(secondary, dense_suppression, frequency, room, cache)
    Gt_dense = transfer_matrix(secondary, dense_target, frequency, room, cache)
    desired_target = room_transfer(as_array(geometry.desired_source), dense_target,
                                   frequency, room, cache)
    desired_level = float(np.sqrt(np.mean(np.abs(desired_target) ** 2)))
    u = np.zeros(secondary.shape[0], dtype=np.complex128)
    rows: list[dict[str, float]] = []

    for step, moving_position in enumerate(moving_positions):
        interferers, amplitudes = build_sources(moving_position, geometry.static_interferer)
        pi_s = source_field(interferers, amplitudes, suppression_points,
                            frequency, room, cache)
        pi_dense = source_field(interferers, amplitudes, dense_suppression,
                                frequency, room, cache)
        before = float(np.sqrt(np.mean(np.abs(pi_dense) ** 2)))
        u, history = iterative_controller(
            pi_s, Gs, Gt, Gs_est, Gt_est,
            initial_drive=u,
            effort_weight=0.0002, target_weight=1.5,
            iterations=120, measurement_noise_ratio=0.0005, rng=rng,
        )
        after = float(np.sqrt(np.mean(np.abs(pi_dense + Gs_dense @ u) ** 2)))
        secondary_field = float(np.sqrt(np.mean(np.abs(Gt_dense @ u) ** 2)))
        rows.append({
            "snapshot": float(step),
            "moving_source_x_m": float(moving_position[0]),
            "moving_source_y_m": float(moving_position[1]),
            "suppression_reduction_db": db20(before, after),
            "secondary_field_relative_to_desired_db": db20(secondary_field, desired_level),
            "optimizer_iterations": float(len(history)),
        })
    return rows


def plot_room_fields(room: Room, geometry: Geometry, frequency: float,
                     output_path: Path) -> None:
    secondary = as_array(geometry.secondary_sources)
    desired_source = as_array(geometry.desired_source)
    moving_source = np.array([1.0, 2.45, 1.2])
    interferers, amplitudes = build_sources(moving_source, geometry.static_interferer)
    suppression_points = make_zone(geometry.suppression_center, 1.0, 0.9)
    target_points = make_zone(geometry.target_center, 1.0, 0.8)
    cache: dict = {}
    Gs = transfer_matrix(secondary, suppression_points, frequency, room, cache)
    Gt = transfer_matrix(secondary, target_points, frequency, room, cache)
    pi_s = source_field(interferers, amplitudes, suppression_points, frequency, room, cache)
    u, _ = iterative_controller(
        pi_s, Gs, Gt, perturb_transfer(Gs, np.random.default_rng(21)),
        perturb_transfer(Gt, np.random.default_rng(22)),
        iterations=260, measurement_noise_ratio=0.0002,
        rng=np.random.default_rng(23),
    )

    xs = np.linspace(0.1, room.dimensions[0] - 0.1, 115)
    ys = np.linspace(0.1, room.dimensions[1] - 0.1, 86)
    xx, yy = np.meshgrid(xs, ys)
    points = np.column_stack((xx.ravel(), yy.ravel(), np.full(xx.size, 1.2)))
    pi = source_field(interferers, amplitudes, points, frequency, room, cache)
    pd = room_transfer(desired_source, points, frequency, room, cache)
    G = transfer_matrix(secondary, points, frequency, room, cache)
    pc = G @ u
    before = pi.reshape(xx.shape)
    after_interference = (pi + pc).reshape(xx.shape)
    total_after = (pd + pi + pc).reshape(xx.shape)
    reference = float(np.max(np.abs(before)))

    fig, axes = plt.subplots(1, 3, figsize=(18, 5.8))
    panels = [
        (axes[0], before, "Interference field before control"),
        (axes[1], after_interference, "Interference field after control"),
        (axes[2], total_after, "Total field after control"),
    ]
    for ax, field, title in panels:
        values = 20 * np.log10(np.maximum(np.abs(field) / reference, 10 ** (-48 / 20)))
        im = ax.imshow(values, extent=(xs.min(), xs.max(), ys.min(), ys.max()),
                       origin="lower", aspect="equal", vmin=-48, vmax=5)
        ax.set_title(title)
        ax.set_xlabel("Room x (m)")
        ax.set_ylabel("Room y (m)")
        ax.add_patch(Rectangle((geometry.suppression_center[0] - 0.5,
                                geometry.suppression_center[1] - 0.45),
                               1.0, 0.9, fill=False, linewidth=1.7,
                               label="Suppression zone"))
        ax.add_patch(Rectangle((geometry.target_center[0] - 0.5,
                                geometry.target_center[1] - 0.4),
                               1.0, 0.8, fill=False, linewidth=1.7,
                               label="Target zone"))
        ax.scatter([interferers[0][0]], [interferers[0][1]], marker="x", s=70,
                   label="Static interferer")
        ax.scatter([interferers[1][0]], [interferers[1][1]], marker="x", s=70,
                   label="Moving interferer")
        ax.scatter([desired_source[0]], [desired_source[1]], marker="*", s=110,
                   label="Desired source")
        unique_array_y = np.unique(secondary[:, 1])
        ax.scatter(np.full(unique_array_y.size, secondary[0, 0]), unique_array_y,
                   marker="^", s=35, label="Secondary array columns (6 each)")
        fig.colorbar(im, ax=ax, label="Relative pressure (dB)")
    axes[0].legend(loc="upper right", fontsize=7)
    fig.suptitle(f"Prototype 02 — Room reflections and active control at {frequency:.0f} Hz")
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=170, bbox_inches="tight")
    plt.close(fig)


def plot_sweep_and_tracking(sweep: list[dict[str, float]], tracking: list[dict[str, float]],
                            output_path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    f = np.array([row["frequency_hz"] for row in sweep])
    suppression = np.array([row["suppression_reduction_db"] for row in sweep])
    target = np.array([row["secondary_field_relative_to_desired_db"] for row in sweep])
    axes[0].semilogx(f, suppression, marker="o", label="Interference reduction")
    axes[0].semilogx(f, target, marker="s", label="Control field / desired field in target zone")
    axes[0].set_title("Frequency sweep — room model")
    axes[0].set_xlabel("Frequency (Hz)")
    axes[0].set_ylabel("Level (dB)")
    axes[0].grid(True, which="both", alpha=0.3)
    axes[0].legend(fontsize=8)

    steps = np.array([row["snapshot"] for row in tracking])
    reduction = np.array([row["suppression_reduction_db"] for row in tracking])
    secondary_ratio = np.array([row["secondary_field_relative_to_desired_db"] for row in tracking])
    axes[1].plot(steps, reduction, marker="o", label="Interference reduction")
    axes[1].plot(steps, secondary_ratio, marker="s", label="Secondary field / desired field")
    axes[1].set_title("Iterative tracking of a moving interferer")
    axes[1].set_xlabel("Source-position snapshot")
    axes[1].set_ylabel("Level (dB)")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=170, bbox_inches="tight")
    plt.close(fig)


def write_csv(rows: list[dict[str, float]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=Path(__file__).resolve().parents[1] / "results")
    parser.add_argument("--reflection-order", type=int, default=2)
    parser.add_argument("--frequency", type=float, default=500.0,
                        help="Frequency used for the room-field and moving-source plots")
    args = parser.parse_args()

    if args.reflection_order < 0 or args.reflection_order > 4:
        parser.error("--reflection-order must be between 0 and 4")
    if args.frequency <= 0:
        parser.error("--frequency must be greater than zero")

    room = Room(max_reflection_order=args.reflection_order)
    geometry = Geometry()
    rng = np.random.default_rng(20261207)
    frequencies = np.geomspace(100.0, 8000.0, 28)

    sweep = run_frequency_sweep(room, geometry, rng, frequencies)
    tracking = run_moving_source_tracking(room, geometry, rng, args.frequency)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    sweep_csv = args.output_dir / "prototype02_frequency_sweep.csv"
    tracking_csv = args.output_dir / "prototype02_moving_source_tracking.csv"
    room_png = args.output_dir / "prototype02_room_field.png"
    summary_png = args.output_dir / "prototype02_frequency_and_tracking.png"
    write_csv(sweep, sweep_csv)
    write_csv(tracking, tracking_csv)
    plot_room_fields(room, geometry, args.frequency, room_png)
    plot_sweep_and_tracking(sweep, tracking, summary_png)

    suppression_values = np.array([r["suppression_reduction_db"] for r in sweep])
    target_values = np.array([r["secondary_field_relative_to_desired_db"] for r in sweep])
    tracking_values = np.array([r["suppression_reduction_db"] for r in tracking])
    print("Prototype 02 — Active acoustic room-control simulation")
    print(f"Room: {room.dimensions} m; image-source reflection order: {room.max_reflection_order}")
    print(f"Frequency sweep: {frequencies.size} points from {frequencies.min():.0f} to {frequencies.max():.0f} Hz")
    operating_band = frequencies <= 600.0
    print(f"Median suppression-zone reduction across full sweep: {np.median(suppression_values):.2f} dB")
    print(f"Best suppression-zone reduction: {np.max(suppression_values):.2f} dB at {frequencies[np.argmax(suppression_values)]:.0f} Hz")
    print(f"Median suppression-zone reduction from 100-600 Hz: {np.median(suppression_values[operating_band]):.2f} dB")
    print(f"Median secondary field / desired-source level in target zone from 100-600 Hz: {np.median(target_values[operating_band]):.2f} dB")
    print(f"Median secondary field / desired-source level in target zone across full sweep: {np.median(target_values):.2f} dB")
    print(f"Moving-source median suppression reduction: {np.median(tracking_values):.2f} dB")
    print(f"Outputs: {sweep_csv}, {tracking_csv}, {room_png}, {summary_png}")
    print("Caution: simulated results only; no physical room or loudspeaker measurements were made.")


if __name__ == "__main__":
    main()
