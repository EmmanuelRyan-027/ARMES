import time
import world as w
import math
import astar_algorithm as a
import robot_performance as rp
import numpy as np


class Robot:
    set_directions = ["east", "north", "west", "south"]
    direction_index = 0  # Start facing east

    def __init__(self,name):
        self.name = name
        self.x = w.target_charging_coordinates["S"][0]
        self.y = w.target_charging_coordinates["S"][1]
        self.battery = 300
        self.direction = "east"
        self.status = "Robot Moving"
        self.state = "IDLE"
        self.readings =[]
        self.mean_distance = []
        self.battery_history = []
        self.time_history = []
        self.avg_time = []

    def consume_battery(self, amount):
        """Consume battery by a specified amount."""
        if self.battery - amount < 0:
            raise ValueError("Battery level cannot go below 0.")
        self.battery -= amount

    def charge_battery(self):
        if "C" not in w.my_world[self.y][self.x]:
            raise KeyError("Robot not at the charging station")

        """Charge the battery to full capacity."""
        while self.battery < 300:
            self.battery += 1
            time.sleep(1)  # Simulate charging time
        else:
            print("Fully Charged")

    

    def move(self,cords):
          # Consume battery for each move
        self.x,self.y = cords
        if w.my_world[self.y][self.x] == "~":
            self.consume_battery(5)
        else:
            self.consume_battery(2)

    def turn_left(self):
        self.consume_battery(1)  # Consume battery for turning
        self.direction_index = (self.direction_index + 1) % 4
        self.direction = self.set_directions[self.direction_index]
        

    def turn_right(self):
        self.consume_battery(1)  # Consume battery for turning
        self.direction_index = (self.direction_index - 1) % 4
        self.direction = self.set_directions[self.direction_index]
        

    def get_position(self):
        return self.x, self.y

    def get_name(self):
        return self.name

    def check_movement(self,a,b):
        x = w.is_valid_position(a,b)
        if x is True:
            return True
        elif x is None:
            if self.battery < 100:
                return False
            else:
                return True
        elif x is False:
            return False

    def check_surroundings(self):
        """Check the surroundings of the robot and return a dictionary with the status of each direction."""
        possible_moves = {}
        for direction in self.set_directions:
            if direction == "north":
                p = self.check_movement(self.x, self.y - 1)
                if p == 0:
                    continue
                c = "{},{}".format(self.x, self.y - 1)
                possible_moves[c] = [p,"north"]
                
            elif direction == "south":
                p = self.check_movement(self.x, self.y + 1)
                if p == 0:
                    continue
                c = "{},{}".format(self.x, self.y + 1)
                possible_moves[c] = [p,"south"]

            elif direction == "west":
                p= self.check_movement(self.x - 1, self.y)
                if p == 0:
                    continue
                c = "{},{}".format(self.x - 1, self.y)
                possible_moves[c] = [p,"west"]

            elif direction == "east":
                p= self.check_movement(self.x + 1, self.y)
                if p == 0:
                    continue
                c = "{},{}".format(self.x + 1, self.y)
                possible_moves[c] = [p,"east"]
        return possible_moves


def distance_to_target_charging(object,*coordinate):
    if len(coordinate) > 2:
        raise ValueError("You can provide only and X and Y value")
    """Calculate the distance from the robot's current position to a target or charging station."""
    if object not in w.target_charging_coordinates:
        raise ValueError("Invalid target or charging station identifier.")
    
    robot_x, robot_y = int(coordinate[0]), int(coordinate[1])
    target_x, target_y = w.target_charging_coordinates[object]
    difference_x = target_x - robot_x
    difference_y = target_y - robot_y
    distance = math.hypot(difference_x, difference_y)
    return distance

def distance_to_robot(robot1, robot2):
    """Calculate the distance between two robots."""
    x1, y1 = robot1.get_position()
    x2, y2 = robot2.get_position()
    difference_x = x2 - x1
    difference_y = y2 - y1
    distance = math.hypot(difference_x, difference_y)
    return distance

def move_to_charging_station(robot,on_step = None):
    shortest_distance = math.hypot(10, 15)
    closest_CS =""
    for object,coordinate in w.target_charging_coordinates.items():
        if "C" in object:
            n = distance_to_target_charging(object,robot.x,robot.y)
            if n < shortest_distance:
                shortest_distance = n
                closest_CS = object
    target1 = closest_CS
    path = a.find_path(robot,target1)
    n = 0
    end2 = w.target_charging_coordinates[target1]
    
    while robot.get_position() != end2:
        robot.state = "NAVIGATING"
        if on_step:
            on_step()

        cells = robot.check_surroundings()
        valid_cells = []
        distance_to_traget = []
        possible_direction = []
        for coordinates,cell in cells.items():
            if cell[0] is True:
                valid_cells.append(tuple(coordinates.split(",")))
                possible_direction.append(cell[1])
        if not valid_cells:
            print("Robot has no valid moves.")
            break
        for cord in valid_cells:
            d = distance_to_target_charging(target1,cord[0],cord[1])
            distance_to_traget.append(d)
        lower_distance = min(distance_to_traget)
        index = distance_to_traget.index(lower_distance)
        direction_new = possible_direction[index]
        direction2 = 0
        direction_old = robot.direction
        direction1 = 0
        if direction_old == "north":
            direction1 = 1
        elif direction_old == "east":
            direction1 = 2
        elif direction_old == "south":
            direction1 = 3
        elif direction_old == "west":
            direction1 = 4
        if on_step:
            on_step()

        if direction_new == "north":
            direction2 = 1
        elif direction_new == "east":
            direction2 = 2
        elif direction_new == "south":
            direction2 = 3
        elif direction_new == "west":
            direction2 = 4
        robot.battery_history.append(robot.battery)
        if on_step:
            on_step()
        time.sleep(1)  # Add a delay to simulate time taken for each move     
        while direction1 != direction2:
            robot.state = "AVOIDING"
            if on_step:
                on_step()
            if direction2 < direction1:
                time.sleep(0.6)  # Add a delay to simulate time taken for each move
                robot.turn_left()
                direction1 -=1
            elif direction2 > direction1:
                time.sleep(0.6)  # Add a delay to simulate time taken for each move
                robot.turn_right()
                direction1 +=1
        time.sleep(0.6)  # Add a delay to simulate time taken for each move
        robot.readings= np.append(robot.readings,rp.sensor_distance(),axis=0)
        robot.mean_distance.append(rp.sensor_analysis(robot.readings))
        robot.move(path[n])
        robot.battery_history.append(robot.battery)
        n +=1
        if on_step:
            on_step()
        print(robot.get_position())
                
    print(f"{robot.name} has reached {target1}")

def r_charge(robot,on_step=None):
    robot.state = "CHARGING"
    if on_step:
        on_step()
    robot.charge_battery()
    robot.state = "CHARGED"
    if on_step:
        on_step()
    
        
# Simulation function

def simulate(robot,target, on_step=None):
    
    time.sleep(1)  # Add a delay to simulate time taken for each move
    end1 = w.target_charging_coordinates[target]
    n = 0
    path = a.find_path(robot,target)
    while robot.get_position() != end1:
        robot.state = "NAVIGATING"
        if on_step:
            on_step()
        if robot.battery <= 150:
            move_to_charging_station(robot)

        cells = robot.check_surroundings()
        valid_cells = []
        distance_to_traget = []
        possible_direction = []
        for coordinates,cell in cells.items():
            if cell[0] is True:
                valid_cells.append(tuple(coordinates.split(",")))
                possible_direction.append(cell[1])
        if not valid_cells:
            print("Robot has no valid moves.")
            break
        for cord in valid_cells:
            d = distance_to_target_charging(target,cord[0],cord[1])
            distance_to_traget.append(d)
        lower_distance = min(distance_to_traget)
        index = distance_to_traget.index(lower_distance)
        direction_new = possible_direction[index]
        direction2 = 0
        direction_old = robot.direction
        direction1 = 0
        if direction_old == "north":
            direction1 = 1
        elif direction_old == "east":
            direction1 = 2
        elif direction_old == "south":
            direction1 = 3
        elif direction_old == "west":
            direction1 = 4

        if on_step:
            on_step()

        if direction_new == "north":
            direction2 = 1
        elif direction_new == "east":
            direction2 = 2
        elif direction_new == "south":
            direction2 = 3
        elif direction_new == "west":
            direction2 = 4

        robot.battery_history.append(robot.battery)
        if on_step:
            on_step()
        time.sleep(1)  # Add a delay to simulate time taken for each move
        while direction1 != direction2:
            robot.state = "AVOIDING"
            if direction2 < direction1:
                time.sleep(0.6)  # Add a delay to simulate time taken for each move
                robot.turn_left()
                direction1 -=1
                if on_step:
                    on_step()
            elif direction2 > direction1:
                time.sleep(0.6)  # Add a delay to simulate time taken for each move
                robot.turn_right()
                direction1 +=1
                if on_step:
                    on_step()
        time.sleep(0.6)  # Add a delay to simulate time taken for each move
        robot.readings = np.append(robot.readings, rp.sensor_distance())
        robot.mean_distance.append(rp.sensor_analysis(robot.readings))
        robot.move(path[n])
        robot.battery_history.append(robot.battery)
        n+=1
        print(robot.get_position())
        if on_step:
            on_step()
    
    print(f"{robot.name} has reached {target}")
    robot.state = "COMPLETED"
    robot.status = "Robot Done Moving"

    if on_step:
        on_step()

            
if __name__ =="__main__":
    robot1 = Robot("Alpha")
    robot2 = Robot("Beta")

    simulate(robot1,"X5")
    # print(robot1.battery)
    # #move_to_charging_station(robot1)
    
    # print(robot1.battery)
    #print(robot1.check_surroundings())