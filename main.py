### Import libraries and modules
import tkinter as tk
import math


### Access settings
with open("settings.txt", "r", encoding="utf-8") as file:
    lines = file.readlines()

    if not lines:
        print("All the settings are not set")
        exit(1)

    else:
        MODEL = lines[0].strip()

        if not MODEL in ["RU","SC"]:
            print("Unavailable model")
            exit(1)

        CANVAS_WIDTH : int = int(lines[1].strip())

        if not MODEL in ["RU","SC"]:
            print("Unavailable model")
            exit(1)

### Constants
CANVAS_HEIGHT : int = 500
SUBSTEP : int = 1

# Rutherford Model
R_PROTON_MASS = 938.272   # MeV/c^2
R_ELECTRON_MASS = 0.511     # MeV/c^2
R_PROTON_CHARGE = 1       # Natural Unit
R_ELECTRON_CHARGE = -1      # Natural Unit

# Semi-Classical Model
PROTON_MASS : float = 938.272  # MeV/c^2
NEUTRON_MASS : float = 939.565 # MeV/c^2
ELECTRON_MASS : float = 0.511  # MeV/c^2
LIGHT_SPEED : int = 1          # c, in natural units

ELECTRON_CHARGE : int = -1
PROTON_CHARGE : int = 1
NEUTRON_CHARGE : int = 0
ELECTROSTATIC_CONSTANT : float = 1.439964  # MeV*fm

YUKAWA_STRENGTH : float = 100.0    # MeV*fm
YUKAWA_RANGE : float = 1.4         # fm
GAUSSIAN_REPULSION : float = 200.0 # MeV
GAUSSIAN_RANGE : float = 0.5       # fm
CORE_STRENGTH = 0.1  # MeV * fm^12

E : float = math.e


# Variables
sim_time : float = 0
update_interval : int = 1
dt : float = 0.01

# Class for physical particles
class Particles():

    def __init__(self, x:float, particle_type:str, velocity:float=0, acceleration: float=0):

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
                self.electromagnetic_charge = R_ELECTRON_CHARGE
                self.mass : float = R_ELECTRON_MASS

            elif particle_type == "proton":
                self.electromagnetic_charge = R_PROTON_CHARGE
                self.mass : float = R_PROTON_MASS

            else:
                print("Unavailable subatomic particle type")
                exit(1)

        elif MODEL == "SC":

            if particle_type == "electron":
                self.electromagnetic_charge = ELECTRON_CHARGE
                self.mass : float = ELECTRON_MASS

            elif particle_type == "neutron":
                self.electromagnetic_charge = NEUTRON_CHARGE
                self.mass : float = NEUTRON_MASS

            elif particle_type == "proton":
                self.electromagnetic_charge = PROTON_CHARGE
                self.mass : float = PROTON_MASS

            else:
                print("Unavailable subatomic particle type")
                exit(1)

    def update_position(self) -> None:

        self.x += self.velocity * dt

    def update_velocity(self) -> None:

        self.velocity += self.acceleration * dt

    def applied_force(self, other_particle_pos, other_particle_cha, other_particle_is_nucleon) -> float:

        delta_x = self.x-other_particle_pos
        r = abs(delta_x)
        em = ((ELECTROSTATIC_CONSTANT*self.electromagnetic_charge*other_particle_cha)*(delta_x)/r**3) if r != 0 else 0
        sn = 0
        if MODEL == "SC":
            if self.is_nucleon and other_particle_is_nucleon and r != 0:
                sn = -YUKAWA_STRENGTH*(E**(-r/YUKAWA_RANGE))*((1/(r**2))+(1/(YUKAWA_RANGE*r)))*(delta_x/r)
                sn += (2*GAUSSIAN_REPULSION/(GAUSSIAN_RANGE**2))*(E**(-(r/GAUSSIAN_RANGE)**2))*(delta_x/r)
                sn += (12 * CORE_STRENGTH / r**13) * delta_x
        f = em + sn
        return f


particles = []
with open("particles.txt", "r", encoding="utf-8") as file:
    for line in file:
        if MODEL == "RU":
            if line[0] == "E":
                particle = Particles(float(line[2:]), "electron")
            elif line[0] == "P":
                particle = Particles(float(line[2:]), "proton")
            else:
                continue
        elif MODEL == "SC":
            if line[0] == "E":
                particle = Particles(float(line[2:]), "electron")
            elif line[0] == "N":
                particle = Particles(float(line[2:]), "neutron")
            elif line[0] == "P":
                particle = Particles(float(line[2:]), "proton")
            else:
                continue
        particles.append(particle)


def update_all(root_display, canvas_display, time_display, particles_pos, particles_cha):

    global sim_time, update_interval, SUBSTEP

    canvas_display.delete("all")

    for step in range(SUBSTEP):
        for i in range(len(particles)):
            net_force = 0
            for j in range(len(particles)):
                if j != i:
                    net_force += particles[i].applied_force(particles[j].x, particles[j].electromagnetic_charge, particles[j].is_nucleon)
            particles[i].acceleration = net_force/particles[i].mass

        for i in range(len(particles)):
            particles[i].update_velocity()
        
        for i in range(len(particles)):
            particles[i].update_position()

        sim_time += dt
        time_display.config(text=f"{sim_time:.5f} fm/c")

        particles_pos = [particles[x].x for x in range(len(particles))]
        particles_cha = [particles[x].electromagnetic_charge for x in range(len(particles))]

    draw_particles(particles_pos, particles_cha, canvas_display)



    root_display.after(update_interval, update_all, root_display, canvas_display, time_display, particles_pos, particles_cha)

def draw_particles(particles_pos, particles_cha, canvas_display):

    for i in range(len(particles_pos)):

            if particles_cha[i] == 0: 
                fill = 'green'
            elif particles_cha[i] > 0:
                fill = 'blue'
            elif particles_cha[i] < 0:
                fill = 'red'

            canvas_display.create_oval((particles_pos[i]*10)+(CANVAS_WIDTH//2-5), (CANVAS_HEIGHT//2-5), (particles_pos[i]*10)+(CANVAS_WIDTH//2+5), (CANVAS_HEIGHT//2+5), fill=fill)

"""
Used to display all the particles
"""
def display() -> None:

    global update_interval

    particles_pos = [particles[x].x for x in range(len(particles))]
    particles_cha = [particles[x].electromagnetic_charge for x in range(len(particles))]

    root_display = tk.Tk()
    canvas_display = tk.Canvas(root_display, height=CANVAS_HEIGHT, width=CANVAS_WIDTH)
    canvas_display.pack()
    
    time_display = tk.Label(root_display, text=f"{sim_time}s")
    draw_particles(particles_pos, particles_cha, canvas_display)
    time_display.pack()

    root_display.after(update_interval, update_all, root_display, canvas_display, time_display, particles_pos, particles_cha)
    root_display.mainloop()


if __name__ == "__main__":
    display()
