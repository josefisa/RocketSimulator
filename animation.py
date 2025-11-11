import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Polygon, Circle

def animate_trajectory(full_solution, solutions, save_path=None):
    """
    Crea una animación 2D de la trayectoria del cohete
    
    Args:
        full_solution: Diccionario con toda la trayectoria
        solutions: Diccionario con la fase de propulsión (para burnout)
        save_path: Ruta para guardar el video (opcional, ej: 'rocket.mp4')
    """
    burnout_idx = len(solutions['time'])
    
    # Configurar figura
    fig, (ax_main, ax_info) = plt.subplots(1, 2, figsize=(16, 9), 
                                            gridspec_kw={'width_ratios': [2, 1]})
    
    # Panel principal - Trayectoria
    max_alt = np.max(full_solution['altitude'])
    ax_main.set_xlim(-50, 50)
    ax_main.set_ylim(-10, max_alt * 1.1)
    ax_main.set_xlabel('Posición horizontal (m)', fontsize=12)
    ax_main.set_ylabel('Altitud (m)', fontsize=12)
    ax_main.set_title('Trayectoria del Cohete', fontsize=14, fontweight='bold')
    ax_main.grid(True, alpha=0.3)
    ax_main.axhline(0, color='brown', linewidth=3, label='Suelo')
    
    # Dibujar plataforma de lanzamiento
    platform = plt.Rectangle((-10, -5), 20, 5, color='gray', alpha=0.7)
    ax_main.add_patch(platform)
    
    # Trayectoria (línea que se va dibujando)
    trail_line, = ax_main.plot([], [], 'b-', linewidth=2, alpha=0.6, label='Trayectoria')
    trail_burn, = ax_main.plot([], [], 'r--', linewidth=2, alpha=0.6, label='Fase balística')
    
    # Cohete (triángulo)
    rocket_body = Polygon([[0, 0], [-2, -8], [2, -8]], closed=True, 
                          facecolor='white', edgecolor='black', linewidth=2)
    ax_main.add_patch(rocket_body)
    
    # Nariz del cohete
    rocket_nose = Polygon([[0, 0], [-2, 0], [0, 3]], closed=True,
                          facecolor='red', edgecolor='black', linewidth=1)
    ax_main.add_patch(rocket_nose)
    
    # Llama (cuando hay empuje)
    flame = Polygon([[0, -8], [-1.5, -12], [0, -11], [1.5, -12]], closed=True,
                    facecolor='orange', edgecolor='red', linewidth=1, alpha=0)
    ax_main.add_patch(flame)
    
    # Panel de información
    ax_info.axis('off')
    ax_info.set_xlim(0, 1)
    ax_info.set_ylim(0, 1)
    
    info_text = ax_info.text(0.05, 0.95, '', fontsize=11, verticalalignment='top',
                             fontfamily='monospace',
                             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    # Indicador de fase
    phase_text = ax_info.text(0.5, 0.5, '', fontsize=14, fontweight='bold',
                              horizontalalignment='center',
                              verticalalignment='center')
    
    # Almacenar posiciones para la estela
    x_trail = []
    y_trail = []
    
    def init():
        trail_line.set_data([], [])
        trail_burn.set_data([], [])
        rocket_body.set_xy([[0, 0], [-2, -8], [2, -8]])
        rocket_nose.set_xy([[0, 0], [-2, 0], [0, 3]])
        flame.set_alpha(0)
        return trail_line, trail_burn, rocket_body, rocket_nose, flame, info_text, phase_text
    
    def animate(frame):
        # Reducir velocidad de animación (saltar frames)
        i = frame * 2  # Ajustar este número para cambiar velocidad
        if i >= len(full_solution['time']):
            i = len(full_solution['time']) - 1
        
        # Posición actual
        x = 0  # Movimiento vertical puro
        y = full_solution['altitude'][i]
        
        # Actualizar estela
        x_trail.append(x)
        y_trail.append(y)
        
        # Dibujar estela apropiada
        if i < burnout_idx:
            trail_line.set_data(x_trail, y_trail)
            trail_burn.set_data([], [])
        else:
            trail_line.set_data(x_trail[:burnout_idx], y_trail[:burnout_idx])
            trail_burn.set_data(x_trail[burnout_idx-1:], y_trail[burnout_idx-1:])
        
        # Actualizar posición del cohete
        rocket_body.set_xy([[x, y], [x-2, y-8], [x+2, y-8]])
        rocket_nose.set_xy([[x, y], [x-2, y], [x, y+3]])
        
        # Mostrar llama si hay empuje
        if i < burnout_idx and full_solution['thrust'][i] > 0:
            flame.set_xy([[x, y-8], [x-1.5, y-12], [x, y-11], [x+1.5, y-12]])
            flame.set_alpha(0.8)
        else:
            flame.set_alpha(0)
        
        # Actualizar información
        time = full_solution['time'][i]
        vel = full_solution['velocity'][i]
        alt = full_solution['altitude'][i]
        acc = full_solution['acceleration'][i]
        mass = full_solution['mass'][i]
        
        info_str = f"""
TIEMPO:        {time:7.2f} s
ALTITUD:       {alt:7.2f} m
VELOCIDAD:     {vel:7.2f} m/s
ACELERACIÓN:   {acc:7.2f} m/s²
MASA:          {mass:7.2f} kg
        """
        
        if i < burnout_idx:
            thrust = full_solution['thrust'][i]
            info_str += f"EMPUJE:        {thrust:7.2f} N"
        
        info_text.set_text(info_str)
        
        # Indicador de fase
        if i < burnout_idx:
            phase_text.set_text("🚀 PROPULSIÓN ACTIVA")
            phase_text.set_color('green')
        elif vel > 0:
            phase_text.set_text("⬆️ ASCENSO BALÍSTICO")
            phase_text.set_color('blue')
        else:
            phase_text.set_text("⬇️ DESCENSO")
            phase_text.set_color('red')
        
        return trail_line, trail_burn, rocket_body, rocket_nose, flame, info_text, phase_text
    
    # Crear animación
    n_frames = len(full_solution['time']) // 2
    anim = animation.FuncAnimation(fig, animate, init_func=init,
                                   frames=n_frames, interval=20,
                                   blit=True, repeat=True)
    
    # Guardar si se especifica ruta
    if save_path:
        Writer = animation.writers['pillow']
        writer = Writer(fps=30, metadata=dict(artist='RocketSim'), bitrate=1800)
        anim.save(save_path, writer=writer)
        print(f"Animación guardada en: {save_path}")
    
    return fig, anim