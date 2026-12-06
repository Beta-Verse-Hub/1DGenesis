import tkinter as tk
import random
import math


# Constants
CANVAS_HEIGHT : int = 500
CANVAS_WIDTH : int = 700

ELECTROSTATIC_CONSTANT : int = 50000000

NUCLEAR_STRENGTH : int = 50000000
NUCLEAR_RANGE : int = 50
NUCLEAR_REPULSION : int = 100
REPULSION_RANGE : int = 2

UP_CHARGE : int = 2 # Set as int to aviod floating point division problems
DOWN_CHARGE : int = -1 # Set as int to aviod floating point division problems

E : float = math.e


# Variables
sim_time : float = 0
update_interval : int = 1
dt : float = 0.0004

# Class for physical particles
class Particles():

    def __init__(self, x:float, mass:float, particle_type:str,velocity:float=0, acceleration: float=0):

        self.particle_type : str = particle_type
        self.mass : float = mass
        if self.particle_type in ["proton", "neutron"]:
            self.is_neucleon : bool = True
        else:
            self.is_neucleon : bool = False

        self.x : float = x
        self.velocity : float = velocity
        self.acceleration : float = acceleration

        if particle_type == "electron":
            self.quarks : str = ""
        elif particle_type == "proton":
            self.quarks : str = "uud"
        elif particle_type == "neutron":
            self.quarks : str = "udd"

        self.quark_color_charge = ""
        if particle_type in ["proton", "neutron"]:
            self.quark_color_charge = "".join(random.sample("rgb", 3))

        if self.quarks == "":
            self.electromagnetic_charge : float = -1
        else:
            self.electromagnetic_charge : float = 0
            for i in self.quarks:
                self.electromagnetic_charge += (DOWN_CHARGE if i == "d" else UP_CHARGE)
            self.electromagnetic_charge = self.electromagnetic_charge // 3

    def update_position(self) -> None:

        self.x += self.velocity * dt

    def update_velocity(self) -> None:

        self.velocity += self.acceleration * dt

    def applied_force(self, other_particle_pos, other_particle_cha, other_particle_is_nucleon) -> float:

        delta_x = self.x-other_particle_pos
        r = abs(delta_x)
        em = ((ELECTROSTATIC_CONSTANT*self.electromagnetic_charge*other_particle_cha)*(delta_x)/r**3) if r != 0 else 0
        sn = 0
        if self.is_neucleon and other_particle_is_nucleon and r != 0:
            sn = -NUCLEAR_STRENGTH*(E**(-r/NUCLEAR_RANGE))*((1/(r**2))+(1/(NUCLEAR_RANGE)))*(delta_x/r)
            sn += (2*NUCLEAR_REPULSION/(REPULSION_RANGE**2))*(E**(-(r/REPULSION_RANGE)**2))*(delta_x/r)
        f = em + sn
        return f


# All the particles
proton1 = Particles(20, 100, 'proton')
proton2 = Particles(-20, 100, 'proton')
electron1 = Particles(0, 1, 'electron')
neutron1 = Particles(100, 100, 'neutron')
neutron2 = Particles(-100, 100, 'neutron')

particles = [proton1, proton2, electron1, neutron1, neutron2]


def update_all(root_display, canvas_display, time_display, particles_pos, particles_cha):

    global sim_time, update_interval

    canvas_display.delete("all")

    for i in range(len(particles)):
        net_force = 0
        for j in range(len(particles)):
            if j != i:
                net_force += particles[i].applied_force(particles[j].x, particles[j].electromagnetic_charge, particles[j].is_neucleon)
        particles[i].acceleration = net_force/particles[i].mass

    for i in range(len(particles)):
        particles[i].update_velocity()
    
    for i in range(len(particles)):
        particles[i].update_position()

    sim_time += dt
    time_display.config(text=f"{sim_time:.5f}s")

    particles_pos = [particles[x].x for x in range(len(particles))]
    particles_cha = [particles[x].electromagnetic_charge for x in range(len(particles))]

    draw_particles(particles_pos, particles_cha, canvas_display)

    for i in particles:
        print(i.x,end=" ")
    print()

    root_display.after(update_interval, update_all, root_display, canvas_display, time_display, particles_pos, particles_cha)

def draw_particles(particles_pos, particles_cha, canvas_display):

    for i in range(len(particles_pos)):

            if particles_cha[i] == 0: 
                fill = 'green'
            elif particles_cha[i] > 0:
                fill = 'blue'
            elif particles_cha[i] < 0:
                fill = 'red'

            canvas_display.create_oval(particles_pos[i]+(CANVAS_WIDTH//2-5), (CANVAS_HEIGHT//2-5), particles_pos[i]+(CANVAS_WIDTH//2+5), (CANVAS_HEIGHT//2+5), fill=fill)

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
