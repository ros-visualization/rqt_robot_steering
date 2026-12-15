# Copyright (c) 2011, Dirk Thomas, TU Darmstadt
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
#
#   * Redistributions of source code must retain the above copyright
#     notice, this list of conditions and the following disclaimer.
#   * Redistributions in binary form must reproduce the above
#     copyright notice, this list of conditions and the following
#     disclaimer in the documentation and/or other materials provided
#     with the distribution.
#   * Neither the name of the TU Darmstadt nor the names of its
#     contributors may be used to endorse or promote products derived
#     from this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
# FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
# COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
# INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
# BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
# ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.

import os

from ament_index_python import get_resource
from geometry_msgs.msg import Twist, TwistStamped
from python_qt_binding import loadUi
from python_qt_binding.QtCore import Qt, QTimer, Slot
from python_qt_binding.QtGui import QKeySequence
from python_qt_binding.QtWidgets import QWidget
try:
    # Qt 6: QShortcut lives in QtGui
    from python_qt_binding.QtGui import QShortcut
except ImportError:
    # Qt 5: QShortcut lives in QtWidgets
    from python_qt_binding.QtWidgets import QShortcut
from rclpy.duration import Duration
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile
from rqt_gui_py.plugin import Plugin


class RobotSteering(Plugin):

    slider_factor = 1000.0

    def __init__(self, context):
        super(RobotSteering, self).__init__(context)
        self.setObjectName('RobotSteering')

        self._node = context.node

        self._node.declare_parameter('default_topic', Parameter.Type.STRING)
        self._node.declare_parameter('default_stamped', Parameter.Type.BOOL)
        self._node.declare_parameter('default_vx_min', Parameter.Type.DOUBLE)
        self._node.declare_parameter('default_vx_max', Parameter.Type.DOUBLE)
        self._node.declare_parameter('default_vw_min', Parameter.Type.DOUBLE)
        self._node.declare_parameter('default_vw_max', Parameter.Type.DOUBLE)

        self._publisher = None
        self._publisher_stamped = None
        self._use_stamped = True

        self._widget = QWidget()
        _, package_path = get_resource('packages', 'rqt_robot_steering')
        ui_file = os.path.join(
            package_path, 'share', 'rqt_robot_steering', 'resource', 'RobotSteering.ui')
        loadUi(ui_file, self._widget)
        self._widget.setObjectName('RobotSteeringUi')
        if context.serial_number() > 1:
            self._widget.setWindowTitle(
                self._widget.windowTitle() + (' (%d)' % context.serial_number()))
        context.add_widget(self._widget)

        self._widget.topic_line_edit.textChanged.connect(
            self._on_topic_changed)
        self._widget.stamped_check_box.stateChanged.connect(
            self._on_stamped_cb_changed)
        self._widget.stop_push_button.pressed.connect(self._on_stop_pressed)

        self._widget.x_linear_slider.valueChanged.connect(
            self._on_x_linear_slider_changed)
        self._widget.z_angular_slider.valueChanged.connect(
            self._on_z_angular_slider_changed)

        self._widget.increase_x_linear_push_button.pressed.connect(
            self._on_strong_increase_x_linear_pressed)
        self._widget.reset_x_linear_push_button.pressed.connect(
            self._on_reset_x_linear_pressed)
        self._widget.decrease_x_linear_push_button.pressed.connect(
            self._on_strong_decrease_x_linear_pressed)
        self._widget.increase_z_angular_push_button.pressed.connect(
            self._on_strong_increase_z_angular_pressed)
        self._widget.reset_z_angular_push_button.pressed.connect(
            self._on_reset_z_angular_pressed)
        self._widget.decrease_z_angular_push_button.pressed.connect(
            self._on_strong_decrease_z_angular_pressed)

        self._widget.max_x_linear_double_spin_box.valueChanged.connect(
            self._on_max_x_linear_changed)
        self._widget.min_x_linear_double_spin_box.valueChanged.connect(
            self._on_min_x_linear_changed)
        self._widget.max_z_angular_double_spin_box.valueChanged.connect(
            self._on_max_z_angular_changed)
        self._widget.min_z_angular_double_spin_box.valueChanged.connect(
            self._on_min_z_angular_changed)

        self.shortcut_w = QShortcut(QKeySequence('W'), self._widget)
        self.shortcut_w.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_w.activated.connect(self._on_increase_x_linear_pressed)
        self.shortcut_x = QShortcut(QKeySequence('X'), self._widget)
        self.shortcut_x.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_x.activated.connect(self._on_reset_x_linear_pressed)
        self.shortcut_s = QShortcut(QKeySequence('S'), self._widget)
        self.shortcut_s.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_s.activated.connect(self._on_decrease_x_linear_pressed)
        self.shortcut_a = QShortcut(QKeySequence('A'), self._widget)
        self.shortcut_a.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_a.activated.connect(self._on_increase_z_angular_pressed)
        self.shortcut_z = QShortcut(QKeySequence('Z'), self._widget)
        self.shortcut_z.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_z.activated.connect(self._on_reset_z_angular_pressed)
        self.shortcut_d = QShortcut(QKeySequence('D'), self._widget)
        self.shortcut_d.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_d.activated.connect(self._on_decrease_z_angular_pressed)

        self.shortcut_shift_w = QShortcut(
            QKeySequence('Shift+W'), self._widget)
        self.shortcut_shift_w.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_shift_w.activated.connect(
            self._on_strong_increase_x_linear_pressed)
        self.shortcut_shift_x = QShortcut(
            QKeySequence('Shift+X'), self._widget)
        self.shortcut_shift_x.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_shift_x.activated.connect(
            self._on_reset_x_linear_pressed)
        self.shortcut_shift_s = QShortcut(
            QKeySequence('Shift+S'), self._widget)
        self.shortcut_shift_s.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_shift_s.activated.connect(
            self._on_strong_decrease_x_linear_pressed)
        self.shortcut_shift_a = QShortcut(
            QKeySequence('Shift+A'), self._widget)
        self.shortcut_shift_a.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_shift_a.activated.connect(
            self._on_strong_increase_z_angular_pressed)
        self.shortcut_shift_z = QShortcut(
            QKeySequence('Shift+Z'), self._widget)
        self.shortcut_shift_z.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_shift_z.activated.connect(
            self._on_reset_z_angular_pressed)
        self.shortcut_shift_d = QShortcut(
            QKeySequence('Shift+D'), self._widget)
        self.shortcut_shift_d.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_shift_d.activated.connect(
            self._on_strong_decrease_z_angular_pressed)

        self.shortcut_space = QShortcut(
            QKeySequence('Space'), self._widget)
        self.shortcut_space.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_space.activated.connect(self._on_stop_pressed)
        self.shortcut_space = QShortcut(
            QKeySequence('Shift+Space'), self._widget)
        self.shortcut_space.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_space.activated.connect(self._on_stop_pressed)

        self._widget.stop_push_button.setToolTip(
            self._widget.stop_push_button.toolTip() + ' ' + self.tr('([Shift +] Space)'))
        self._widget.increase_x_linear_push_button.setToolTip(
            self._widget.increase_x_linear_push_button.toolTip() + ' ' + self.tr('([Shift +] W)'))
        self._widget.reset_x_linear_push_button.setToolTip(
            self._widget.reset_x_linear_push_button.toolTip() + ' ' + self.tr('([Shift +] X)'))
        self._widget.decrease_x_linear_push_button.setToolTip(
            self._widget.decrease_x_linear_push_button.toolTip() + ' ' + self.tr('([Shift +] S)'))
        self._widget.increase_z_angular_push_button.setToolTip(
            self._widget.increase_z_angular_push_button.toolTip() + ' ' + self.tr('([Shift +] A)'))
        self._widget.reset_z_angular_push_button.setToolTip(
            self._widget.reset_z_angular_push_button.toolTip() + ' ' + self.tr('([Shift +] Z)'))
        self._widget.decrease_z_angular_push_button.setToolTip(
            self._widget.decrease_z_angular_push_button.toolTip() + ' ' + self.tr('([Shift +] D)'))

        # timer to consecutively send twist messages
        self._update_parameter_timer = QTimer(self)
        self._update_parameter_timer.timeout.connect(
            self._on_parameter_changed)
        self._update_parameter_timer.start(100)
        self.zero_cmd_sent = False

        self._update_topic_type_timer = None

    @Slot(str)
    def _on_topic_changed(self, topic):
        topic = str(topic)
        self._unregister_publisher()
        if topic == '':
            return
        try:
            if self._use_stamped:
                self._publisher_stamped = self._node.create_publisher(
                    TwistStamped, topic, qos_profile=QoSProfile(depth=10))
            else:
                self._publisher = self._node.create_publisher(
                    Twist, topic, qos_profile=QoSProfile(depth=10))
        except Exception as e:
            print('Error creating publisher: %s' % e)

    @Slot(int)
    def _on_stamped_cb_changed(self, state):
        state = int(state)
        self._unregister_publisher()
        self._use_stamped = state
        # we can't change this in the same slot or we get a type error from rcl
        self._update_topic_type_timer = QTimer(self)
        self._update_topic_type_timer.timeout.connect(
            self._on_topic_type_changed)
        self._update_topic_type_timer.start(100)

    def _on_topic_type_changed(self):
        topic = self._widget.topic_line_edit.text()
        if self._update_topic_type_timer is not None:
            self._update_topic_type_timer.stop()
        if topic == '':
            return
        try:
            if self._use_stamped:
                self._publisher_stamped = self._node.create_publisher(
                    TwistStamped, topic, qos_profile=QoSProfile(depth=10))
            else:
                self._publisher = self._node.create_publisher(
                    Twist, topic, qos_profile=QoSProfile(depth=10))
        except Exception as e:
            print('Error creating publisher: %s' % e)

    def _on_stop_pressed(self):
        # If the current value of sliders is zero directly send stop twist msg
        if self._widget.x_linear_slider.value() == 0 and \
                self._widget.z_angular_slider.value() == 0:
            self.zero_cmd_sent = False
            self._on_parameter_changed()
        else:
            self._widget.x_linear_slider.setValue(0)
            self._widget.z_angular_slider.setValue(0)

    def _on_x_linear_slider_changed(self):
        self._widget.current_x_linear_label.setText(
            '%0.2f m/s' % (self._widget.x_linear_slider.value() / RobotSteering.slider_factor))
        self._on_parameter_changed()

    def _on_z_angular_slider_changed(self):
        self._widget.current_z_angular_label.setText(
            '%0.2f rad/s' % (self._widget.z_angular_slider.value() / RobotSteering.slider_factor))
        self._on_parameter_changed()

    def _on_increase_x_linear_pressed(self):
        self._widget.x_linear_slider.setValue(
            self._widget.x_linear_slider.value() + self._widget.x_linear_slider.singleStep())

    def _on_reset_x_linear_pressed(self):
        self._widget.x_linear_slider.setValue(0)

    def _on_decrease_x_linear_pressed(self):
        self._widget.x_linear_slider.setValue(
            self._widget.x_linear_slider.value() - self._widget.x_linear_slider.singleStep())

    def _on_increase_z_angular_pressed(self):
        self._widget.z_angular_slider.setValue(
            self._widget.z_angular_slider.value() + self._widget.z_angular_slider.singleStep())

    def _on_reset_z_angular_pressed(self):
        self._widget.z_angular_slider.setValue(0)

    def _on_decrease_z_angular_pressed(self):
        self._widget.z_angular_slider.setValue(
            self._widget.z_angular_slider.value() - self._widget.z_angular_slider.singleStep())

    @staticmethod
    def _to_slider_value(value):
        # QSlider only accepts ints, but the limits come from QDoubleSpinBoxes.
        # Round rather than truncate so e.g. 2.01 * 1000 = 2009.999... becomes 2010.
        return round(value * RobotSteering.slider_factor)

    def _on_max_x_linear_changed(self, value):
        self._widget.x_linear_slider.setMaximum(
            self._to_slider_value(value))

    def _on_min_x_linear_changed(self, value):
        self._widget.x_linear_slider.setMinimum(
            self._to_slider_value(value))

    def _on_max_z_angular_changed(self, value):
        self._widget.z_angular_slider.setMaximum(
            self._to_slider_value(value))

    def _on_min_z_angular_changed(self, value):
        self._widget.z_angular_slider.setMinimum(
            self._to_slider_value(value))

    def _on_strong_increase_x_linear_pressed(self):
        self._widget.x_linear_slider.setValue(
            self._widget.x_linear_slider.value() + self._widget.x_linear_slider.pageStep())

    def _on_strong_decrease_x_linear_pressed(self):
        self._widget.x_linear_slider.setValue(
            self._widget.x_linear_slider.value() - self._widget.x_linear_slider.pageStep())

    def _on_strong_increase_z_angular_pressed(self):
        self._widget.z_angular_slider.setValue(
            self._widget.z_angular_slider.value() + self._widget.z_angular_slider.pageStep())

    def _on_strong_decrease_z_angular_pressed(self):
        self._widget.z_angular_slider.setValue(
            self._widget.z_angular_slider.value() - self._widget.z_angular_slider.pageStep())

    def _on_parameter_changed(self):
        self._send_twist(
            self._widget.x_linear_slider.value() / RobotSteering.slider_factor,
            self._widget.z_angular_slider.value() / RobotSteering.slider_factor)

    def _send_twist(self, x_linear, z_angular):
        if self._publisher is None and self._publisher_stamped is None:
            return

        twist = Twist()
        twist.linear.x = x_linear
        twist.linear.y = 0.0
        twist.linear.z = 0.0
        twist.angular.x = 0.0
        twist.angular.y = 0.0
        twist.angular.z = z_angular

        twist_stamped = TwistStamped()
        twist_stamped.twist = twist
        twist_stamped.header.stamp = self._node.get_clock().now().to_msg()
        twist_stamped.header.frame_id = ''

        # Only send the zero command once so other devices can take control
        if x_linear == 0.0 and z_angular == 0.0:
            if self.zero_cmd_sent:
                return
            else:
                self.zero_cmd_sent = True
        else:
            self.zero_cmd_sent = False

        if self._use_stamped:
            self._publisher_stamped.publish(twist_stamped)
        else:
            self._publisher.publish(twist)

    def _unregister_publisher(self):
        if self._publisher is not None:
            self._node.destroy_publisher(self._publisher)
            self._publisher = None
        if self._publisher_stamped is not None:
            self._node.destroy_publisher(self._publisher_stamped)
            self._publisher_stamped = None

    def shutdown_plugin(self):
        self._send_stop_on_shutdown()
        self._update_parameter_timer.stop()
        if self._update_topic_type_timer is not None:
            self._update_topic_type_timer.stop()
        self._unregister_publisher()

    def _send_stop_on_shutdown(self):
        # Stop the robot when the plugin is closed while it is moving:
        # without this, the robot keeps the last velocity it received.
        if self.zero_cmd_sent:
            return
        publisher = self._publisher_stamped if self._use_stamped else self._publisher
        if publisher is None:
            return
        try:
            self._send_twist(0.0, 0.0)
            # Give the message time to arrive before the publisher is destroyed.
            publisher.wait_for_all_acked(Duration(seconds=0.5))
        except Exception as e:
            # With Ctrl+C in the terminal, ROS is already shut down.
            print('Could not send the stop command: %s' % e)

    def save_settings(self, plugin_settings, instance_settings):
        instance_settings.set_value(
            'topic', self._widget.topic_line_edit.text())
        instance_settings.set_value(
            'stamped', self._widget.stamped_check_box.isChecked())
        instance_settings.set_value(
            'vx_max', self._widget.max_x_linear_double_spin_box.value())
        instance_settings.set_value(
            'vx_min', self._widget.min_x_linear_double_spin_box.value())
        instance_settings.set_value(
            'vw_max', self._widget.max_z_angular_double_spin_box.value())
        instance_settings.set_value(
            'vw_min', self._widget.min_z_angular_double_spin_box.value())

    def restore_settings(self, plugin_settings, instance_settings):
        value = instance_settings.value('topic', '/cmd_vel')
        value = self._node.get_parameter_or('default_topic', value)
        if isinstance(value, Parameter):
            value = value.get_parameter_value().string_value
        self._widget.topic_line_edit.setText(value)

        value = self._widget.stamped_check_box.isChecked()
        if instance_settings.contains('stamped'):
            value = instance_settings.value('stamped', value) in ['true', 'True']
        value = self._node.get_parameter_or('default_stamped', value)
        if isinstance(value, Parameter):
            value = value.get_parameter_value().bool_value
        self._widget.stamped_check_box.setChecked(value)

        value = self._widget.max_x_linear_double_spin_box.value()
        if instance_settings.contains('vx_max'):
            value = float(instance_settings.value('vx_max', value))
        value = self._node.get_parameter_or('default_vx_max', value)
        if isinstance(value, Parameter):
            value = value.get_parameter_value().double_value
        self._widget.max_x_linear_double_spin_box.setValue(value)

        value = self._widget.min_x_linear_double_spin_box.value()
        if instance_settings.contains('vx_min'):
            value = float(instance_settings.value('vx_min', value))
        value = self._node.get_parameter_or('default_vx_min', value)
        if isinstance(value, Parameter):
            value = value.get_parameter_value().double_value
        self._widget.min_x_linear_double_spin_box.setValue(value)

        value = self._widget.max_z_angular_double_spin_box.value()
        if instance_settings.contains('vw_max'):
            value = float(instance_settings.value('vw_max', value))
        value = self._node.get_parameter_or('default_vw_max', value)
        if isinstance(value, Parameter):
            value = value.get_parameter_value().double_value
        self._widget.max_z_angular_double_spin_box.setValue(value)

        value = self._widget.min_z_angular_double_spin_box.value()
        if instance_settings.contains('vw_min'):
            value = float(instance_settings.value('vw_min', value))
        value = self._node.get_parameter_or('default_vw_min', value)
        if isinstance(value, Parameter):
            value = value.get_parameter_value().double_value
        self._widget.min_z_angular_double_spin_box.setValue(value)
