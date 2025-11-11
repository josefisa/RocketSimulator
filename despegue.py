import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass
import pygame


@dataclass
class ParametrosCohete:
    # Masas (kg)
    m_payload: float = 100.0
    m_structure: float = 150.0
    m_fuel: float = 750.0

    # Propulsion parameters
    v_e: float = 3000.0  # Velocidad de salida (m/s)
    mdot: float = 10.0   # Flujo de masa (kg/s)

    # Parametros geometricos para cp y cg (m)
    l_total: float = 10.0
    l_payload: float = 1.0
    l_structure: float = 2.0
    l_fuel: float = 5.0

    # Aerodinámica
    Cd: float = 0.5      # Drag coefficient
    A: float = 2.0       # Area seccional (m²)
    rho: float = 1.225   # Densidad del aire (kg/m³)

    g0: float = 9.81     # Gravedad (m/s²)


class SimuladorCohete:
    def __init__(self, params: ParametrosCohete):
        self.params = params
        self.m0 = params.m_payload + params.m_structure + params.m_fuel # Masa inicial
        self.mf = params.m_payload + params.m_structure # Masa final

    def calcula_delta_v(self):
        """Resuelve la ecuación ideal del cohete: Δv = v_e * ln(m0/mf)"""
        return self.params.v_e * np.log(self.m0 / self.mf)

    def calcula_cg(self, fuel_mass):
        # Calcula Centros de Gravedad

        payload_cg = self.params.l_total - self.params.l_payload / 2
        structure_cg = self.params.l_total - self.params.l_payload - self.params.l_structure / 2
        fuel_cg = self.params.l_fuel / 2

        # Promedio de pesos y momentos
        total_moment = (self.params.m_payload * payload_cg +
                       self.params.m_structure * structure_cg +
                       fuel_mass * fuel_cg)
        total_mass = self.params.m_payload + self.params.m_structure + fuel_mass
        return total_moment / total_mass

    def calcula_cp(self):
        """Se asume 2/3 de la base"""
        return self.params.l_total * (2/3)

    def simula(self, dt=0.1):
        p = self.params

        # Tiempo de consumo combustible
        burn_time = p.m_fuel / p.mdot
        steps = int(burn_time / dt)

        # Inicializa vectores
        time = np.zeros(steps + 1)
        mass = np.zeros(steps + 1)
        fuel_mass = np.zeros(steps + 1)
        velocity = np.zeros(steps + 1)
        altitude = np.zeros(steps + 1)
        thrust = np.zeros(steps + 1)
        weight = np.zeros(steps + 1)
        drag = np.zeros(steps + 1)
        net_force = np.zeros(steps + 1)
        acceleration = np.zeros(steps + 1)
        cg = np.zeros(steps + 1)
        cp = np.zeros(steps + 1)
        stability_margin = np.zeros(steps + 1)

        mass[0] = self.m0
        fuel_mass[0] = p.m_fuel
        cg[0] = self.calcula_cg(fuel_mass[0])
        cp[0] = self.calcula_cp()
        stability_margin[0] = cp[0] - cg[0]

        for i in range(steps):
            time[i] = i * dt

            # Fuerzas
            thrust[i] = p.v_e * p.mdot
            weight[i] = mass[i] * p.g0
            drag[i] = 0.5 * p.Cd * p.A * p.rho * velocity[i]**2
            net_force[i] = thrust[i] - weight[i] - drag[i]

            # Acelración y velocidad
            acceleration[i] = net_force[i] / mass[i]
            velocity[i+1] = velocity[i] + acceleration[i] * dt
            altitude[i+1] = altitude[i] + velocity[i] * dt

            # Cambio de masa
            mass[i+1] = mass[i] - p.mdot * dt
            fuel_mass[i+1] = max(0, fuel_mass[i] - p.mdot * dt)

            # Cambio de CG
            cg[i+1] = self.calcula_cg(fuel_mass[i+1])
            cp[i+1] = self.calcula_cp()
            stability_margin[i+1] = cp[i+1] - cg[i+1]

        # Completa vectores
        time[-1] = steps * dt
        thrust[-1] = thrust[-2]
        weight[-1] = mass[-1] * p.g0
        drag[-1] = 0.5 * p.Cd * p.A * p.rho * velocity[-1]**2
        net_force[-1] = thrust[-1] - weight[-1] - drag[-1]
        acceleration[-1] = net_force[-1] / mass[-1]

        # Diccionario de vectores de soluciones.
        return {
            'time': time,
            'mass': mass,
            'fuel_mass': fuel_mass,
            'velocity': velocity,
            'altitude': altitude,
            'thrust': thrust,
            'weight': weight,
            'drag': drag,
            'net_force': net_force,
            'acceleration': acceleration,
            'cg': cg,
            'cp': cp,
            'stability_margin': stability_margin,
            'burn_time': burn_time,
            'delta_v': self.calcula_delta_v()
        }


    def plot_results(self, results):
        fig, axes = plt.subplots(3, 2, figsize=(14, 12))
        fig.suptitle('Resultados Simulación Vuelo', fontsize=16, fontweight='bold')

        time = results['time']

        # Gráfica 1: CG y CP
        ax1 = axes[0, 0]
        ax1.plot(time, results['cg'], 'r-', label='CG', linewidth=2)
        ax1.plot(time, results['cp'], 'g-', label='CP', linewidth=2)
        ax1.set_xlabel('Tiempo (s)')
        ax1.set_ylabel('Distancia de la base (m)')
        ax1.set_title('Centro de Gravedad vs Centro de Presión')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # Gráfica 2: Fuerzas en el Cohete
        ax2 = axes[0, 1]
        ax2.plot(time, results['thrust'], label='Empuje', linewidth=2)
        ax2.plot(time, results['weight'], label='Peso', linewidth=2)
        ax2.plot(time, results['drag'], label='Arrastre', linewidth=2)
        ax2.plot(time, results['net_force'], label='Fuerzas Totales', linewidth=2, linestyle='--')
        ax2.set_xlabel('Tiempo (s)')
        ax2.set_ylabel('Fuerza (N)')
        ax2.set_title('Cambio de fuerzas en el tiempo')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        # Gráfica 3: Velocidad
        ax3 = axes[1, 0]
        ax3.plot(time, results['velocity'], 'b-', linewidth=2)
        ax3.set_xlabel('Tiempo (s)')
        ax3.set_ylabel('Velocidad (m/s)')
        ax3.set_title('Velocidad vs Tiempo')
        ax3.grid(True, alpha=0.3)

        # Gráfica 4: Altitud Cohete
        ax4 = axes[1, 1]
        ax4.plot(time, results['altitude'] / 1000, 'g-', linewidth=2)
        ax4.set_xlabel('Tiempo (s)')
        ax4.set_ylabel('Altitud (km)')
        ax4.set_title('Altitud vs Tiempo')
        ax4.grid(True, alpha=0.3)

        # Gráfica 5: Masa
        ax5 = axes[2, 0]
        ax5.plot(time, results['mass'], 'purple', label='Masa Total', linewidth=2)
        ax5.plot(time, results['fuel_mass'], 'orange', label='Masa Combustible', linewidth=2)
        ax5.set_xlabel('Tiempo (s)')
        ax5.set_ylabel('Masa (kg)')
        ax5.set_title('Cambio de masa en el tiempo')
        ax5.legend()
        ax5.grid(True, alpha=0.3)

        # Gráfica 6: Estabilidad
        ax6 = axes[2, 1]
        ax6.plot(time, results['stability_margin'], 'darkgreen', linewidth=2)
        ax6.axhline(y=0, color='r', linestyle='--', label='Estabilidad')
        ax6.set_xlabel('Tiempo (s)')
        ax6.set_ylabel('Margen de estabilidad (m)')
        ax6.set_title('Margen (CP - CG)')
        ax6.legend()
        ax6.grid(True, alpha=0.3)

        plt.tight_layout()
        return fig


# Inicializador
if __name__ == "__main__":
    # Isntancia el cohete con parametros
    params = ParametrosCohete()
    # Por si se usan argumentos de clase.
    ''' (m_payload=100, m_structure=150, m_fuel=750, v_e=3000, mdot=10,l_total=10,l_payload=1,
        l_structure=2,l_fuel=5,Cd=0.5,A=2.0, rho=1.225, g0=9.81
    ) '''

    # Corre el simulador de cohete
    sim = SimuladorCohete(params)
    results = sim.simula(dt=0.1)

    # Resultados
    fig = sim.plot_results(results)
    plt.show()