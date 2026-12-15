# Copyright (c) 2026, Open Source Robotics Foundation, Inc.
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

"""Parameters that set the defaults of the steering plugin."""

from rcl_interfaces.msg import ParameterDescriptor
from rclpy.parameter import Parameter

# Name and Python type of each parameter.
PARAMETERS = {
    'default_topic': str,
    'default_stamped': bool,
    'default_vx_min': float,
    'default_vx_max': float,
    'default_vw_min': float,
    'default_vw_max': float,
}


def declare_parameters(node):
    """
    Declare the parameters on the node, if they are not declared yet.

    All rqt plugins written in Python share one node, so a second instance of
    the plugin finds the parameters already declared. The parameters accept
    any type, so that a velocity can be given as ``2`` as well as ``2.0``.
    """
    for name in PARAMETERS:
        if not node.has_parameter(name):
            node.declare_parameter(name, None, ParameterDescriptor(dynamic_typing=True))


def get_parameter(node, name):
    """
    Return the value of a parameter, or None if it is not set or not valid.

    Integers are accepted for the velocities and returned as floats.
    """
    parameter = node.get_parameter(name)
    value = parameter.value
    if parameter.type_ == Parameter.Type.NOT_SET:
        return None
    expected = PARAMETERS[name]
    if expected is float and parameter.type_ == Parameter.Type.INTEGER:
        return float(value)
    if not isinstance(value, expected):
        node.get_logger().warning(
            "Ignoring parameter '%s': expected %s, got %s" % (name, expected.__name__, value))
        return None
    return value
