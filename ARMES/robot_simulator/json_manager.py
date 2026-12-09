
import json
from pathlib import Path
from datetime import datetime


SAVE_DIRECTORY = Path("saved_simulations")


def save_simulation(robot, world, filename="simulation.json", target=None, statistics=None):

    SAVE_DIRECTORY.mkdir(exist_ok=True)
    file_path = SAVE_DIRECTORY / filename

    data = {
        "simulation_info": {
            "project": "ARMES",
            "saved_at": datetime.now().isoformat(),
            "version": 1
        },

        "world": {
            "grid": world.my_world,
            "height": len(world.my_world),
            "width": len(world.my_world[0]) if world.my_world else 0
        },

        "robot": {
            "name": robot.name,
            "position": {
                "x": robot.x,
                "y": robot.y
            },
            "direction": robot.direction,
            "battery": robot.battery,
            "state": robot.state,
            "status": robot.status
        },

        "target": target,

        "statistics": statistics or {}
    }

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    return file_path


def load_simulation(filename="simulation.json"):

    file_path = SAVE_DIRECTORY / filename
    if not file_path.exists():
        raise FileNotFoundError(f"Save file not found: {file_path}")
    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data


def restore_robot(robot, data):
    robot_data = data["robot"]

    robot.x = robot_data["position"]["x"]
    robot.y = robot_data["position"]["y"]
    robot.direction = robot_data["direction"]
    robot.battery = robot_data["battery"]
    robot.state = robot_data["state"]
    robot.status = robot_data["status"]

    return robot


def restore_world(world_module, data):
    world_module.my_world = data["world"]["grid"]
    return world_module.my_world

def get_saved_simulations():
    SAVE_DIRECTORY.mkdir(exist_ok=True)

    return [
        file.name
        for file in SAVE_DIRECTORY.glob("*.json")
    ]
