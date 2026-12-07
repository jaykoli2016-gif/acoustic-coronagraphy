#!/usr/bin/env python3
"""Roman-inspired, single-frequency active acoustic field-control simulation.

This is a deliberately simplified free-field, steady-state phasor model.
It demonstrates model-based control of a dominant interferer in a selected
suppression zone while penalizing control energy in a separate target zone.

It is NOT a room-acoustics simulator or a real-time active-noise-control system.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle


def rms(values: np.ndarray) -> float:
    """Root-mean-square magnitude for real or complex samples."""
    return float(np.sqrt(np.mean(np.abs(values) ** 2)))


def green_function(
    source_xy: np.ndarray,
    receiver_xy: np.ndarray,
    wavenumber: float,
) -> np.ndarray:
    """Free-field monopole transfer term exp(-j*k*r)/r for a planar geometry."""
    distances = np.linalg.norm(receiver_xy - source_xy[None, :], axis=1)
    distances = np.maximum(distances, 0.05)  # avoid a singularity at the source
    return np.exp(-1j * wavenumber * distances) / distances


def make_zone(
    center: tuple[float, float],
    width: float,
    height: float,
    nx: int = 7,
    ny: int = 5,
) -> np.ndarray:
    """Create a rectangular grid of control or evaluation points."""
    x_values = np.linspace(center[0] - width / 2, center[0] + width / 2, nx)
    y_values = np.linspace(center[1] - height / 2, center[1] + height / 2, ny)
    xx, yy = np.meshgrid(x_values, y_values)
    return np.column_stack((xx.ravel(), yy.ravel()))


def transfer_matrix(
    source_positions: np.ndarray,
    receiver_positions: np.ndarray,
    wavenumber: float,
) -> np.ndarray:
    """Return the complex transfer matrix from secondary sources to receivers."""
    return np.column_stack(
        [
            green_function(source, receiver_positions, wavenumber)
            for source in source_positions
        ]
    )


def conjugate_gradient(
    matrix: np.ndarray,
    rhs: np.ndarray,
    max_iterations: int = 200,
    relative_tolerance: float = 1e-10,
) -> tuple[np.ndarray, list[float]]:
    """Solve a Hermitian positive-definite system using complex conjugate gradient."""
    solution = np.zeros(rhs.shape, dtype=np.complex128)
    residual = rhs - matrix @ solution
    direction = residual.copy()
    residual_energy = float(np.vdot(residual, residual).real)
    initial_energy = max(residual_energy, 1e-30)
    history = [residual_energy]

    for _ in range(max_iterations):
        matrix_direction = matrix @ direction
        denominator = float(np.vdot(direction, matrix_direction).real)
        if denominator <= 1e-30:
            break

        step = residual_energy / denominator
        solution = solution + step * direction
        new_residual = residual - step * matrix_direction
        new_energy = float(np.vdot(new_residual, new_residual).real)
        history.append(new_energy)

        if np.sqrt(new_energy) <= relative_tolerance * np.sqrt(initial_energy):
            break

        beta = new_energy / max(residual_energy, 1e-30)
        direction = new_residual + beta * direction
        residual = new_residual
        residual_energy = new_energy

    return solution, history


def solve_secondary_sources(
    interference_at_suppression: np.ndarray,
    transfer_suppression: np.ndarray,
    transfer_target: np.ndarray,
    effort_weight: float,
    target_weight: float,
) -> tuple[np.ndarray, list[float]]:
    """Find secondary-source phasors with target-zone and effort penalties.

    Objective:
        ||G_s u + p_i,s||^2
        + effort_weight * ||u||^2
        + target_weight * ||G_t u||^2

    The first term suppresses the interferer in the suppression zone.
    The second limits secondary-source drive effort.
    The third discourages the controller from disturbing the target zone.
    """
    n_secondary = transfer_suppression.shape[1]
    identity = np.eye(n_secondary, dtype=np.complex128)

    design_matrix = np.vstack(
        (
            transfer_suppression,
            np.sqrt(effort_weight) * identity,
            np.sqrt(target_weight) * transfer_target,
        )
    )
    desired_response = np.concatenate(
        (
            -interference_at_suppression,
            np.zeros(n_secondary, dtype=np.complex128),
            np.zeros(transfer_target.shape[0], dtype=np.complex128),
        )
    )

    normal_matrix = design_matrix.conj().T @ design_matrix
    normal_rhs = design_matrix.conj().T @ desired_response
    return conjugate_gradient(normal_matrix, normal_rhs)


def db_relative(field: np.ndarray, reference: float, floor_db: float) -> np.ndarray:
    """Magnitude in dB relative to a common reference level."""
    floor_ratio = 10.0 ** (floor_db / 20.0)
    return 20.0 * np.log10(np.maximum(np.abs(field) / reference, floor_ratio))


def add_zone_outline(
    axis: plt.Axes,
    center: tuple[float, float],
    width: float,
    height: float,
    label: str,
) -> None:
    """Draw a zone boundary on a field plot."""
    axis.add_patch(
        Rectangle(
            (center[0] - width / 2, center[1] - height / 2),
            width,
            height,
            fill=False,
            linewidth=1.5,
            label=label,
        )
    )


def run_simulation(frequency_hz: float, output_path: Path) -> dict[str, float]:
    """Run the single-tone simulation and save a four-panel diagnostic figure."""
    speed_of_sound = 343.0
    wavenumber = 2.0 * np.pi * frequency_hz / speed_of_sound

    # One dominant interferer and one desired source.
    interferer_xy = np.array([-3.5, -1.2])
    desired_xy = np.array([-3.5, 1.5])

    # Eight secondary monopole sources form a vertical control array.
    secondary_xy = np.column_stack(
        (
            np.full(8, 0.35),
            np.linspace(-2.5, 0.0, 8),
        )
    )

    suppression_center = (2.2, -1.2)
    target_center = (2.2, 1.5)
    zone_width = 0.9
    zone_height = 0.7

    suppression_points = make_zone(
        suppression_center, zone_width, zone_height
    )
    target_points = make_zone(target_center, zone_width, zone_height)

    transfer_suppression = transfer_matrix(
        secondary_xy, suppression_points, wavenumber
    )
    transfer_target = transfer_matrix(
        secondary_xy, target_points, wavenumber
    )
    interference_suppression = green_function(
        interferer_xy, suppression_points, wavenumber
    )
    desired_target = green_function(
        desired_xy, target_points, wavenumber
    )

    # Regularization weights are dimensionless for this normalized model.
    effort_weight = 0.03
    target_weight = 5.0

    secondary_drive, optimizer_history = solve_secondary_sources(
        interference_suppression,
        transfer_suppression,
        transfer_target,
        effort_weight,
        target_weight,
    )

    interference_after_suppression = (
        interference_suppression + transfer_suppression @ secondary_drive
    )
    secondary_at_target = transfer_target @ secondary_drive

    suppression_before_rms = rms(interference_suppression)
    suppression_after_rms = rms(interference_after_suppression)
    target_rms = rms(desired_target)
    target_disturbance_rms = rms(secondary_at_target)

    suppression_db = 20.0 * np.log10(
        suppression_before_rms / max(suppression_after_rms, 1e-15)
    )
    target_disturbance_db = 20.0 * np.log10(
        max(target_disturbance_rms, 1e-15) / max(target_rms, 1e-15)
    )

    # Evaluate a horizontal 2D slice of the simplified free-field model.
    x_values = np.linspace(-4.5, 4.5, 220)
    y_values = np.linspace(-3.5, 3.5, 180)
    xx, yy = np.meshgrid(x_values, y_values)
    field_points = np.column_stack((xx.ravel(), yy.ravel()))

    interference_field = green_function(
        interferer_xy, field_points, wavenumber
    )
    desired_field = green_function(desired_xy, field_points, wavenumber)
    secondary_transfer_field = transfer_matrix(
        secondary_xy, field_points, wavenumber
    )
    secondary_field = secondary_transfer_field @ secondary_drive

    uncontrolled_interference = interference_field.reshape(xx.shape)
    controlled_interference = (
        interference_field + secondary_field
    ).reshape(xx.shape)
    total_field_after_control = (
        desired_field + interference_field + secondary_field
    ).reshape(xx.shape)

    reference_level = float(np.max(np.abs(uncontrolled_interference)))
    floor_db = -45.0

    figure, axes = plt.subplots(2, 2, figsize=(15, 10))
    field_panels = [
        (
            axes[0, 0],
            uncontrolled_interference,
            "Interference field — uncontrolled",
        ),
        (
            axes[0, 1],
            controlled_interference,
            "Interference field — after active control",
        ),
        (
            axes[1, 0],
            total_field_after_control,
            "Total field after control (target + interference)",
        ),
    ]

    for axis, field, title in field_panels:
        image = axis.imshow(
            db_relative(field, reference_level, floor_db),
            extent=(
                x_values.min(),
                x_values.max(),
                y_values.min(),
                y_values.max(),
            ),
            origin="lower",
            aspect="equal",
            vmin=floor_db,
            vmax=5.0,
        )
        axis.set_title(title)
        axis.set_xlabel("x position (m)")
        axis.set_ylabel("y position (m)")
        add_zone_outline(
            axis,
            suppression_center,
            zone_width,
            zone_height,
            "Suppression zone",
        )
        add_zone_outline(
            axis,
            target_center,
            zone_width,
            zone_height,
            "Target-preservation zone",
        )
        axis.plot(
            interferer_xy[0],
            interferer_xy[1],
            marker="x",
            markersize=9,
            linestyle="none",
            label="Interferer",
        )
        axis.plot(
            desired_xy[0],
            desired_xy[1],
            marker="*",
            markersize=11,
            linestyle="none",
            label="Desired source",
        )
        axis.plot(
            secondary_xy[:, 0],
            secondary_xy[:, 1],
            marker="^",
            markersize=6,
            linestyle="none",
            label="Secondary sources",
        )
        figure.colorbar(
            image,
            ax=axis,
            label="Relative pressure magnitude (dB)",
        )

    axes[0, 0].legend(loc="upper right", fontsize=8)

    optimizer_axis = axes[1, 1]
    optimizer_axis.semilogy(
        np.arange(len(optimizer_history)),
        np.maximum(optimizer_history, 1e-16),
        marker="o",
        markersize=4,
    )
    optimizer_axis.set_title("Model-based optimizer convergence")
    optimizer_axis.set_xlabel("Conjugate-gradient iteration")
    optimizer_axis.set_ylabel("Squared optimization residual")
    optimizer_axis.grid(True, which="both", alpha=0.3)
    optimizer_axis.text(
        0.04,
        0.05,
        (
            f"Frequency: {frequency_hz:.0f} Hz\n"
            f"Suppression-zone reduction: {suppression_db:.1f} dB\n"
            f"Control at target zone / desired field: {target_disturbance_db:.1f} dB"
        ),
        transform=optimizer_axis.transAxes,
        verticalalignment="bottom",
    )

    figure.suptitle(
        "Acoustic Coronagraphy — Active Field-Control Concept Simulation",
        fontsize=15,
    )
    figure.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(figure)

    return {
        "frequency_hz": frequency_hz,
        "suppression_zone_reduction_db": suppression_db,
        "secondary_field_at_target_relative_to_desired_db": target_disturbance_db,
        "maximum_secondary_drive_magnitude": float(np.max(np.abs(secondary_drive))),
        "optimizer_iterations": float(len(optimizer_history) - 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run a Roman-inspired single-frequency acoustic field-control simulation."
    )
    parser.add_argument(
        "--frequency",
        type=float,
        default=500.0,
        help="Test frequency in Hz (default: 500).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Path for the output diagnostic figure (default name follows the selected frequency).",
    )
    args = parser.parse_args()

    if args.frequency <= 0:
        parser.error("--frequency must be greater than zero.")

    output_path = args.output
    if output_path is None:
        output_path = (
            Path(__file__).resolve().parents[1]
            / "results"
            / f"active_acoustic_control_{args.frequency:g}hz.png"
        )

    metrics = run_simulation(args.frequency, output_path)
    print("Acoustic Coronagraphy — active field-control concept simulation")
    print("Model: single-frequency, steady-state, free-field phasor approximation")
    print(f"Frequency: {metrics['frequency_hz']:.1f} Hz")
    print(
        "Suppression-zone interference reduction: "
        f"{metrics['suppression_zone_reduction_db']:.2f} dB"
    )
    print(
        "Secondary field at target zone relative to desired field: "
        f"{metrics['secondary_field_at_target_relative_to_desired_db']:.2f} dB"
    )
    print(
        "Maximum secondary drive magnitude (normalized units): "
        f"{metrics['maximum_secondary_drive_magnitude']:.4f}"
    )
    print(f"Optimizer iterations: {int(metrics['optimizer_iterations'])}")
    print(f"Figure saved to: {output_path}")
    print()
    print(
        "Caution: these are idealized simulation results, not measured room-acoustic "
        "performance. The model does not include reflections, reverberation, "
        "loudspeaker directivity, actuator limits, broadband signals, or real-time latency."
    )


if __name__ == "__main__":
    main()
