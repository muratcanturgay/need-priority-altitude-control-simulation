"""
Need-Priority-Based Altitude Control System Simulation
PID controller + battery (goal-switching) + temperature (capacity-limiting) layers

Scenario: An aerial vehicle is trying to hold a target altitude. Beyond tracking
altitude error, the system also monitors its own "health" state (battery, motor
temperature) and can autonomously re-prioritize its objective when needed - similar
to how a living organism prioritizes an unmet need over its current goal.

Usage: Toggle HEAVY_LOAD_TEST below (True/False) to run either scenario (normal
flight / stress test).
"""

import matplotlib.pyplot as plt

# =========================================================
# SCENARIO SETTING: Normal flight or heavy-load stress test?
# =========================================================
HEAVY_LOAD_TEST = False   # Set True for a 3x heavier vehicle (stress test)

# --- Physical constants ---
dt = 0.1
mass = 3.0 if HEAVY_LOAD_TEST else 1.0
gravity = 9.8
wind = -0.5

# --- PID controller gains (empirically tuned, see README) ---
target_altitude = 10.0
Kp = 0.5
Kd = 1.0
Ki = 0.02

# --- Battery (Need Layer 1: switches the goal) ---
battery = 100.0
battery_drain_rate = 0.05
battery_critical_level = 20.0

# --- Temperature (Need Layer 2: limits capacity) ---
temperature = 20.0
heating_coefficient = 0.15
cooling_coefficient = 1.5
temperature_critical = 80.0
safe_thrust_limit = 11.0

# --- Initial state ---
altitude = 0.0
velocity = 0.0
integral_error = 0.0

time_list = []
altitude_list = []
battery_list = []
temperature_list = []
mode_list = []

t = 0.0
for step in range(400):

    # --- Need-priority check: if battery is critical, switch the goal ---
    if battery < battery_critical_level:
        current_target = 0.0
        if mode_list and mode_list[-1] == "normal":
            integral_error = 0.0   # reset old integral windup on mode switch
        mode = "emergency"
    else:
        current_target = target_altitude
        mode = "normal"

    # --- PID computation ---
    error = current_target - altitude
    integral_error = integral_error + error * dt
    thrust = gravity * mass + Kp * error - Kd * velocity + Ki * integral_error

    # --- Temperature limiting: hardware constraint overrides the PID request ---
    if temperature > temperature_critical:
        thrust = min(thrust, safe_thrust_limit)

    # --- Safety: if vehicle is already on the ground and target is 0, shut off motor ---
    safely_grounded = (altitude <= 0.01 and current_target == 0.0)
    if safely_grounded:
        thrust = 0.0

    # --- Battery drain ---
    battery = battery - battery_drain_rate * abs(thrust)
    battery = max(battery, 0.0)

    # --- Temperature update (heating - cooling) ---
    temperature = temperature + heating_coefficient * abs(thrust) - cooling_coefficient
    temperature = max(temperature, 20.0)

    # --- Physics: force -> acceleration -> velocity -> altitude ---
    net_force = thrust - gravity * mass + wind
    acceleration = net_force / mass
    velocity = velocity + acceleration * dt
    altitude = altitude + velocity * dt

    # --- Ground constraint: vehicle cannot go below ground level ---
    if altitude < 0:
        altitude = 0.0
        velocity = 0.0

    time_list.append(t)
    altitude_list.append(altitude)
    battery_list.append(battery)
    temperature_list.append(temperature)
    mode_list.append(mode)
    t += dt

# =========================================================
# Print exact values at checkpoint times
# =========================================================
checkpoint_times = [2, 5, 8, 10, 15, 20, 25, 30]
for s in checkpoint_times:
    idx = int(s / dt)
    print(f"t={s}s -> Altitude={altitude_list[idx]:.2f}, "
          f"Temperature={temperature_list[idx]:.2f}, "
          f"Battery={battery_list[idx]:.2f}, Mode={mode_list[idx]}")

# =========================================================
# Plots
# =========================================================
plt.figure()
plt.plot(time_list, altitude_list, label="Vehicle Altitude")
plt.axhline(y=target_altitude, color='red', linestyle='--', label="Normal Target (10m)")
plt.xlabel("Time (s)")
plt.ylabel("Altitude (m)")
plt.title("Altitude Behavior Under Need-Priority Control")
plt.legend()
plt.grid(True)
plt.show()

plt.figure()
plt.plot(time_list, battery_list, color='orange')
plt.axhline(y=battery_critical_level, color='red', linestyle='--', label="Critical Level")
plt.xlabel("Time (s)")
plt.ylabel("Battery (%)")
plt.title("Battery Level Over Time")
plt.legend()
plt.grid(True)
plt.show()

plt.figure()
plt.plot(time_list, temperature_list, color='purple')
plt.axhline(y=temperature_critical, color='red', linestyle='--', label="Critical Level")
plt.xlabel("Time (s)")
plt.ylabel("Temperature (deg)")
plt.title("Motor Temperature Over Time")
plt.legend()
plt.grid(True)
plt.show()
