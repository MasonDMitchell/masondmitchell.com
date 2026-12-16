---
slug: simulated-backprojection
title: Simulated RADAR Pulse & Backprojection Imaging with Generic Targets
date: 2021-01-10
category: Independent Projects
tags: Python, Simulation, Drones, SAR
cover: 2281de_fc34258be79449728c1ee2fd86fd9d4a~mv2.gif
summary: A simple RADAR simulator for testing SAR imaging, modeled on a PulsON 440 mounted to a drone.
---
This project is a very simple RADAR simulation tool designed for basic SAR imaging testing. Due to the simple nature of the RADAR simulation, methods such as fourier backprojection may not work, however they haven't been tested. The simulated RADAR was modeled from a PulsON 440 RADAR module, mounted to a drone, looking at trihedral corner reflectors in empty space. However, the code is object oriented in nature, and could allow for any of those parameters to be easily changed.

The RADAR simulation is able to calculate the power return, and place it in a set of rangebins which can be fully customized in resolution and count within the Radar Data class. It takes in any size list of targets, their positions, and RCS based on the operating frequency. To calculate the RCS, the ideal equation is used for a trihedral corner reflector. This equation assumes that the RADAR is facing the corner reflector, and that the corner reflector is facing the RADAR at all samples.

@img 2281de_fc34258be79449728c1ee2fd86fd9d4a~mv2.gif |
@img 2281de_e1b9f91941bb4b17b2cfdcc0a73b0904~mv2.png |
@img 2281de_3a83d44256cf41fe8f1e3d9ced891e98~mv2.png |
