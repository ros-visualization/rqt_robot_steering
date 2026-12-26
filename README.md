# rqt_robot_steering

`rqt_robot_steering` is an [rqt](https://docs.ros.org/en/rolling/p/rqt/) plugin to drive a mobile robot by hand.
It publishes a `geometry_msgs/msg/TwistStamped` (or `Twist`) message with the X linear and Z angular velocities, for 2D navigation.

![rqt_robot_steering](https://raw.githubusercontent.com/ros-visualization/rqt_robot_steering/rolling/doc/images/overview.png)

```console
$ ros2 run rqt_robot_steering rqt_robot_steering
```

By default it publishes on `/cmd_vel`.
Robots use different topic names and message types, so set them in the window or with parameters, for example for `turtlesim`:

```console
$ ros2 run rqt_robot_steering rqt_robot_steering --ros-args -p default_topic:=/turtle1/cmd_vel -p default_stamped:=false
```

The topic, the message type and the velocity limits are saved in `~/.config/ros.org/rqt_gui.ini` and restored the next time.

See the [documentation](https://docs.ros.org/en/rolling/p/rqt_robot_steering/) for the user guide, the keyboard shortcuts, the parameters and the tutorials.
