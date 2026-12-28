### Import libraries and modules
import tkinter as tk
import math
import json


with open("settings.json", "r", encoding="utf-8") as file:
    data = json.load(file)


MODEL = data["Model"]

if not MODEL in ["RU","SC","BO"]:
    print("Unavailable model")
    exit(1)

CANVAS_WIDTH : int = data["Simulation width"]

### Constants
CANVAS_HEIGHT : int = 50
CANVAS_ZOOM : int = data["Zoom"]
WINDOW_WIDTH : int = data["Window width"]
WINDOW_HEIGHT : int = data["Window height"]
SUBSTEP : int = int(data["Updates per GUI update"])

# Particle Masses
PROTON_MASS : float = 938.272  # MeV/c^2
NEUTRON_MASS : float = 939.565 # MeV/c^2
ELECTRON_MASS : float = 0.511  # MeV/c^2

# Particle Charges
ELECTRON_CHARGE : int = -1
PROTON_CHARGE : int = 1
NEUTRON_CHARGE : int = 0

# Light's speed
LIGHT_SPEED : int = 1 # c, in natural units

# Force constants
ELECTROSTATIC_CONSTANT : float = 1.439964  # MeV*fm
BOHR_RADIUS : float = data["Bohr radius"]  # fm
RADIUS_SPRING_CONSTANT : float = 100       # Mev/fm^2
YUKAWA_STRENGTH : float = 100.0            # MeV*fm
YUKAWA_RANGE : float = 1.4                 # fm
GAUSSIAN_REPULSION : float = 500.0         # MeV
GAUSSIAN_RANGE : float = 0.5               # fm

E : float = math.e


# Variables
sim_time : float = 0
update_interval : int = 1
dt : float = data["dt"]

# Class for physical particles
class Particle():

    def __init__(self, x:float, particle_type:str, velocity:float=0, acceleration:float=0, electron_state:int=1):

        self.particle_type : str = particle_type
        if self.particle_type in ["proton", "neutron"]:
            self.is_nucleon : bool = True
        else:
            self.is_nucleon : bool = False

        self.x : float = x
        self.velocity : float = velocity
        self.acceleration : float = acceleration

        if MODEL == "RU":

            if particle_type == "electron":
                self.electromagnetic_charge : int = ELECTRON_CHARGE
                self.mass : float = ELECTRON_MASS

            elif particle_type == "proton":
                self.electromagnetic_charge : int = PROTON_CHARGE
                self.mass : float = PROTON_MASS

        elif MODEL == "BO":
        
            if particle_type == "electron":
                self.electromagnetic_charge : int = ELECTRON_CHARGE
                self.mass : float = ELECTRON_MASS
                self.electron_state = electron_state

            elif particle_type == "proton":
                self.electromagnetic_charge : int = PROTON_CHARGE
                self.mass : float = PROTON_MASS


        elif MODEL == "SC":

            if particle_type == "electron":
                self.electromagnetic_charge : int = ELECTRON_CHARGE
                self.mass : float = ELECTRON_MASS
                if data["Quantisation spring force for SC model"]:
                    self.electron_state = electron_state

            elif particle_type == "neutron":
                self.electromagnetic_charge : int = NEUTRON_CHARGE
                self.mass : float = NEUTRON_MASS

            elif particle_type == "proton":
                self.electromagnetic_charge : int = PROTON_CHARGE
                self.mass : float = PROTON_MASS

    def update_position(self) -> None:

        self.x += self.velocity * dt

    def update_velocity(self) -> None:

        self.velocity += self.acceleration * dt

    def applied_force(self, other_particle_pos:float, other_particle_cha:int, other_particle_is_nucleon:bool, other_electron_state:int=1) -> float:

        delta_x = self.x-other_particle_pos
        r = abs(delta_x)
        em = ((ELECTROSTATIC_CONSTANT*self.electromagnetic_charge*other_particle_cha)*(delta_x)/r**3) if r != 0 else 0
        sn = 0
        qf = 0
        if MODEL == "BO" and r != 0:
            direction = delta_x / r

            if self.particle_type == "electron" and other_particle_is_nucleon:
                n = self.electron_state
                rn = n**2 * BOHR_RADIUS

                qf = direction * (
                    ELECTROSTATIC_CONSTANT / rn**2
                    - RADIUS_SPRING_CONSTANT * (r - rn)
                )

            elif self.is_nucleon and not other_particle_is_nucleon:
                n = other_electron_state
                rn = n**2 * BOHR_RADIUS

                qf = direction * (
                    ELECTROSTATIC_CONSTANT / rn**2
                    - RADIUS_SPRING_CONSTANT * (r - rn)
                )

        if MODEL == "SC":
            if self.is_nucleon and other_particle_is_nucleon and r != 0:
                sn = -YUKAWA_STRENGTH*(E**(-r/YUKAWA_RANGE))*((1/(r**2))+(1/(YUKAWA_RANGE*r)))*(delta_x/r)
                sn += 2*(GAUSSIAN_REPULSION/(GAUSSIAN_RANGE**2))*math.exp(-(r/GAUSSIAN_RANGE)**2)*delta_x

            if data["Quantisation spring force for SC model"] and r!= 0:
                direction = delta_x / r
                
                if self.particle_type == "electron" and other_particle_is_nucleon:
                    n = self.electron_state
                    rn = n**2 * BOHR_RADIUS
    
                    qf = direction * (
                        ELECTROSTATIC_CONSTANT / rn**2
                        - RADIUS_SPRING_CONSTANT * (r - rn)
                    )
    
                elif self.is_nucleon and not other_particle_is_nucleon:
                    n = other_electron_state
                    rn = n**2 * BOHR_RADIUS
    
                    qf = direction * (
                        ELECTROSTATIC_CONSTANT / rn**2
                        - RADIUS_SPRING_CONSTANT * (r - rn)
                    )
        f = em + sn + qf
        return f


particles : list[Particle] = []
for particle_data in data["Particles"]:

    particle_datalist = list(particle_data.split(" "))
    particle : Particle | None = None

    if MODEL == "RU":

        if particle_datalist[0] == "E":
            particle = Particle(float(particle_datalist[1]), "electron")

        elif particle_datalist[0] == "P":
            particle = Particle(float(particle_datalist[1]), "proton")

        else:
            continue

    elif MODEL == "BO":
    
            if particle_datalist[0] == "E":
                particle = Particle(float(particle_datalist[1]), "electron", electron_state=int(particle_datalist[2]))

            elif particle_datalist[0] == "P":
                particle = Particle(float(particle_datalist[1]), "proton")
    
            else:
                continue

    elif MODEL == "SC":

        if particle_datalist[0] == "E" and data["Quantisation spring force for SC model"]:
            particle = Particle(float(particle_datalist[1]), "electron", electron_state=int(particle_datalist[2]))

        elif particle_datalist[0] == "E":
            particle = Particle(float(particle_datalist[1]), "electron")

        elif particle_datalist[0] == "N":
            particle = Particle(float(particle_datalist[1]), "neutron")

        elif particle_datalist[0] == "P":
            particle = Particle(float(particle_datalist[1]), "proton")

        else:
            continue

    if particle:
        particles.append(particle)


def update_particle_data(particle_labels:list[tk.Label]):
    for i, particle in enumerate(particles):

        particle_labels[i].config(
            text=(
                f"Position = {particle.x:.3f} fm  |  "
                f"Velocity = {particle.velocity:.6f} c  |  "
                f"Acceleration = {particle.acceleration:.6f} /fm"
            )
        )


def update_all(root_display:tk.Tk, canvas_display:tk.Canvas, simulation_labels:dict[str, tk.Label], particles_pos:list[float], particles_cha:list[int], particle_labels:list[tk.Label]):

    global sim_time, update_interval

    canvas_display.delete("all")

    for _step in range(SUBSTEP):
        for i in range(len(particles)):
            net_force = 0
            for j in range(len(particles)):
                if j != i:
                    if particles[j].particle_type == "electron" and (MODEL == "BO" or (MODEL == "SC" and data["Quantisation spring force for SC model"])):
                        net_force += particles[i].applied_force(particles[j].x, particles[j].electromagnetic_charge, particles[j].is_nucleon, other_electron_state=particles[j].electron_state)
                        continue
                    net_force += particles[i].applied_force(particles[j].x, particles[j].electromagnetic_charge, particles[j].is_nucleon)
            particles[i].acceleration = net_force/particles[i].mass

        for i in range(len(particles)):
            particles[i].update_velocity()
        
        for i in range(len(particles)):
            particles[i].update_position()

        sim_time += dt
        simulation_labels["Simulation time"].config(
            text=f"{sim_time:.5f} fm/c"
        )

        particles_pos = [particles[x].x for x in range(len(particles))]
        particles_cha = [particles[x].electromagnetic_charge for x in range(len(particles))]

    update_particle_data(particle_labels)
    draw_particles(particles_pos, particles_cha, canvas_display)

    root_display.after(update_interval, update_all, root_display, canvas_display, simulation_labels, particles_pos, particles_cha, particle_labels)


def draw_particles(particles_pos:list[float], particles_cha:list[int], canvas_display:tk.Canvas):

    for i in range(len(particles_pos)):

        fill = "black"
        if particles_cha[i] == 0: 
            fill = 'green'
        elif particles_cha[i] > 0:
            fill = 'blue'
        elif particles_cha[i] < 0:
            fill = 'red'

        canvas_display.create_oval((particles_pos[i]*CANVAS_ZOOM)+(CANVAS_WIDTH//2-5), (CANVAS_HEIGHT//2-5), (particles_pos[i]*CANVAS_ZOOM)+(CANVAS_WIDTH//2+5), (CANVAS_HEIGHT//2+5), fill=fill)

"""
Used to display all the particles
"""
def display() -> None:

    global update_interval

    particles_pos = [particles[x].x for x in range(len(particles))]
    particles_cha = [particles[x].electromagnetic_charge for x in range(len(particles))]

    root_display : tk.Tk = tk.Tk()
    root_display.title("Particle Simulator")
    root_display.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    root_display.configure(bg="#171b26")
    root_display.resizable(False, False)

    # General UI styling
    _BG = "#171b26"
    PANEL = "#222838"
    FG = "#e0e6f0"
    MUTED = "#929db2"
    ACCENT = "#78a9ff"

    # Particle information
    particle_data_frame = tk.LabelFrame(
        root_display,
        text=" PARTICLE INFORMATION ",
        padx=12,
        pady=8,
        bg=PANEL,
        fg=ACCENT,
        font=("JetBrains Mono", 10, "bold"),
        bd=1,
        relief="solid"
    )
    particle_data_frame.pack(fill="x", padx=12, pady=(12, 6))

    particle_labels : list[tk.Label] = []

    for i, particle in enumerate(particles):
        row = tk.Frame(particle_data_frame, bg=PANEL)
        row.pack(fill="x", pady=2)

        tk.Label(
            row,
            text=f"{i+1} {particle.particle_type.capitalize()}:",
            bg=PANEL,
            fg=MUTED,
            font=("JetBrains Mono", 9),
            width=25,
            anchor="w"
        ).pack(side="left")

        label = tk.Label(
            row,
            text="",
            bg=PANEL,
            fg=FG,
            font=("JetBrains Mono", 9),
            anchor="w",
            justify="left"
        )
        label.pack(side="left", fill="x", expand=True)

        particle_labels.append(label)

    # Simulation canvas
    canvas_display = tk.Canvas(
        root_display,
        height=CANVAS_HEIGHT,
        width=CANVAS_WIDTH,
        bg="#10141e",
        highlightthickness=1,
        highlightbackground="#39445c"
    )
    canvas_display.pack(padx=12, pady=6)

    # Simulation information
    simulation_data_frame = tk.LabelFrame(
        root_display,
        text=" SIMULATION INFORMATION ",
        padx=12,
        pady=8,
        bg=PANEL,
        fg=ACCENT,
        font=("JetBrains Mono", 10, "bold"),
        bd=1,
        relief="solid"
    )
    simulation_data_frame.pack(fill="x", padx=12, pady=(6, 12))

    simulation_info : list[tuple[str, str]] = [
        ("Model", MODEL),
        ("Simulation time", "0 fm/c"),
        ("Timestep", f"{dt} fm/c"),
        ("Updates per GUI frame", str(SUBSTEP)),
        ("Status", "Running")
    ]

    simulation_labels : dict[str, tk.Label] = {}

    for name, value in simulation_info:
        row = tk.Frame(simulation_data_frame, bg=PANEL)
        row.pack(fill="x", pady=2)

        tk.Label(
            row,
            text=f"{name}:",
            bg=PANEL,
            fg=MUTED,
            font=("JetBrains Mono", 9),
            width=25,
            anchor="w"
        ).pack(side="left")

        label = tk.Label(
            row,
            text=value,
            bg=PANEL,
            fg=FG,
            font=("JetBrains Mono", 9),
            anchor="w"
        )
        label.pack(side="left")

        simulation_labels[name] = label
    
    draw_particles(particles_pos, particles_cha, canvas_display)

    root_display.after(update_interval, update_all, root_display, canvas_display, simulation_labels, particles_pos, particles_cha, particle_labels)
    root_display.mainloop()


if __name__ == "__main__":
    display()
