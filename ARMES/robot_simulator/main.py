from tkinter import *
from pathlib import Path
from tkinter import ttk
import world as w
import robot as r
import time
import robot_performance as rp
import json_manager as jm




avg_time = []
worlds_used = []
    

# This is the graphical user interface of the ARMES world
window = Tk()
window.geometry("1200x850")
window.title("ARMES")

n = Path(__file__).parent / "Armes_icon.png"

icon = PhotoImage(file = str(n))
window.iconphoto(True,icon)

tabs = ttk.Notebook(window)
tab1 = Frame(tabs,background="#0B1220")
tabs.pack(expand = 1, fill ="both")

tabs.add(tab1, text="Simulation")


frame_U = Frame(tab1,background="#111C2E")
frame_D = Frame(tab1,background="#111C2E")
frame_L = Frame(tab1,background="#111C2E")
frame_R = Frame(tab1,background="#111C2E")
frame_C = Frame(tab1,background="#111C2E")


frame_U.pack(side = TOP,fill =X,padx=25)
frame_L.pack(side = LEFT,fill =Y,padx=8,pady=(8,80))
frame_R.pack(side = RIGHT,fill =Y,padx=8,pady=(8,80))
frame_C.pack(side = TOP,fill =BOTH,padx=10,pady=(30,10),expand=True)
frame_D.pack(side = TOP,fill =X,padx=10,pady=(10,30))

car_E = PhotoImage(file = str(Path(__file__).parent / "carE.png"))
car_W = PhotoImage(file = str(Path(__file__).parent / "carW.png"))
car_N = PhotoImage(file = str(Path(__file__).parent / "carN.png"))
car_S = PhotoImage(file = str(Path(__file__).parent / "carS.png"))

canvas = Canvas(
    frame_C,
    width=900,
    height=500,
    bg="#172338",
    highlightthickness=1
)
robot = None
rob_x =0
rob_y =0
canvas.pack(pady=5,padx=5,fill=BOTH,expand=True)
CELL_SIZE = 53.3
map = None
rob = r.Robot("Alpha")

def submit_robot_name():
    # Get the robot name from the entry field, stores it and can be assigned to the robot object later
    rob.name = robot_name_E.get()

def save_current_simulation():
    global rob, w
    statistics = {
        "time": rob.time_history,
        "battery": rob.battery_history,
        
    }
    jm.save_simulation(
        robot=rob,
        world=w,
        filename="my_simulation.json",
        target=target_var.get(),
        statistics=statistics
    )
    print("Simulation saved successfully!")

def load_saved_simulation():
    data = jm.load_simulation("my_simulation.json")
    jm.restore_robot(rob, data)
    jm.restore_world(w, data)
    target_var.set(data["target"])
    update_robot_display()
    print("Simulation loaded successfully!")

def reset_robot():
    """Put a fresh robot on the current map's spawn point, keeping its recorded history."""
    global rob, image, position
    old = rob
    rob = r.Robot(old.name)
    rob.time_history = old.time_history
    rob.battery_history = old.battery_history
    rob.avg_time = old.avg_time
    image = car_E
    position = rob.get_position()

def draw_world(g=w.use_default_world()):
    """Generates the 2D graphical map"""
    global robot,rob_x,rob_y,rob,map
    g
    canvas.delete("all")
    
    for y, row in enumerate(w.my_world):
        for x, cell in enumerate(row):
            x1 = x * CELL_SIZE
            y1 = y * CELL_SIZE
            x2 = x1 + CELL_SIZE
            y2 = y1 + CELL_SIZE

            # Default cell colour
            cell_color = "#172338"
            if cell == ".":
                cell_color = "#172E55"
            elif cell == "#":
                cell_color = "#EF4444"
            elif "C" in cell:
                cell_color = "#4ADE80"
            elif "X" in cell:
                cell_color = "#FBBF24"
            elif "S" in cell:
                cell_color = "#A78BFA"
            elif cell == "~":
                cell_color = "#64748B"
            elif cell == "!":
                cell_color = "#F97316"
            # Draw cell
            canvas.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                fill=cell_color,
                outline="#26364F"
            )

            # Draw symbol
            canvas.create_text(
                (x1 + x2) / 2,
                (y1 + y2) / 2,
                text=cell,
                fill="#F1F5F9",
                font=("Arial", 14, "bold")
            )
    
    x_robot, y_robot = w.target_charging_coordinates["S"]
    rob_x = x_robot
    rob_y = y_robot
    
    robot = canvas.create_image((x_robot*CELL_SIZE), (y_robot*CELL_SIZE)+5, anchor=NW, image=car_E)
    test = w.my_world
    print("\n")
    for m in test:
        print(m)

draw_world()
image = car_E   
position = rob.get_position()

def update_robot_display():
    global image,position,rob
    #turning the robot image based on the direction of movement
    pos_new = rob.get_position()
    if (pos_new[1]-position[1]) > 0:
        image = car_S
    elif (pos_new[1]-position[1]) < 0:
        image = car_N
    elif (pos_new[0]-position[0]) > 0:
        image = car_E
    elif (pos_new[0]-position[0]) < 0:
        image = car_W
    position = pos_new
    robot_state_value.config(text=rob.state)
    robot_status_value.config(text=rob.status)
    battery_value.config(text = str(rob.battery))
    position_value.config(text = str(rob.x)+","+str(rob.y))
    x = rob.direction
    
    if x == "north":
        x = "N"
    elif x == "south":
        x = "S"
    elif x == "east":
        x = "E"
    else:
        x= "W"
    direction_value.config(text=x)


    c = rob.check_surroundings()

    sensor_labels = {
        "north": north_value,
        "south": south_value,
        "east": east_value,
        "west": west_value
    }

    for label in sensor_labels.values():
        label.config(text="B")

    for truth, direction in c.values():
        if direction in sensor_labels:
            if truth is True:
                reading = "C"
            elif truth is False:
                reading = "B"
            else:
                reading = "?"
            
            sensor_labels[direction].config(text=reading)


    x, y = rob.get_position()
    canvas.coords(robot, x * CELL_SIZE, y * CELL_SIZE+5)
    canvas.itemconfig(robot, image=image)
    canvas.update_idletasks()  # force a repaint now, mid-call
    window.update()            # pump events so the window stays responsive

def sim():
    worlds_used.append(w.my_world)
    rob.status = "Robot Moving"
    time_taken_value.config(text = "0s")
    start_time = time.perf_counter()
    r.simulate(rob, target_var.get(), on_step=update_robot_display)
    end_time = time.perf_counter()
    execution_time = end_time - start_time
    t = int(execution_time)
    time_taken_value.config(text = f"{str(t)}s")
    rob.time_history.append(t)
    avg_time.append(t)

def m_charge():
    time_taken_value.config(text = "0s")
    start_time = time.perf_counter()
    r.move_to_charging_station(rob, on_step=update_robot_display)
    end_time = time.perf_counter()
    execution_time = end_time - start_time
    t = int(execution_time)
    time_taken_value.config(text = f"{str(t)}s")

def charge():
    r.r_charge(rob,on_step = update_robot_display)
         
def get_targets():
    return sorted(k for k in w.target_charging_coordinates if k.startswith("X"))

def update_target_dropdown():
    rob.avg_time.append(avg_time/len(avg_time) if avg_time else 0)
    avg_time.clear()
    targets = get_targets()
    menu = target_dropdown["menu"]            # the Menu widget inside the OptionMenu
    menu.delete(0, "end")                     # remove the old entries
    for t in targets:
        menu.add_command(label=t, command=lambda value=t: target_var.set(value))
    target_var.set(targets[0] if targets else "")   # show a label that exists in the new map

def generate_map():
    draw_world(w.use_generated_world(45))
    reset_robot()
    update_target_dropdown()

def reset_map():
    draw_world(w.use_default_world())
    reset_robot()
    update_target_dropdown()


armes_title = Label(frame_U,
                    text="Autonomous Robot Mapping and Exploration Simuator",
                    font=('Arial',22,"bold"),
                    fg="#00BFFF",
                    pady=5,
                    bg="black",
                    bd = 5,
                    relief = RAISED)
armes_title.pack()
simulation_status = Label(frame_U,
                          text = "Simulation: READY",
                          font=("Arial",12,"bold"),
                          bg="#26364F",
                          fg="#F1F5F9",
                          bd=5,
                          relief=SUNKEN)
simulation_status.pack(pady=10,side=TOP,anchor = "w")

sim_L=Label(frame_L,text="Simulation Controls",font=("Arial",12,"bold"),bg="#26364F",fg="#F1F5F9",bd=3,relief=RAISED)
generate_b= Button(frame_L,
                   text="Generate Map",
                   font=("Arial",10,"bold"),
                   bg="#26364F",
                   fg="#94A3B8",
                   command = generate_map)
reset_b= Button(frame_L,
                   text="Reset Map",
                   font=("Arial",10,"bold"),
                   bg="#26364F",
                   fg="#94A3B8",
                   command = reset_map)
start_b= Button(frame_L,
                   text="Start Simulation",
                   font=("Arial",10,"bold"),
                   bg="#26364F",
                   fg="#94A3B8",
                   command = lambda: sim())

target_L=Label(frame_L,text="Target Controls",font=("Arial",12,"bold"),bg="#26364F",fg="#F1F5F9",bd=3,relief=RAISED)


target = Label(frame_L,text="Select Target",font=("Arial",10,"bold"),bg="#26364F",fg="#94A3B8",bd=3,relief=RAISED)

targets = get_targets()
target_var = StringVar()
target_var.set(targets[0])
target_dropdown = OptionMenu(frame_L, target_var, *targets)
target_dropdown.config(font=("Arial",10,"bold"),bg="#26364F",fg="#94A3B8",activebackground="#1E293B",activeforeground="#F1F5F9",bd=3,relief=RAISED)

charging_L = Label(frame_L,text="Charging Controls",font=("Arial",12,"bold"),bg="#26364F",fg="#F1F5F9",bd=3,relief=RAISED)
find_station_b = Button(frame_L,
                   text="Find Charging Station",
                   font=("Arial",10,"bold"),
                   bg="#26364F",
                   fg="#94A3B8",
                   command = m_charge)
charge_b = Button(frame_L,
                   text="Charge Robot",
                   font=("Arial",10,"bold"),
                   bg="#26364F",
                   fg="#94A3B8",
                   command=charge)
sim_L.pack(pady=10,padx=8)
generate_b.pack(pady=5)
reset_b.pack(pady=5)
start_b.pack(pady=5)
target_L.pack(fill=X,pady=(60,10),padx=8)
target.pack(fill=X,padx=20,pady=5)
target_dropdown.pack(pady=5)
charging_L.pack(fill=X,pady=(60,10),padx=8)
find_station_b.pack(pady=5)
charge_b.pack(pady=5)

robot_performance_L = Label(frame_L,
                    text="Robot Analysis",
                    font=('Arial',12,"bold"),
                    bg="#26364F",
                    fg="white",
                    bd = 3,
                    relief = RAISED)
robot_performance_L.pack(pady=(30,5),padx=8,fill=X)

robot_analysis_b = Button(frame_L,
                   text="Plot Robot Analysis",
                   font=('Arial',10,"bold"),
                   bg="#26364F",
                   fg="#94A3B8",
                   bd = 3,
                   relief = RAISED,
                   command=lambda: rp.plot_robot_analysis(rob.battery_history,rob.time_history))
robot_analysis_b.pack(pady=5)

status_L = Label(frame_R,
                 text = "ROBOT STATUS",
                 font = ("Arial",12,"bold"),
                 bg = "#26364F",
                 fg="#F1F5F9",
                 bd = 3,
                 relief = RAISED
)

status_L.grid(row=0,column=0,columnspan=2,pady=(10,40),padx=8,sticky="ew")

position_L = Label(frame_R,
                 text = "Position:",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
position_L.grid(row=2,column=0,pady=(10,5),padx=8,sticky="ew")
position_value = Label(frame_R,
                 text = "N/A",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
position_value.grid(row=2,column=1,pady=(10,5),padx=8,sticky="ew")

direction_L = Label(frame_R,
                 text = "Direction:",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
direction_L.grid(row=3,column=0,pady=5,padx=8,sticky="ew")
direction_value = Label(frame_R,
                 text = "N/A",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
direction_value.grid(row=3,column=1,pady=5,padx=8,sticky="ew")
battery_L = Label(frame_R,
                 text = "Battery Level:",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
battery_L.grid(row=4,column=0,pady=5,padx=8,sticky="ew")
battery_value = Label(frame_R,
                 text = "N/A",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
battery_value.grid(row=4,column=1,pady=5,padx=8,sticky="ew")

robot_name_E = Entry(frame_R,
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED,
                 width = 8
)
robot_name_E.grid(row=5,column=0,pady=5,padx=8,sticky="ew")
robot_name_E.insert(0,"Enter R Name")

submit_name_b = Button(frame_R,
                 text = "OK",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED,
                 command = submit_robot_name
)
submit_name_b.grid(row=5,column=1,pady=5,padx=8,sticky="ew")

sensors_L = Label(frame_R,
                 text = "Sensors",
                font = ("Arial",12,"bold"),
                    bg = "#26364F",
                    fg="#F1F5F9",
                    bd = 3,
                    relief = RAISED)
sensors_L.grid(row=7,column=0,columnspan=2,pady=(60,10),padx=8,sticky="ew")


north_L = Label(frame_R,
                 text = "North Sensor:",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
north_L.grid(row=8,column=0,pady=5,padx=8,sticky="ew")
north_value = Label(frame_R,
                 text = "N/A",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
north_value.grid(row=8,column=1,pady=5,padx=8,sticky="ew")
south_L = Label(frame_R,
                 text = "South Sensor:",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
south_L.grid(row=9,column=0,pady=5,padx=8,sticky="ew")
south_value = Label(frame_R,
                 text = "N/A",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
south_value.grid(row=9,column=1,pady=5,padx=8,sticky="ew")

east_L = Label(frame_R,
                 text = "East Sensor:",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
east_L.grid(row=10,column=0,pady=5,padx=8,sticky="ew")
east_value = Label(frame_R,
                 text = "N/A",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
east_value.grid(row=10,column=1,pady=5,padx=8,sticky="ew")
west_L = Label(frame_R,
                 text = "West Sensor:",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
west_L.grid(row=11,column=0,pady=5,padx=8,sticky="ew")
west_value = Label(frame_R,
                 text = "N/A",
                 font = ("Arial",10,"bold"),
                 bg = "#26364F",
                 fg="#94A3B8",
                 bd = 3,
                 relief = RAISED
)
west_value.grid(row=11,column=1,pady=5,padx=8,sticky="ew")

Save_load_L = Label(frame_R,
                    text = "Save/Load",
                    font = ("Arial",12,"bold"),
                    bg = "#26364F",
                    fg="#FFFFFF",
                    bd = 3,
                    relief = RAISED
)
Save_load_L.grid(row=13,column=0,columnspan=2,pady=(50,5),padx=8,sticky="ew")

save_button = Button(
    frame_R,
    text="Save",
    font=("Arial", 10, "bold"),
    bg="#26364F",
    fg="#94A3B8",
    command=save_current_simulation
)

load_button = Button(
    frame_R,
    text="Load",
    font=("Arial", 10, "bold"),
    bg="#26364F",
    fg="#94A3B8",
    command=load_saved_simulation
)

save_button.grid(row=14,column=0,pady=(5,5),padx=8,sticky="ew")
load_button.grid(row=15,column=0,pady=(5,5),padx=8,sticky="ew")

robot_status_L = Label(frame_D,
                    text = "Robot Status:",
                    font = ("Arial",12,"bold"),
                    bg = "#26364F",
                    fg="#F1F5F9",
                    bd = 3,
                    relief = RAISED
    )
robot_status_L.grid(row=0,column=0,pady=(10,10),padx=8,sticky="ew")
robot_status_value = Label(frame_D,
                    text = "N/A",
                    font = ("Arial",12,"bold"),
                    bg = "#26364F",
                    fg="#F1F5F9",
                    bd = 3,
                    relief = RAISED
    )
robot_status_value.grid(row=0,column=1,pady=(10,10),padx=8,sticky="ew")

robot_state_L = Label(frame_D,
                    text = "Robot State:",
                    font = ("Arial",12,"bold"),
                    bg = "#26364F",
                    fg="#F1F5F9",
                    bd = 3,
                    relief = RAISED
    )
robot_state_L.grid(row=1,column=0,pady=(10,10),padx=8,sticky="ew")
robot_state_value = Label(frame_D,
                    text = "N/A",
                    font = ("Arial",12,"bold"),
                    bg = "#26364F",
                    fg="#F1F5F9",
                    bd = 3,
                    relief = RAISED
    )
robot_state_value.grid(row=1,column=1,pady=(5,10),padx=8,sticky="ew")

time_taken_L = Label(frame_D,
                    text = "Time Taken:",
                    font = ("Arial",12,"bold"),
                    bg = "#26364F",
                    fg="#F1F5F9",
                    bd = 3,
                    relief = RAISED
    )
time_taken_L.grid(row=0,column=3,pady=(10,10),padx=(300,5),sticky="ew")
time_taken_value = Label(frame_D,
                    text = "N/A",
                    font = ("Arial",12,"bold"),
                    bg = "#26364F",
                    fg="#F1F5F9",
                    bd = 3,
                    relief = RAISED
    )
time_taken_value.grid(row=0,column=4,pady=(10,10),padx=5,sticky="w")


window.mainloop()
