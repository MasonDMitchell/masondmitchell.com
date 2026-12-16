---
slug: mpcc-time-optimal-trajectories-untrustworthy-gates
title: MPCC for Time-Optimal Trajectories Given Untrustworthy Gate Locations
date: 2026-12-02
category: Coursework
tags: Drones, Trajectory Optimization, Simulation
cover: images/mpcc/min-snap-trajectories.jpg
---
The goal of this project was to fly a quadrotor through a course of gates as quickly as possible while respecting the drone's dynamics and control limits. The catch is that the gate locations can't be trusted. Before flight we only know a region that each gate sits in, plus a larger region that reveals the gate's true position once the drone reaches it, a rough stand-in for a perception stack. That means flying near the dynamic limits while solving near-optimal trajectories online. This was a team project with Shahnaz Mohideen and Paul Rizzo for MEAM 5170 at Penn, and all flights were in simulation.

@placeholder-video images/mpcc/sim-flight.jpg | Simulated flight through the gate course. A video of the flight is coming soon.

## My part: time-optimal trajectories with shared observation points

I wrote the trajectory optimizer, in Python using Drake's IPOPT interface. Each segment of the path is a 7th-order polynomial per axis, so the trajectory is smooth through snap. Instead of planning for one guessed gate position, the optimizer samples many possible gate locations and plans a trajectory for every sample at once. All samples share a single observation point before each gate, where position, velocity, acceleration and jerk must match across samples. The drone can fly one common path up to the observation point, see where the gate really is, and continue on the branch that fits.

@img images/mpcc/shared-observation-points.jpg | Sampled gate locations branching from shared observation points.

The optimizer minimizes total segment time plus a weighted snap cost, summed over all samples. Its decision variables are the polynomial coefficients, the segment durations and the shared observation states. The constraints are:

- start and end at rest
- pass through start, observation point, sampled gate and on to the end, in order
- continuous derivatives up to fourth order between segments
- matching observation states (derivatives 0 to 4) across all samples
- each observation point within a radius r of the nominal gate
- limits on velocity, acceleration and jerk
- positive thrust and a maximum tilt angle
- a minimum duration for every segment

My optimizer also runs online: once the drone reaches an observation region and the true gate location is revealed, it replans the trajectory to the gate's true position.

@img images/mpcc/online-replanning.jpg | Replanning online once the true gate location is revealed.

## Tracking with MPCC

My teammates built the tracking controller using Model Predictive Contouring Control (MPCC), which maximizes progress along a path within a time horizon while tracking the path's shape. We added a Gaussian cost around the gate positions so the drone follows the path closely enough to pass through each gate.

@img images/mpcc/poster-trajectory-and-pipeline.jpg | How the course is flown: time-optimal trajectory with observation points, tracked by MPCC.

## Results

MPCC reached the gates in close to optimal time regardless of where the gates turned out to be.

<table>
<thead><tr><th>Gate</th><th>Optimal time (s)</th><th>Actual time (s)</th></tr></thead>
<tbody>
<tr><td>1</td><td>2.45</td><td>2.46</td></tr>
<tr><td>2</td><td>7.39</td><td>7.75</td></tr>
<tr><td>3</td><td>11.35</td><td>11.99</td></tr>
<tr><td>4</td><td>16.55</td><td>17.65</td></tr>
<tr><td>5</td><td>20.72</td><td>20.80</td></tr>
<tr><td>6</td><td>24.25</td><td>24.31</td></tr>
</tbody>
</table>

We also tested how the size of the observation region affects flight time. As the region grows, the plan approaches the time-optimal spline that knows every gate in advance. Times below are relative to that spline.

<table>
<thead><tr><th>Observation radius</th><th>Gate 1 (s)</th><th>Gate 3 (s)</th><th>Gate 5 (s)</th><th>Δt (s)</th></tr></thead>
<tbody>
<tr><td>Optimal spline</td><td>6.79</td><td>15.39</td><td>22.28</td><td>—</td></tr>
<tr><td>2 m</td><td>+1.31</td><td>+3.62</td><td>+4.05</td><td>+2.99</td></tr>
<tr><td>3 m</td><td>+0.45</td><td>+0.53</td><td>+0.57</td><td>+0.52</td></tr>
<tr><td>4 m</td><td>+0.53</td><td>+0.57</td><td>+0.05</td><td>+0.08</td></tr>
<tr><td>5 m</td><td>+0.13</td><td>−0.01</td><td>−0.11</td><td>−0.00</td></tr>
</tbody>
</table>

The observation states settle as the number of sampled gate courses grows. Differences are measured against 40 samples, over 6 gates.

<table>
<thead><tr><th>Samples N</th><th>Δ position (m)</th><th>Δ velocity (m/s)</th><th>Δ acceleration (m/s²)</th></tr></thead>
<tbody>
<tr><td>1</td><td>2.04</td><td>0.49</td><td>2.28</td></tr>
<tr><td>5</td><td>0.45</td><td>0.77</td><td>1.29</td></tr>
<tr><td>10</td><td>0.22</td><td>0.33</td><td>0.86</td></tr>
<tr><td>20</td><td>0.21</td><td>0.28</td><td>1.05</td></tr>
<tr><td>40</td><td>ref</td><td>ref</td><td>ref</td></tr>
</tbody>
</table>

## Future work

- How do the observation points and path time change with adversarial samples?
- How does the size of the observation region affect MPCC's ability to reach the observed gate?
- How does path time change as the gate uncertainty region grows?

[See the full poster (PDF)](files/mpcc-poster.pdf)

Reference: A. Romero, S. Sun, P. Foehn, and D. Scaramuzza, "Model Predictive Contouring Control for Time-Optimal Quadrotor Flight," IEEE Transactions on Robotics, 2022.
