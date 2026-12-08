# Talking to a Robot: LLM-Driven Control of a ROS 2 Rover (Simulation & Real Hardware)

> A **ROS 2 Humble** workspace for Waveshare UGV rovers that lets you control the robot in **natural language**. A local LLM (**Gemma 2 via Ollama**) turns chat messages into structured motion commands, and a **safety-gated code executor** runs LLM-generated Python on the robot only after static analysis. Everything can be tested in **Gazebo** with SLAM and Nav2 before it touches real hardware.

![ROS 2](https://img.shields.io/badge/ROS%202-Humble-22314e)
![Gazebo](https://img.shields.io/badge/Gazebo-simulation-f58113)
![Ollama](https://img.shields.io/badge/Ollama-Gemma%202-000000)
![Nav2](https://img.shields.io/badge/Nav2-navigation-3b8b3b)
![Python](https://img.shields.io/badge/Python-3.10-blue)

<p align="center">
  <img src="images/Gazebo%20house%20world.png" width="48%" alt="Gazebo house world"/>
  <img src="images/Gazebo%20rtabmap%203D%20navigation.png" width="48%" alt="RTAB-Map 3D navigation in Gazebo"/>
</p>

---

## Overview

Large language models can turn instructions like *"move two metres forward, then turn left 30 degrees"* into robot actions. Letting a model drive a physical robot raises two engineering questions:

1. **Interface:** how do you turn free-form text into commands the robot stack understands?
2. **Safety:** how do you stop an LLM's output from doing something harmful when it runs on the robot?

This project explores both on a differential-drive rover (UGV Rover, UGV Beast and RaspRover models), first in simulation and then on hardware.

## System Architecture

```
 ┌──────────────┐   HTTP/stream   ┌──────────────────┐
 │  Web chat UI │ ──────────────► │  Ollama (Gemma 2) │   few-shot prompt → JSON command
 │ (Flask:5000) │ ◄────────────── │   local LLM       │
 └──────┬───────┘                 └──────────────────┘
        │ parse ```json``` block
        ▼
 ┌──────────────────┐  ROS 2 action   ┌───────────────────┐       /cmd_vel
 │  ugv_chat_ai node │ ─────────────► │ behavior server    │ ─────────────────► Rover / Gazebo
 └──────────────────┘   "behavior"    │ (drive, spin, stop)│
                                      └───────────────────┘

 LLM-generated Python ──► /llm_code_input ──► ugv_code_executor
                                              ├─ AST static checks (no imports, no exec/eval/open)
                                              ├─ restricted execution context (print, send_velocity)
                                              └─ publishes Twist on /cmd_vel
```

### 1. Natural-language → behaviour (`ugv_chat_ai`)
- A Flask web app streams the conversation to a local **Ollama** server running **Gemma 2**.
- A **few-shot prompt** (`tips`) restricts the model to a small JSON command language:
  `{"T": 1, "type": "drive_on_heading" | "back_up" | "spin" | "stop", "data": <number>}`.
- The response is parsed for a fenced JSON block and sent as a goal to the robot's **`Behavior` ROS 2 action server**.

### 2. Safety-gated code execution (`ugv_code_executor`)
For tasks that a fixed command set can't express, the LLM can emit **Python**. Before it runs, the `CodeExecutorNode`:
- **Parses the code into an AST** and rejects any `import`, and any call to `exec`, `eval`, `open`, `input` or `__import__`.
- Runs accepted code in a **restricted execution context** that exposes only whitelisted robot functions (`print` routed to the ROS logger, and `send_velocity`).
- Publishes resulting motion as `geometry_msgs/Twist` on `/cmd_vel`.
- Ships with **unit tests** (safe vs. unsafe code) and an **end-to-end ROS test** that publishes code to `/llm_code_input` and checks that a forward velocity command appears on `/cmd_vel`.
- A standalone `static_checks.py` CLI can vet generated scripts in CI (`SAFE` / `UNSAFE` exit codes).

### 3. Simulation, mapping and navigation
- **Gazebo** worlds (house, empty, several **maze** layouts) with the full rover URDF.
- **2D SLAM** with **Cartographer** and **GMapping**, **3D RGB-D SLAM** with **RTAB-Map**, and scripts to save the maps.
- **Nav2** navigation with TEB local planner, EMCL2 localisation and **explore_lite** autonomous exploration. Waypoints are saved to `map_points.txt`.
- **Vision:** AprilTag detection and tracking, colour tracking, and MediaPipe **gesture control**.
- Keyboard and joystick teleoperation, plus a web dashboard (Vizanti).

<p align="center">
  <img src="images/Gazebo%202D%20mapping.png" width="32%" alt="2D mapping"/>
  <img src="images/Cartographer%20pure_localization.png" width="32%" alt="Cartographer localization"/>
  <img src="images/APIELTAG%20object%20tracking.jpg" width="32%" alt="AprilTag tracking"/>
</p>

## Repository Structure

```
LLM-Controlled-Rover-ROS2/
├── src/
│   ├── ugv_main/
│   │   ├── ugv_chat_ai/         # Flask + Ollama chat → ROS 2 Behavior action
│   │   ├── ugv_code_executor/   # Safety-gated execution of LLM-generated Python (+ tests)
│   │   ├── ugv_bringup/         # Drivers, sensor bringup, EKF
│   │   ├── ugv_base_node/       # Differential-drive kinematics / odometry
│   │   ├── ugv_description/     # URDF models (rasp_rover, ugv_rover, ugv_beast)
│   │   ├── ugv_gazebo/          # Simulation worlds + launch files
│   │   ├── ugv_slam/            # Cartographer, GMapping, RTAB-Map
│   │   ├── ugv_nav/             # Nav2 configuration and launch files
│   │   ├── ugv_vision/          # AprilTag, colour tracking, gesture control
│   │   ├── ugv_tools/           # Keyboard, joystick and behaviour control
│   │   ├── ugv_interface/       # Custom messages and actions (Behavior)
│   │   └── ugv_web_app/         # Web interface
│   └── ugv_else/                # Third-party dependencies (apriltag, cartographer, teb, …)
├── ugv_maze.world               # Maze world for simulation experiments
├── map_points.txt               # Saved navigation waypoints
├── build_*.sh, save_*_map*.sh   # Build and map-saving helpers
└── docs/SETUP.md                # Full installation & usage guide (Docker, robots, SLAM, Nav2)
```

## Quick Start (Simulation)

```bash
# 1. Build (ROS 2 Humble, Ubuntu 22.04)
cd ~/ugv_ws && . build_first.sh

# 2. Launch the rover in Gazebo
export UGV_MODEL=ugv_rover
ros2 launch ugv_gazebo bringup.launch.py

# 3. Start the safety-gated executor and send it some code
ros2 launch ugv_code_executor code_executor.launch.py
ros2 topic pub --once /llm_code_input std_msgs/msg/String "{data: 'print(\"hi\")\nsend_velocity()'}"

# 4. Natural-language control (requires an Ollama server with gemma2)
ros2 run ugv_chat_ai app        # then open http://localhost:5000
```

The full guide (Docker on the robot, remote access, SLAM, navigation, vision) is in **[docs/SETUP.md](docs/SETUP.md)**.

## What I Learned
- **Limit the LLM's output to a small command language.** A few-shot prompt with a strict JSON schema is much more reliable than free-form instructions.
- **Treat model output as untrusted input.** Static analysis plus a restricted runtime is a practical first line of defence before a model can move a real robot.
- **Simulate first.** Gazebo, SLAM and Nav2 let you iterate on language-driven behaviours without risking hardware.

## Limitations & Roadmap
- The AST checks are a **first layer, not a sandbox**. Python's built-ins remain reachable through attribute access, so a production version should run code in an isolated process with an explicit `__builtins__` whitelist, time and resource limits, and a **human-in-the-loop confirmation** step (stubbed in the code).
- The Ollama endpoint is hard-coded. It should move to a ROS parameter or an environment variable.
- **Planned: retrieval-augmented prompting (RAG).** Retrieve the relevant robot API docs, map waypoints and command examples at query time, so the LLM can produce richer, grounded plans (e.g. *"go to point B"*).

## Credits
Built on the open-source [Waveshare UGV ROS 2 workspace](https://github.com/DUDULRX/ugv_ws/tree/ros2-humble) and the third-party packages under `src/ugv_else` (each under its own licence).

## Tech Stack

ROS 2 Humble · Python · Gazebo · Nav2 · Cartographer · GMapping · RTAB-Map · Ollama (Gemma 2) · Flask · MediaPipe · AprilTag · Docker
