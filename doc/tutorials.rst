Tutorials
=========

Each tutorial uses several terminals.
Source your ROS 2 installation in each new terminal.

.. contents::
   :local:

Driving turtlesim
-----------------

``turtlesim`` is a small simulator with a turtle that moves with
``geometry_msgs/msg/Twist`` messages on ``/turtle1/cmd_vel``.

1. In the first terminal, start the simulator:

   .. code-block:: console

      $ ros2 run turtlesim turtlesim_node

2. In a second terminal, start ``rqt_robot_steering`` on the topic of the
   turtle.
   ``turtlesim`` expects ``Twist``, so turn off the stamped messages:

   .. code-block:: console

      $ ros2 run rqt_robot_steering rqt_robot_steering --ros-args -p default_topic:=/turtle1/cmd_vel -p default_stamped:=false

3. Click the ``0`` button next to the vertical slider, so that the keyboard
   shortcuts work.
   Press ``Shift+W`` ten times and ``Shift+A`` ten times.
   The velocities are now 1.00 m/s and 1.00 rad/s, and the turtle draws a
   circle to the left:

   .. image:: images/turtlesim.png
      :alt: rqt_robot_steering at 1.00 m/s and 1.00 rad/s next to turtlesim,
            where the turtle draws a circle.

4. Press ``Space``.
   The turtle stops.

5. Stop both programs with ``Ctrl+C``.

Checking the published messages
-------------------------------

1. In the first terminal, start ``rqt_robot_steering`` with the default
   settings.
   It publishes ``TwistStamped`` messages on ``/cmd_vel``:

   .. code-block:: console

      $ ros2 run rqt_robot_steering rqt_robot_steering --clear-config

2. In a second terminal, print the messages:

   .. code-block:: console

      $ ros2 topic echo /cmd_vel

3. Click the ``0`` button next to the vertical slider and press ``W``
   twice.
   The second terminal prints a message every 100 ms with the new velocity:

   .. code-block:: console

      header:
        stamp:
          sec: 1765800000
          nanosec: 835127076
        frame_id: ''
      twist:
        linear:
          x: 0.02
          y: 0.0
          z: 0.0
        angular:
          x: 0.0
          y: 0.0
          z: 0.0
      ---

4. Press ``Space``.
   The second terminal prints one last message with ``x: 0.0`` and then
   nothing more: the zero command is sent only once.

5. Stop both programs with ``Ctrl+C``.

Changing the topic and saving it
--------------------------------

The topic, the *stamped* option and the limits can also be changed in the
window, and they are saved for the next time.

1. In the first terminal, start the simulator:

   .. code-block:: console

      $ ros2 run turtlesim turtlesim_node

2. In a second terminal, start ``rqt_robot_steering`` without parameters:

   .. code-block:: console

      $ ros2 run rqt_robot_steering rqt_robot_steering

3. In the window:

   * replace the topic with ``/turtle1/cmd_vel``;
   * uncheck *stamped*;
   * set the maximum linear velocity (next to the top of the vertical slider)
     to ``0.50``.

4. Click the ``0`` button next to the vertical slider, so that the keys are
   not typed into the field, and drive the turtle with ``W`` and ``A``.
   The linear velocity does not go above 0.50 m/s.

5. Stop ``rqt_robot_steering`` with ``Ctrl+C`` and start it again with the
   same command as in step 2.
   The topic, the *stamped* option and the maximum velocity are restored, so
   the turtle can be driven again right away.

6. Stop both programs with ``Ctrl+C``.
