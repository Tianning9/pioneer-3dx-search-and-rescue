# Search and Rescue with the Pioneer 3-DX

This undergraduate robotics project used a single Pioneer 3-DX to map an unknown indoor environment, detect people with an RGB-D camera, and navigate to their recorded locations in sequence.

## Hardware and Software

- Mobile robot: Pioneer 3-DX
- Laser scanner: Hokuyo UST-10LX
- RGB-D camera: Kinect v2 (Xbox One)
- Original software environment: Ubuntu 18.04 and ROS Melodic
- Main packages used in the project:  `rosaria`, `move_base`, `explore_lite`, `p3dx_navigation`, and `depth_yolo`

## Before Running

1. Connect and power on the robot, laser scanner, and camera.
2. Install the project dependencies and build the ROS workspace.
3. Configure the hardware connections and any required ROS network settings.

The ROS workspace is the `pro` folder inside this repository.
Replace the example path below with the path to your local `pro` folder:

```bash
export ROBOT_WS="/absolute/path/to/pioneer-3dx-search-and-rescue/pro"
cd "$ROBOT_WS"
source "$ROBOT_WS/devel/setup.bash"
```
Run these setup commands in each new terminal before running
the project commands.

Open a separate terminal for each command that continues running, such as a `roslaunch` command. Keep the required processes running while completing the following steps.

## 1. Start the Robot and Sensors

Start the robot/laser setup used in the project:

```bash
roslaunch p3dx_navigation pioneer.launch
```

Open RViz:

```bash
roslaunch p3dx_navigation Rviz_p3dx.launch
```

Start the camera and object-detection pipeline:

```bash
roslaunch depth_yolo depth_yolo.launch
```

Expected result: RViz displays the robot and available sensor data. The YOLO window shows the Kinect camera view with bounding boxes around detected people.

## 2. Build the Map

From the workspace folder (`pro`), start exploration:

```bash
roslaunch src/my_navigation_pkg/launch/exploration.launch
```

Monitor the robot's movement and map construction in RViz. If the robot stops making progress before mapping is complete, use **2D Nav Goal** to select
a reachable position and heading toward an unexplored area. Repeat as needed.

To record people's positions during exploration, start Step 3
while mapping is still running.

Once mapping is complete, leave the mapping process running. In a separate terminal with the workspace environment loaded, run the following commands to save the map in the workspace’s `maps` folder.

```bash
mkdir -p "$ROBOT_WS/maps"
rosrun map_server map_saver -f "$ROBOT_WS/maps/map"
```
This saves two files:

- `maps/map.pgm`: the map image.
- `maps/map.yaml`: the map metadata used when loading the map for navigation.

For navigation using the saved map, configure the map-loading
node in `move_base_rosaria.launch` to load
`maps/map.yaml` from this workspace.

## 3. Detect People and Record Their Positions

During exploration, keep the camera and person-detection processes running. Open a separate terminal, load the workspace environment, and start the listener:

```bash
rosrun depth_yolo listener.py
```

The detection process combines YOLO person detections with depth measurements from the Kinect camera to estimate each detected person's position. The listener receives these estimates on `/objInfo` and keeps a list of positions in memory. It publishes the x coordinates on `array1` and the corresponding y coordinates on `array2`.

## 4. Navigate to the Recorded Points in Sequence

After mapping, choose one of the following ways to supply the recorded positions. 
Run each command in a separate terminal with the workspace environment loaded.

### A.  Use the positions from the detection step (Step 3)

Leave `listener.py` running so it can supply the recorded positions to `subscribe.py`.

When switching from exploration to waypoint navigation, stop the process that sends exploration goals. Keep `move_base`, the robot drivers, and the processes
providing the map and the robot's pose running. If the robot is too far from the recorded area for the planner to find a path, use **2D Nav Goal** in RViz to move
it closer. Let that goal finish before starting the waypoint sequence.

### B. Use a saved map and previously recorded positions

Configure `move_base_rosaria.launch` to load the `map.yaml` saved in Step 2.
Keep `map.pgm` alongside it. Start the saved-map navigation setup after stopping any earlier instance of `move_base`:

```bash
roslaunch p3dx_navigation move_base_rosaria.launch
```
Confirm in RViz that the robot's displayed position and heading match its physical pose on the saved map. 
Use the recorded-position publisher for this option:

```bash
rosrun depth_yolo publish.py
```
### Start the waypoint sequence

Before starting, check that both coordinate lists are being published:

```bash
rostopic echo -n 1 array1
rostopic echo -n 1 array2
```
Both lists must be nonempty and have the same number of entries. Each x value pairs with the y value at the same index. Before starting navigation, confirm that each (x, y) pair matches the person’s observed location on the active map.

Then run:
```bash
rosrun depth_yolo subscribe.py
```

`subscribe.py` sends one navigation goal at a time. It follows the recorded points in order, then retraces the route to the first point (for example, 1 → 2 → 3 → 2 → 1). If a goal fails or times out, the script continues.
When `finish the work` appears, check the last `Success so far` count to see how many goal attempts succeeded.

## Experiment Notes

- **Low obstacles.** The laser scanner could miss obstacles below its scan plane, such as table crossbars. During testing, we reduced the robot’s speed and added intermediate waypoints to improve navigation.
- **Predefined waypoint demo.**  The separate `p3dx_navigation/multiple_nav.py` demonstration visited predefined waypoints; it is distinct from the detected-person workflow above.
- **Future work.** Multiple robots could explore different areas, merge their maps and recorded person locations, and divide the navigation goals among them.

## Demonstration and Credits

![RViz map beside the Kinect camera view with YOLO person detections](image.png)
*Left: YOLO person detections in the Kinect camera view. Right: the map displayed in RViz.*

**Author:** Tianning Li and Ruoyu Zhou
