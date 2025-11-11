import numpy as np
import matplotlib.pyplot as plt

def simula_projectile_motion(solutions, params, dt=0.1):
    """
    Continúa la simulación después del burnout con movimiento de proyectil
    
    Args:
        solutions: Diccionario con los resultados de la fase de propulsión
        params: ParametrosCohete con los parámetros del cohete
        dt: Paso de tiempo para la simulación
    """
    # Condiciones iniciales desde el final de la fase de propulsión
    t0 = solutions['time'][-1]
    v0 = solutions['velocity'][-1]
    h0 = solutions['altitude'][-1]
    m_final = solutions['mass'][-1]
    
    # Simular hasta que el cohete regrese al suelo
    time_post = [t0]
    velocity_post = [v0]
    altitude_post = [h0]
    acceleration_post = [solutions['acceleration'][-1]]
    drag_post = [solutions['drag'][-1]]
    
    t = t0
    v = v0
    h = h0
    
    while h >= 0:
        t += dt
        
        # Solo gravedad y arrastre (sin empuje)
        drag = 0.5 * params.Cd * params.A * params.rho * v**2
        
        # El arrastre cambia de signo dependiendo de la dirección
        if v > 0:
            drag = -drag  # Arrastre opone el movimiento hacia arriba
        else:
            drag = abs(drag)  # Arrastre opone el movimiento hacia abajo
        
        weight = m_final * params.g0
        net_force = drag - weight
        a = net_force / m_final
        
        # Actualizar velocidad y altitud
        v_new = v + a * dt
        h_new = h + v * dt
        
        # Guardar valores
        time_post.append(t)
        velocity_post.append(v_new)
        altitude_post.append(max(0, h_new))  # No puede ser negativa
        acceleration_post.append(a)
        drag_post.append(abs(drag))
        
        v = v_new
        h = h_new
    
    # Combinar ambas fases
    full_solution = {
        'time': np.concatenate([solutions['time'], np.array(time_post[1:])]),
        'velocity': np.concatenate([solutions['velocity'], np.array(velocity_post[1:])]),
        'altitude': np.concatenate([solutions['altitude'], np.array(altitude_post[1:])]),
        'acceleration': np.concatenate([solutions['acceleration'], np.array(acceleration_post[1:])]),
        'mass': np.concatenate([solutions['mass'], 
                                np.full(len(time_post)-1, m_final)]),
        'drag': np.concatenate([solutions['drag'], np.array(drag_post[1:])]),
        'thrust': np.concatenate([solutions['thrust'], 
                                  np.zeros(len(time_post)-1)]),
    }
    
    return full_solution


def plot_rocket_trajectory(full_solution, solutions, title="Trayectoria del Cohete"):
    """
    Grafica la trayectoria completa del cohete
    """
    # Punto de burnout
    burnout_idx = len(solutions['time'])
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(title, fontsize=16, fontweight='bold')
    
    # 1. Altitud vs Tiempo
    ax = axes[0, 0]
    ax.plot(full_solution['time'][:burnout_idx], 
            full_solution['altitude'][:burnout_idx], 
            'b-', linewidth=2, label='Fase propulsión')
    ax.plot(full_solution['time'][burnout_idx-1:], 
            full_solution['altitude'][burnout_idx-1:], 
            'r--', linewidth=2, label='Fase balística')
    ax.axvline(solutions['time'][-1], color='gray', linestyle=':', 
               label='Burnout', alpha=0.7)
    ax.set_xlabel('Tiempo (s)')
    ax.set_ylabel('Altitud (m)')
    ax.set_title('Altitud vs Tiempo')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # 2. Velocidad vs Tiempo
    ax = axes[0, 1]
    ax.plot(full_solution['time'][:burnout_idx], 
            full_solution['velocity'][:burnout_idx], 
            'b-', linewidth=2, label='Fase propulsión')
    ax.plot(full_solution['time'][burnout_idx-1:], 
            full_solution['velocity'][burnout_idx-1:], 
            'r--', linewidth=2, label='Fase balística')
    ax.axvline(solutions['time'][-1], color='gray', linestyle=':', alpha=0.7)
    ax.axhline(0, color='black', linestyle='-', linewidth=0.5)
    ax.set_xlabel('Tiempo (s)')
    ax.set_ylabel('Velocidad (m/s)')
    ax.set_title('Velocidad vs Tiempo')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # 3. Aceleración vs Tiempo
    ax = axes[1, 0]
    ax.plot(full_solution['time'][:burnout_idx], 
            full_solution['acceleration'][:burnout_idx], 
            'b-', linewidth=2, label='Fase propulsión')
    ax.plot(full_solution['time'][burnout_idx-1:], 
            full_solution['acceleration'][burnout_idx-1:], 
            'r--', linewidth=2, label='Fase balística')
    ax.axvline(solutions['time'][-1], color='gray', linestyle=':', alpha=0.7)
    ax.set_xlabel('Tiempo (s)')
    ax.set_ylabel('Aceleración (m/s²)')
    ax.set_title('Aceleración vs Tiempo')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # 4. Fuerzas vs Tiempo
    ax = axes[1, 1]
    ax.plot(full_solution['time'][:burnout_idx], 
            full_solution['thrust'][:burnout_idx], 
            'g-', linewidth=2, label='Empuje')
    ax.plot(full_solution['time'], 
            full_solution['drag'], 
            'orange', linewidth=2, label='Arrastre')
    ax.axvline(solutions['time'][-1], color='gray', linestyle=':', alpha=0.7)
    ax.set_xlabel('Tiempo (s)')
    ax.set_ylabel('Fuerza (N)')
    ax.set_title('Fuerzas vs Tiempo')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    plt.tight_layout()
    
    # Información clave
    max_alt = np.max(full_solution['altitude'])
    max_alt_time = full_solution['time'][np.argmax(full_solution['altitude'])]
    total_time = full_solution['time'][-1]
    max_vel = np.max(full_solution['velocity'])
    
    return fig