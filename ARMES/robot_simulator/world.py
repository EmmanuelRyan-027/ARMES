# This world is a 2D grid that represents the environment in which the robot operates. Each cell in the grid can be empty or contain an obstacle. The robot can move in four directions: up, down, left, and right.
# This is a 10 by 15 grid
# Meaning of the symbols:
# . = empty space
# # = obstacle
# ~ = mud
# ! = danger zone
# C = charging station
# X = target
# S = spawn point
# D = despawn point
import random


default_world = [
    ['.', '#', '.', '.', '!', '.', '.', '.', '.', '!', 'X1', '.', '.', '.', '.'],
    ['.', '#', '#', '~', '.', '.', '#', '.', '.', '.', '.', '.', '.', '~', '.'],
    ['.', '.', '.', '~', '.', 'X2', '#', 'X3', '#', '.', '#', '#', '#', '.', '.'],
    ['~', '.', '.', '~', '.', '#', '#', '#', '.', '.', '#', 'C2', '#', '.', 'X4'],
    ['.', '.', '.', '.', '.', '#', '.', '.', '.', '.', '#', '.', '#', '#', '.'],
    ['S', '.', '#', '.', '.', '.', '.', '!', '.', '.', '.', '.', '#', '.', '.'],
    ['.', '#', '#', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '!'],
    ['.', '#', '#', '.', '#', '#', '~', '~', '~', '.', '.', '.', '.', '.', '.'],
    ['.', '.', 'C1', '.', '#', '#', '.', '.', '#', '!', '.', '.', '!', '#', '.'],
    ['~', '.', '.', '.', '.', 'X5', '.', '#', '.', 'X6', '.', '~', '.', '.', '.']
    ]

my_world = default_world

target_charging_coordinates = {
    "S": (0, 5),
    "C1": (2, 8),
    "C2": (11, 3),
    "X1": (10, 0),
    "X2": (5, 2),
    "X3": (7, 2),
    "X4": (11, 3),
    "X5": (5, 9),
    "X6": (9, 9)
}

def is_valid_position(x, y):
    """Check if the position (x, y) is valid within the world grid."""
    if y < 0 or y >= len(my_world) or x < 0 or x >= len(my_world[0]):
        return 0
    n = my_world[y][x]
    if n == "." or n == "C1" or n == "C2" or n == "C3" or n == "X1" or n == "X2" or n == "X3" or n == "X4" or n == "X5" or n == "X6" or n == "S":
        return True
    elif n == "~":
        return None
    elif n == "!" or n == "#":
        return False   

def get_all_cell_position(world):
    all_positions = {}
    """Get the (x, y) position of every cell in the world grid."""
    for y, row in enumerate(world):
        for x, value in enumerate(row):
            all_positions[value] = (x, y)
    del all_positions["."]
    del all_positions["#"]
    del all_positions["~"]
    del all_positions["!"]
    return all_positions
 
def set_default_reset_world():
    global my_world
    my_world = default_world


# def generate_world(total_obstructions):
#     global my_world
#     if total_obstructions > 90 or total_obstructions <=20:
#         raise ValueError("Total obstructions cannot exceed 90 or be negative.")
#     # Create a new world with the same dimensions as the default world
#     new_world = [['.' for _ in range(len(default_world[0]))] for _ in range(len(default_world))]
#     #Randomly place obstacles, mud, danger zones, charging stations, and targets in the new world
#     t = random.randint(1, 6)
#     c = random.randint(1, 3)
#     c_list = [f"{i}" for i in range(1, c + 1)]
#     t_list = [f"{i}" for i in range(1, t + 1)]
#     n_t = 0
#     n_c = 0
#     n_s = 0
#     n_o = total_obstructions
#     occurance_o = 0
#     occurance_ob = 0
#     objects = ["#", "~", "!", "C", "X", "S"]
#     for y in range(len(new_world)):
#         for x in range(len(new_world[0])):
#             z = ""
#             f ='.'
#             random.shuffle(objects)
#             obj = random.choice(objects)
#             if obj == "C":
#                 if n_c < c:
#                     z = f"C{c_list[n_c]}"
#                     n_c += 1
#                 else:
#                     #objects.remove("C")
#                     new_world[y][x] = "."

#             elif obj == "X":
#                 if n_t < t:
#                     z = f"X{t_list[n_t]}"
#                     n_t += 1
#                 else:
#                     #objects.remove("X")
#                     new_world[y][x] = "."

#             elif obj == "S":
#                 if n_s < 1:
#                     z = "S"
#                     n_s += 1
#                 else:
#                     #objects.remove("S")
#                     new_world[y][x] = "."

#             elif 0 < n_o <= total_obstructions:
#                 f = obj
#                 n_o -= 1
            

#             if z == "C1" or z == "C2" or z == "X1" or z == "X2" or z == "X3" or z == "X4" or z == "X5" or z == "X6" or z == "S":
#                 occurance_o += 1
#                 if occurance_o < 2:
#                     new_world[y][x] = z
#                 else:
#                     if "C" in z:
#                         n_c -=1
#                     elif "X" in z:
#                         n_t -= 1
#                     elif "S" in z:
#                         n_s-= 1
#             else:
#                 k = math.ceil(total_obstructions/10)
#                 occurance_ob +=1
#                 if occurance_ob < k+1:
#                     new_world[y][x]=f
                
                

                       
#         occurance_o = 0
#         occurance_ob = 0
#     my_world = new_world

def generate_world(total_obstructions=50):
  
    global my_world
 
    if total_obstructions > 50 or total_obstructions <= 20:
        raise ValueError("Total obstructions cannot exceed 50 or be less than 21.")
 
    rows = len(default_world)
    cols = len(default_world[0])
    new_world = [['.' for _ in range(cols)] for _ in range(rows)]
 
    t = random.randint(1, 6)   # number of targets
    c = random.randint(1, 3)   # number of charging stations
 
    all_cells = [(x, y) for y in range(rows) for x in range(cols)]
    random.shuffle(all_cells)
 
    def place_marker(label):
        while all_cells:
            x, y = all_cells.pop()
            if new_world[y][x] == '.':
                new_world[y][x] = label
                return
        raise RuntimeError("Ran out of space while placing markers")
 
    place_marker("S")
    for i in range(1, c + 1):
        place_marker(f"C{i}")
    for i in range(1, t + 1):
        place_marker(f"X{i}")
 
    remaining_cells = set(all_cells)  # empty cells still free for terrain
 
    n_obstacles = round(total_obstructions * 0.55)
    n_mud = round(total_obstructions * 0.30)
    n_danger = max(0, total_obstructions - n_obstacles - n_mud)
 
    def in_bounds(x, y):
        return 0 <= x < cols and 0 <= y < rows
 
    def grow_clusters(symbol, budget, min_len, max_len):
        """Lay down short straight runs of `symbol` (walls/patches) on empty
        cells until `budget` cells are filled or space runs out."""
        placed = 0
        safety = budget * 25  # prevents an infinite loop on a near-full grid
        while placed < budget and remaining_cells and safety > 0:
            safety -= 1
            x, y = random.choice(tuple(remaining_cells))
            if new_world[y][x] != '.':
                remaining_cells.discard((x, y))
                continue
            length = random.randint(min_len, max_len)
            dx, dy = random.choice([(1, 0), (0, 1)])  # horizontal or vertical run
            cx, cy = x, y
            run = []
            for _ in range(length):
                if not in_bounds(cx, cy) or new_world[cy][cx] != '.':
                    break
                run.append((cx, cy))
                cx, cy = cx + dx, cy + dy
            for (fx, fy) in run:
                if placed >= budget:
                    break
                new_world[fy][fx] = symbol
                remaining_cells.discard((fx, fy))
                placed += 1
        return placed
 
    grow_clusters("#", n_obstacles, min_len=2, max_len=4)
 
    grow_clusters("~", n_mud, min_len=2, max_len=3)
 
    placed_danger = 0
    safety = n_danger * 25
    while placed_danger < n_danger and remaining_cells and safety > 0:
        safety -= 1
        x, y = random.choice(tuple(remaining_cells))
        remaining_cells.discard((x, y))
        if new_world[y][x] == '.':
            new_world[y][x] = "!"
            placed_danger += 1
 
    my_world = new_world

def use_default_world():
    global target_charging_coordinates
    set_default_reset_world()
    target_charging_coordinates = get_all_cell_position(my_world)

def use_generated_world(total_obstructions=90):
    global target_charging_coordinates
    generate_world(total_obstructions)
    target_charging_coordinates = get_all_cell_position(my_world)


if __name__ == "__main__": 
    generate_world()
    for x in my_world:
        print(x)