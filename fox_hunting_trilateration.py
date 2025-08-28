import marimo

__generated_with = "0.9.34"
app = marimo.App(width="medium")


@app.cell
def __():
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt
    from scipy.optimize import fsolve
    import math
    
    mo.md("""
    # Fox Hunting: Radio Transmitter Location using Time Delay of Arrival (TDOA)
    
    This notebook explains the mathematical principles behind locating a radio transmitter 
    (the "fox") using time delay of arrival measurements from three receivers.
    """)
    return math, mo, np, plt, fsolve


@app.cell
def __():
    mo.md("""
    ## Theory: Time Delay of Arrival (TDOA)
    
    When a radio transmitter broadcasts a signal, it reaches different receivers at different times
    based on the distance to each receiver. By measuring these time delays, we can calculate
    the transmitter's location using trilateration.
    
    ### Key Concepts:
    
    1. **Signal propagation**: Radio waves travel at the speed of light (c ≈ 3×10⁸ m/s)
    2. **Time delay**: If a signal takes time `t` to reach a receiver, the distance is `d = c × t`
    3. **Differential time**: We measure time differences between receivers, not absolute times
    
    ### The Mathematics:
    
    Given three receivers at positions (x₁,y₁), (x₂,y₂), (x₃,y₃) and a transmitter at (x,y):
    
    - Distance from transmitter to receiver i: `dᵢ = √[(x-xᵢ)² + (y-yᵢ)²]`
    - Time for signal to reach receiver i: `tᵢ = dᵢ/c`
    - Time difference between receivers 1 and 2: `Δt₁₂ = t₂ - t₁`
    - Distance difference: `Δd₁₂ = c × Δt₁₂ = d₂ - d₁`
    """)
    return


@app.cell
def __():
    mo.md("""
    ## Hyperbolic Navigation
    
    The key insight is that a constant time difference between two receivers defines a **hyperbola**.
    
    If `Δt₁₂ = constant`, then `d₂ - d₁ = constant`, which is the definition of a hyperbola
    with foci at the two receiver locations.
    
    With three receivers, we get two independent time differences:
    - `Δt₁₂ = t₂ - t₁` → Hyperbola 1
    - `Δt₁₃ = t₃ - t₁` → Hyperbola 2
    
    The transmitter location is at the **intersection** of these two hyperbolas.
    """)
    return


@app.cell
def __(mo):
    mo.md("""
    ## Implementation: Solving the System of Equations
    
    We need to solve this system of nonlinear equations:
    
    ```
    √[(x-x₂)² + (y-y₂)²] - √[(x-x₁)² + (y-y₁)²] = c × Δt₁₂
    √[(x-x₃)² + (y-y₃)²] - √[(x-x₁)² + (y-y₁)²] = c × Δt₁₃
    ```
    
    Let's implement this:
    """)
    return


@app.cell
def __(fsolve, np):
    def trilaterate_tdoa(receivers, time_delays, c=3e8):
        """
        Locate transmitter using TDOA trilateration
        
        Parameters:
        - receivers: list of (x, y) tuples for receiver positions
        - time_delays: list of time delays [dt12, dt13] where dt_ij = t_j - t_i
        - c: speed of light in m/s
        
        Returns:
        - (x, y) estimated transmitter position
        """
        (x1, y1), (x2, y2), (x3, y3) = receivers
        dt12, dt13 = time_delays
        
        def equations(pos):
            x, y = pos
            
            # Distances to each receiver
            d1 = np.sqrt((x - x1)**2 + (y - y1)**2)
            d2 = np.sqrt((x - x2)**2 + (y - y2)**2)
            d3 = np.sqrt((x - x3)**2 + (y - y3)**2)
            
            # TDOA equations
            eq1 = d2 - d1 - c * dt12
            eq2 = d3 - d1 - c * dt13
            
            return [eq1, eq2]
        
        # Initial guess (center of receivers)
        x_guess = np.mean([x1, x2, x3])
        y_guess = np.mean([y1, y2, y3])
        
        # Solve the system
        solution = fsolve(equations, [x_guess, y_guess])
        return solution
    
    trilaterate_tdoa
    return (trilaterate_tdoa,)


@app.cell
def __(mo):
    mo.md("""
    ## Interactive Example: Fox Hunt Scenario
    
    Let's set up a realistic fox hunting scenario with three receivers positioned around 
    a search area. You can adjust the parameters to see how the calculations work.
    """)
    return


@app.cell
def __(mo):
    # Interactive controls
    transmitter_x = mo.ui.slider(-500, 500, value=150, step=10, label="Transmitter X (m)")
    transmitter_y = mo.ui.slider(-500, 500, value=200, step=10, label="Transmitter Y (m)")
    
    mo.md(f"""
    ### Set Transmitter Position:
    {transmitter_x}
    {transmitter_y}
    """)
    return transmitter_x, transmitter_y


@app.cell
def __(mo, np, plt, transmitter_x, transmitter_y, trilaterate_tdoa):
    # Fixed receiver positions (triangular arrangement)
    receivers = [
        (0, 0),      # Receiver 1 at origin
        (400, 0),    # Receiver 2 to the east
        (200, 346)   # Receiver 3 to the north (forms equilateral triangle)
    ]
    
    # True transmitter position
    true_pos = (transmitter_x.value, transmitter_y.value)
    c = 3e8  # speed of light
    
    # Calculate true distances and time delays
    distances = []
    for rx, ry in receivers:
        dist = np.sqrt((true_pos[0] - rx)**2 + (true_pos[1] - ry)**2)
        distances.append(dist)
    
    # Time delays relative to receiver 1
    times = [d/c for d in distances]
    time_delays = [times[1] - times[0], times[2] - times[0]]  # [dt12, dt13]
    
    # Solve for transmitter position
    estimated_pos = trilaterate_tdoa(receivers, time_delays, c)
    
    # Create visualization
    fig, ax = plt.subplots(1, 1, figsize=(10, 8))
    
    # Plot receivers
    for i, (rx, ry) in enumerate(receivers):
        ax.plot(rx, ry, 'bs', markersize=12, label=f'Receiver {i+1}' if i == 0 else None)
        ax.annotate(f'R{i+1}', (rx, ry), xytext=(5, 5), textcoords='offset points')
    
    # Plot true transmitter position
    ax.plot(true_pos[0], true_pos[1], 'ro', markersize=10, label='True Transmitter')
    
    # Plot estimated transmitter position
    ax.plot(estimated_pos[0], estimated_pos[1], 'r^', markersize=10, label='Estimated Transmitter')
    
    # Draw distance lines
    for i, (rx, ry) in enumerate(receivers):
        ax.plot([true_pos[0], rx], [true_pos[1], ry], 'g--', alpha=0.5)
        # Label with distance and time
        mid_x = (true_pos[0] + rx) / 2
        mid_y = (true_pos[1] + ry) / 2
        dist_text = f'{distances[i]:.1f}m\n{times[i]*1e6:.2f}μs'
        ax.annotate(dist_text, (mid_x, mid_y), ha='center', va='center', 
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
    
    ax.set_xlabel('X Position (m)')
    ax.set_ylabel('Y Position (m)')
    ax.set_title('Fox Hunting: TDOA Trilateration')
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.axis('equal')
    
    # Calculate error
    error = np.sqrt((estimated_pos[0] - true_pos[0])**2 + (estimated_pos[1] - true_pos[1])**2)
    
    mo.md(f"""
    ### Results:
    
    **True Position**: ({true_pos[0]:.1f}m, {true_pos[1]:.1f}m)
    
    **Estimated Position**: ({estimated_pos[0]:.1f}m, {estimated_pos[1]:.1f}m)
    
    **Localization Error**: {error:.2f}m
    
    **Time Delays**:
    - Δt₁₂ (R2 - R1): {time_delays[0]*1e6:.3f} μs
    - Δt₁₃ (R3 - R1): {time_delays[1]*1e6:.3f} μs
    
    **Distance Differences**:
    - Δd₁₂: {time_delays[0]*c:.2f}m
    - Δd₁₃: {time_delays[1]*c:.2f}m
    
    {plt.show()}
    """)
    return (
        ax,
        c,
        distances,
        error,
        estimated_pos,
        fig,
        receivers,
        time_delays,
        times,
        true_pos,
    )


@app.cell
def __(mo):
    mo.md("""
    ## Key Insights and Practical Considerations
    
    ### 1. **Geometric Dilution of Precision (GDOP)**
    The accuracy of trilateration depends heavily on the geometry of the receivers:
    - **Good geometry**: Receivers form a wide triangle around the target
    - **Poor geometry**: Receivers are collinear or target is far outside the triangle
    
    ### 2. **Measurement Accuracy**
    - Time measurement accuracy directly affects position accuracy
    - 1 nanosecond timing error = ~30cm position error
    - Synchronization between receivers is critical
    
    ### 3. **Ambiguity Resolution**
    - Two hyperbolas can intersect at two points
    - Additional information (like signal strength) may be needed
    - Sometimes a third receiver measurement helps resolve ambiguity
    
    ### 4. **Real-World Challenges**
    - **Multipath**: Reflections can cause false time delays
    - **Clock synchronization**: Receivers must have synchronized clocks
    - **Noise**: Random variations in time measurements
    - **Non-line-of-sight**: Obstacles can block direct signal paths
    """)
    return


@app.cell
def __(mo, np, plt):
    mo.md("""
    ## Sensitivity Analysis: Effect of Timing Errors
    
    Let's see how small timing errors affect the position estimate:
    """)
    
    # Add some random timing errors
    timing_error_ns = mo.ui.slider(0, 10, value=1, step=0.1, label="Timing Error (nanoseconds)")
    
    mo.md(f"""
    {timing_error_ns}
    
    This shows how sensitive the system is to measurement errors.
    """)
    return (timing_error_ns,)


@app.cell
def __(mo, np, plt, timing_error_ns, trilaterate_tdoa):
    # Demonstrate sensitivity to timing errors
    receivers_sens = [(0, 0), (400, 0), (200, 346)]
    true_transmitter = (150, 200)
    c_sens = 3e8
    
    # True time delays
    true_distances_sens = []
    for rx, ry in receivers_sens:
        dist = np.sqrt((true_transmitter[0] - rx)**2 + (true_transmitter[1] - ry)**2)
        true_distances_sens.append(dist)
    
    true_times_sens = [d/c_sens for d in true_distances_sens]
    true_delays = [true_times_sens[1] - true_times_sens[0], true_times_sens[2] - true_times_sens[0]]
    
    # Add timing errors
    error_s = timing_error_ns.value * 1e-9  # convert ns to seconds
    np.random.seed(42)  # for reproducible results
    noisy_delays = [
        true_delays[0] + np.random.normal(0, error_s),
        true_delays[1] + np.random.normal(0, error_s)
    ]
    
    # Estimate position with noisy measurements
    noisy_pos = trilaterate_tdoa(receivers_sens, noisy_delays, c_sens)
    
    # Calculate position error
    pos_error = np.sqrt((noisy_pos[0] - true_transmitter[0])**2 + (noisy_pos[1] - true_transmitter[1])**2)
    
    mo.md(f"""
    **With {timing_error_ns.value:.1f}ns timing error:**
    
    - True position: ({true_transmitter[0]}m, {true_transmitter[1]}m)
    - Noisy estimate: ({noisy_pos[0]:.1f}m, {noisy_pos[1]:.1f}m)
    - Position error: {pos_error:.1f}m
    
    **Rule of thumb**: 1ns timing error ≈ 30cm position error
    """)
    return (
        c_sens,
        error_s,
        noisy_delays,
        noisy_pos,
        pos_error,
        receivers_sens,
        true_delays,
        true_distances_sens,
        true_times_sens,
        true_transmitter,
    )


@app.cell
def __(mo):
    mo.md("""
    ## Applications Beyond Fox Hunting
    
    This same TDOA trilateration technique is used in many applications:
    
    1. **GPS Systems**: Satellites provide timing references for position calculation
    2. **Cellular Networks**: Emergency services use cell tower timing for E911 location
    3. **Lightning Detection**: Weather services locate lightning strikes using radio pulses
    4. **Seismic Monitoring**: Earthquake epicenters are located using P-wave arrival times
    5. **Military/Security**: Passive location of radio emitters
    6. **Wildlife Tracking**: Locating animals with radio collars
    
    The mathematical principles remain the same across all these applications!
    """)
    return


if __name__ == "__main__":
    app.run()