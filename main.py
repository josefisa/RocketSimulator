import pygame
import pandas as pd
import despegue
import inspect
import numpy as np
import matplotlib.pyplot as plt
from projectile import simula_projectile_motion, plot_rocket_trajectory
from animation import animate_trajectory

ini_parameters = despegue.ParametrosCohete()

simulator = despegue.SimuladorCohete(params=ini_parameters)
solutions = simulator.simula()
full_solution = simula_projectile_motion(solutions, ini_parameters, dt=0.1)

fig2 = plot_rocket_trajectory(full_solution, solutions)
plt.show()

''' Animaciòn guardada en GIF'''
fig_anim, anim = animate_trajectory(full_solution, solutions)
plt.show()
#fig_anim, anim = animate_rocket_trajectory(full_solution, solutions, save_path='rocket_flight.gif')