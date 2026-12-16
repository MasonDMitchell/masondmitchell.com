---
slug: real-time-magnetic-sensing-for-soft-3-dof-continuum-robots
title: Real-Time Magnetic Sensing for Soft 3-DoF Continuum Robots
date: 2023-06-01
category: Research
tags: Robots
cover: 2281de_7adf3b7b6cf44cff894037d7c8d3f2b5~mv2.png
summary: A magnetic sensor for estimating the 3-DoF pose of a soft origami continuum robot in real time.
---
Designing accurate and real time sensing systems for continuum robots is difficult because of their high degrees of freedom. [This paper](https://digital.wpi.edu/downloads/794081609) proposes a magnetic field sensing solution for 3-DoF pose estimation of soft continuum robots. We investigated our sensor inside an origami continuum robot, capable of 3-DoF constant curvature motion. Using motion capture, we validate our sensing solution in this system, and we measure sensing errors of less than 1.6mm. Our experiments also demonstrate the sensor’s accuracy during external object contact and unmodeled shape deformation. This application uses a custom high speed particle filter that runs in excess of 2 kHz, allowing this system to be applicable for real time feedback control of continuum robots.

@video 2281de_5a5d7fbf8fa54dccb551feed03741e4d 1080p
@img 2281de_7adf3b7b6cf44cff894037d7c8d3f2b5~mv2.png | Figure 1: Soft origami continuum robot with embedded magnet and Hall effect sensor for 3-DoF pose estimation.
@img 2281de_cd26ea7267b548b3bdaa0cdd784c540e~mv2.png | Figure 2: Helical Path Experiment Position data collected from the helical path experiment. This plot shows the error of the filtered Hall-effect sensor and the internal encoders when compared to external motion capture readings.
@img 2281de_083c0fe47d7246f3af1e4f2f3d9fb279~mv2.png | Figure 3: Collision Detection Experiment Depicts the x, y, and z position of the continuum robot’s tip according to different measurements, along with the error in sensor and encoder measurements, as the robot followed an obstructed helical path.
