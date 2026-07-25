# Need-Priority-Based Altitude Control System

*(Türkçe için bkz. [README.tr.md](README.tr.md))*

## Overview
This project simulates a PID-controlled aerial vehicle that holds a target altitude, while also monitoring its own internal "health" state — battery level and motor temperature — and autonomously re-prioritizing its objective when a critical threshold is crossed. The design is inspired by how living systems shift priority toward an unmet need (e.g., survival) over a previously held goal.

## Control Architecture

### Base layer: PID altitude control
A standard Proportional-Integral-Derivative (PID) controller tracks altitude error and computes the required thrust:
- **P (Proportional):** reacts to the current altitude error.
- **D (Derivative):** dampens the response based on vertical velocity, preventing oscillation.
- **I (Integral):** eliminates steady-state error caused by a constant disturbance (simulated wind).

Gains were tuned empirically (Kp=0.5, Kd=1.0, Ki=0.02) by observing overshoot and settling time across multiple trial values — a smaller Ki (0.02) produced both smaller overshoot and faster settling than a larger one (0.05), illustrating that "more aggressive gain" is not always better.

### Need Layer 1 — Battery (goal-switching)
When battery drops below a critical threshold, the vehicle's target altitude switches from 10m to 0m (safe landing). The integral term is reset at the moment of switching to prevent windup-driven overshoot from the previous goal.

### Need Layer 2 — Temperature (capacity-limiting)
Thrust generates heat; heat passively dissipates over time. If temperature exceeds a critical threshold, the system caps the maximum allowable thrust — regardless of what the PID controller "wants." This models a hardware constraint overriding software intent, distinct from the goal-switching behavior of the battery layer.

### Safety shutdown
Once the vehicle is safely grounded and its current target is 0 (i.e., landing was the goal), the motor fully shuts off, preventing pointless battery drain and heat generation.

## Results

**Normal scenario (mass = 1.0):**
- Vehicle climbs to 10m, settles with the tuned PID controller.
- Around t≈15-16s, battery crosses the critical threshold; the vehicle switches to landing mode and lands smoothly by t≈19s.
- Temperature stays well within safe limits (peaks ~27°, critical threshold is 80°) — the thermal layer never triggers.

**Stress test (mass = 3.0, `HEAVY_LOAD_TEST = True`):**
- The 3x heavier vehicle requires far more thrust to hover, causing temperature to cross the critical threshold within ~2 seconds.
- Thrust limiting caps available thrust below what's needed to counteract gravity — the vehicle cannot sustain altitude and lands almost immediately (~3s).
- This reveals a realistic finding: for this motor/thermal profile, a 3x mass increase makes sustained flight physically infeasible — a legitimate design conclusion, not a bug.

## Tools Used
- Python 3 + Matplotlib

## Files
- `need_priority_altitude_control_en.py` / `need_priority_altitude_control_tr.py` — full simulation (English/Turkish comments). Toggle `HEAVY_LOAD_TEST` / `AGIR_YUK_TESTI` at the top to switch between scenarios.
- `plots_normal/` — altitude, battery, and temperature plots for the normal scenario
- `plots_stress_test/` — altitude, battery, and temperature plots for the stress test scenario
