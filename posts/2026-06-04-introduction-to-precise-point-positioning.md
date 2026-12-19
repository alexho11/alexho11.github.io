---
layout: post
title: "An Introduction to Precise Point Positioning (PPP)"
date: 2026-06-04
excerpt: "An overview of the principles behind Precise Point Positioning (PPP), the observation models, and how we estimate centimeter-level coordinates using carrier-phase measurements and global correction products."
categories: gnss positioning
---

Precise Point Positioning (PPP) is a GNSS positioning method that calculates centimeter-level coordinates using a single dual-frequency GNSS receiver. Unlike differential methods such as Real-Time Kinematic (RTK), which require a nearby base station with known coordinates, PPP uses precise satellite orbits and clock correction products (provided by services like the International GNSS Service - IGS) to solve for the receiver's position globally.

In this post, we will walk through the mathematical foundation of PPP, the observation equations, and how a basic Least Squares algorithm is used to estimate coordinates.

---

## 1. GNSS Observation Models

To achieve centimeter-level accuracy, PPP utilizes both **code pseudorange** ($P$) and **carrier-phase** ($\Phi$) measurements. The basic observation equations for a satellite $s$ and a receiver $r$ on frequency band $i$ can be written as:

### Code Pseudorange Equation
$$P_i = \rho + c(\Delta t_r - \Delta t^s) + T + I_i + \text{d}M_{P,i} + \epsilon_{P,i}$$

### Carrier-Phase Equation
$$\Phi_i = \rho + c(\Delta t_r - \Delta t^s) + T - I_i + \lambda_i N_i + \text{d}M_{\Phi,i} + \epsilon_{\Phi,i}$$

Where:
*   $\rho$ is the geometric distance between the satellite and receiver antennas:
    $$\rho = \sqrt{(x - x^s)^2 + (y - y^s)^2 + (z - z^s)^2}$$
*   $c$ is the speed of light in a vacuum.
*   $\Delta t_r$ is the receiver clock offset.
*   $\Delta t^s$ is the satellite clock offset (corrected using precise IGS clock files).
*   $T$ is the tropospheric delay along the line-of-sight.
*   $I_i$ is the ionospheric delay on frequency $i$. Note that the ionosphere accelerates the carrier phase (hence the minus sign) but delays the code pseudorange.
*   $\lambda_i$ is the signal wavelength on frequency $i$.
*   $N_i$ is the integer carrier-phase ambiguity.
*   $\text{d}M$ represents multipath effects.
*   $\epsilon$ represents receiver noise.

---

## 2. Eliminating the Ionosphere: The Ionosphere-Free (IF) Combination

Because the ionosphere is a dispersive medium for radio waves, its first-order delay is inversely proportional to the square of the frequency ($I_i \propto 1/f_i^2$). By combining measurements from two different frequencies ($f_1$ and $f_2$), we can eliminate more than 99% of the ionospheric error:

$$P_{IF} = \frac{f_1^2 P_1 - f_2^2 P_2}{f_1^2 - f_2^2}$$

$$\Phi_{IF} = \frac{f_1^2 \Phi_1 - f_2^2 \Phi_2}{f_1^2 - f_2^2}$$

This reduces the estimation burden, but comes at the cost of amplifying the measurement noise by a factor of roughly three.

---

## 3. The State Estimation Vector

In a typical PPP Kalman filter, the state vector $\mathbf{x}$ is updated at each epoch. The vector commonly includes:

$$\mathbf{x} = \begin{bmatrix} x \\ y \\ z \\ c\Delta t_r \\ T_{zwd} \\ N_{IF, 1} \\ \vdots \\ N_{IF, n} \end{bmatrix}$$

Where:
*   $x, y, z$ are the receiver coordinates.
*   $c\Delta t_r$ is the receiver clock bias.
*   $T_{zwd}$ is the tropospheric Zenith Wet Delay (modeled as a random walk process).
*   $N_{IF, i}$ are the float carrier phase ambiguities for each satellite.

---

## 4. Estimating Position via Least Squares (Python Example)

Below is a Python demonstration of a single-epoch Standard Point Positioning (SPP) Least Squares solver. It takes pseudoranges and satellite coordinates as inputs and iterates to find the receiver's $(x, y, z)$ position and clock bias $dt$.

```python
import numpy as np

def estimate_position(sat_positions, pseudoranges, initial_guess=None):
    """
    Estimates receiver position and clock bias using Ordinary Least Squares (OLS).
    
    sat_positions: Nx3 array of satellite coordinates [X_s, Y_s, Z_s] (meters)
    pseudoranges: N-element array of observed code measurements (meters)
    initial_guess: 4-element array [X, Y, Z, c*dt] or None
    """
    n_sats = len(pseudoranges)
    if n_sats < 4:
        raise ValueError("At least 4 satellites are required for 3D positioning.")
        
    # State: [x_r, y_r, z_r, c*dt_r]
    x = np.zeros(4) if initial_guess is None else np.array(initial_guess)
    
    max_iterations = 10
    tolerance = 1e-4 # Stop when coordinate update is less than 0.1 mm
    
    for iteration in range(max_iterations):
        # Design matrix G and residual vector dy
        G = np.zeros((n_sats, 4))
        dy = np.zeros(n_sats)
        
        for i in range(n_sats):
            # Geometric distance calculation
            dx = x[0] - sat_positions[i, 0]
            dy_coord = x[1] - sat_positions[i, 1]
            dz = x[2] - sat_positions[i, 2]
            rho = np.sqrt(dx**2 + dy_coord**2 + dz**2)
            
            # Predicted pseudorange: geometric range + receiver clock bias
            predicted_pr = rho + x[3]
            
            # Residual: observed minus computed
            dy[i] = pseudoranges[i] - predicted_pr
            
            # Partial derivatives (Jacobian row)
            G[i, 0] = dx / rho
            G[i, 1] = dy_coord / rho
            G[i, 2] = dz / rho
            G[i, 3] = 1.0 # Derivative with respect to receiver clock bias
            
        # Least Squares update: dx = (G^T * G)^(-1) * G^T * dy
        dx_update = np.linalg.inv(G.T @ G) @ G.T @ dy
        
        # Apply update
        x += dx_update
        
        # Check convergence
        coord_change = np.linalg.norm(dx_update[:3])
        print(f"Iteration {iteration+1}: update magnitude = {coord_change:.5f} m")
        if coord_change < tolerance:
            break
            
    return x[:3], x[3] / 299792458.0 # coordinates (m), clock bias (seconds)

# Example run with 4 satellites:
sats = np.array([
    [15600000.0,  7540000.0, 20140000.0],
    [18700000.0, -2300000.0, 18600000.0],
    [12400000.0, 15300000.0, 17200000.0],
    [19100000.0, 12200000.0, 13400000.0]
])
# Fake receiver location: [4100000, 3400000, 3900000] with clock bias
ranges = np.array([22534561.2, 21987542.8, 20120531.5, 20456123.1])

pos, dt = estimate_position(sats, ranges)
print(f"\nEstimated Receiver Position: {pos}")
print(f"Estimated Receiver Clock Bias: {dt * 1e6:.3f} microseconds")
```

---

## 5. Summary

Precise Point Positioning leverages precise global correction streams and carrier-phase measurements to calculate millimeter to centimeter coordinates globally. While RTK yields rapid centimeter-level convergence, PPP is highly praised for its infrastructure simplicity since it operates autonomously with a single receiver. 

In future posts, we will discuss **Ambiguity Resolution (PPP-AR)**, which addresses how we resolve the integer carrier-phase ambiguities ($N_i$) to speed up convergence times from 30 minutes down to just a few minutes.
