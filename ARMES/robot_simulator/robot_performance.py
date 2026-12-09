import numpy as np
from random import randint
import matplotlib.pyplot as plt

def sensor_distance(distance_from_obstacle=30):
    N_distance = randint(1,distance_from_obstacle)
    S_distance = randint(1,distance_from_obstacle)
    E_distance = randint(1,distance_from_obstacle)
    W_distance = randint(1,distance_from_obstacle)

    for n in range(4):
        distances = np.array([E_distance,N_distance,S_distance,W_distance])

    return distances

def sensor_analysis(readings):
    sensor_readings = readings
    directions = ["east", "north", "west", "south"]
    average_distance = np.mean(sensor_readings,axis=0)

    return average_distance

def robot_analysis(battery,time):
    return battery,time

def compare_worlds(avg_time):
    return avg_time




def plot_robot_analysis(battery,time):
    plt.plot(battery,label="Battery Level",linestyle='--',marker='o')
    plt.plot(time,label="Time Taken",marker='s')
    plt.title('Robot Performance Analysis')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.show()

def plot_comparison(avg_time):
    plt.bar(range(len(avg_time)), avg_time, label="Average Time Taken")
    plt.title('Robot Performance Comparison')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.show()

def plot_sensor_analysis(sensor_readings):
    directions = ["East", "North", "West", "South"]
    plt.bar(directions, sensor_readings, color=['blue', 'orange', 'green', 'red'])
    plt.title('Sensor Readings')
    plt.ylabel('Distance from Obstacle')
    plt.grid(True, alpha=0.3)

    plt.show()

def plot_mean_distance(sensor_readings):
    mean_distance = sensor_readings 
    plt.bar(['Mean Distance'], mean_distance, color='purple')
    plt.title('Mean Distance from Obstacles')
    plt.ylabel('Distance')
    plt.grid(True, alpha=0.3)
    plt.show()


if __name__ == "__main__": 
    # plot_robot_analysis([100,90,80,70,60],[10,20,30,40,50])
    # plot_comparison([20,30,40,50])
    # plot_sensor_analysis([15, 25, 10, 20])
    print(sensor_distance())