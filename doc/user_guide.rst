Using rqt_robot_steering
========================

``rqt_robot_steering`` is an `rqt <https://docs.ros.org/en/rolling/p/rqt/>`_
plugin to drive a mobile robot by hand.
It publishes a linear velocity (forward and backward) and an angular velocity
(turning) as ``geometry_msgs/msg/TwistStamped`` or ``geometry_msgs/msg/Twist``
messages, by default on ``/cmd_vel``.

.. image:: images/overview.png
   :alt: rqt_robot_steering with a linear velocity of 0.50 m/s and an angular
         velocity of 0.30 rad/s.

How it works
------------

.. image:: images/data_flow.png
   :width: 260px
   :alt: The sliders, buttons and keyboard set the velocities. Every 100 ms a
         Twist or TwistStamped message is published; when both velocities are
         zero, the zero message is sent only once.

* The message is published every 100 ms, and also each time a value changes.
* Only ``linear.x`` and ``angular.z`` are set; the other fields are 0.
  A positive ``angular.z`` turns the robot to the left.
* When both velocities are 0, one message with zeros is sent and then nothing
  more, so that another node (for example a navigation stack or a joystick
  driver) can take control of the robot.
* ``TwistStamped`` messages have the current time in ``header.stamp`` and an
  empty ``header.frame_id``.
* When the plugin is closed while the robot is moving, it sends one message
  with zeros, so that the robot stops.
  This is not possible after ``Ctrl+C`` in the terminal, because ROS is already
  shut down; stop the robot before.

Starting it
-----------

As a standalone window:

.. code-block:: console

   $ ros2 run rqt_robot_steering rqt_robot_steering

Or open ``rqt`` and choose :menuselection:`Plugins --> Robot Tools -->
Robot Steering`.

.. image:: images/rqt_menu.png
   :alt: The rqt Plugins menu with Robot Tools and Robot Steering.

The controls
------------

.. image:: images/controls.png
   :alt: The rqt_robot_steering window with numbered controls.

1. **Topic**: the topic to publish on.
   The publisher changes as you type.
2. **stamped**: publish ``TwistStamped`` when checked (the default), or
   ``Twist`` when not.
   Use the type that the robot subscribes to: for example, ``turtlesim``
   expects ``Twist``.
3. **Stop**: set both velocities to 0.
4. **+**: increase the linear velocity by 0.1 m/s.
5. **0**: set the linear velocity to 0.
6. **-**: decrease the linear velocity by 0.1 m/s.
7. **Linear velocity slider**: drag it to set the linear velocity.
8. **Maximum linear velocity**, from 0 to 10 m/s (default 1.00).
9. **Current linear velocity**.
10. **Minimum linear velocity**, from -10 to 0 m/s (default -1.00).
11. **Angular velocity slider**: left turns left, right turns right.
12. **<**: turn more to the left, by 0.1 rad/s.
13. **0**: set the angular velocity to 0.
14. **>**: turn more to the right, by 0.1 rad/s.
15. **Maximum angular velocity** (to the left), from 0 to 10 rad/s
    (default 3.00).
16. **Current angular velocity**.
17. **Minimum angular velocity** (to the right), from -10 to 0 rad/s
    (default -3.00).

Keyboard shortcuts
------------------

The shortcuts work in the whole window, except when a text field has the
focus: the topic or one of the velocity limits.
Click one of the buttons, for example ``0``, to move the focus out of the
field.

.. list-table::
   :header-rows: 1

   * - Key
     - Action
   * - ``W`` / ``S``
     - Increase / decrease the linear velocity by 0.01 m/s
   * - ``Shift+W`` / ``Shift+S``
     - Increase / decrease the linear velocity by 0.1 m/s
   * - ``A`` / ``D``
     - Turn more to the left / right by 0.01 rad/s
   * - ``Shift+A`` / ``Shift+D``
     - Turn more to the left / right by 0.1 rad/s
   * - ``X``
     - Set the linear velocity to 0
   * - ``Z``
     - Set the angular velocity to 0
   * - ``Space``
     - Stop: set both velocities to 0

Parameters
----------

The parameters set the initial values when the plugin starts.
When a parameter is given, it takes precedence over the saved settings.

.. list-table::
   :header-rows: 1

   * - Parameter
     - Type
     - Description
   * - ``default_topic``
     - string
     - Topic to publish on.
   * - ``default_stamped``
     - bool
     - ``true`` to publish ``TwistStamped``, ``false`` for ``Twist``.
   * - ``default_vx_max``
     - double
     - Maximum linear velocity, in m/s.
   * - ``default_vx_min``
     - double
     - Minimum linear velocity, in m/s.
   * - ``default_vw_max``
     - double
     - Maximum angular velocity (to the left), in rad/s.
   * - ``default_vw_min``
     - double
     - Minimum angular velocity (to the right), in rad/s.

For example:

.. code-block:: console

   $ ros2 run rqt_robot_steering rqt_robot_steering --ros-args -p default_topic:=/turtle1/cmd_vel -p default_stamped:=false -p default_vx_max:=2.0

Write the velocities with a decimal point, for example ``2.0``.

Saved settings
--------------

The topic, the *stamped* option and the four velocity limits are saved with
the ``rqt`` perspective when the window is closed, also with ``Ctrl+C``, and
restored the next time.
The velocities themselves are not saved: the plugin always starts stopped.
