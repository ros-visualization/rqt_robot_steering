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

import pytest
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter

from rqt_robot_steering.parameters import declare_parameters, get_parameter


@pytest.fixture
def context():
    context = rclpy.context.Context()
    rclpy.init(context=context)
    yield context
    rclpy.shutdown(context=context)


def make_node(context, **overrides):
    return Node(
        'test_parameters', context=context,
        parameter_overrides=[Parameter(name, value=value) for name, value in overrides.items()])


def test_parameters_not_set(context):
    node = make_node(context)
    declare_parameters(node)
    assert get_parameter(node, 'default_topic') is None
    assert get_parameter(node, 'default_vx_max') is None
    node.destroy_node()


def test_parameters_set(context):
    node = make_node(
        context, default_topic='/robot/cmd_vel', default_stamped=False, default_vx_max=2.5)
    declare_parameters(node)
    assert get_parameter(node, 'default_topic') == '/robot/cmd_vel'
    assert get_parameter(node, 'default_stamped') is False
    assert get_parameter(node, 'default_vx_max') == 2.5
    node.destroy_node()


def test_integer_velocity_is_accepted(context):
    node = make_node(context, default_vx_max=2, default_vw_min=-1)
    declare_parameters(node)
    value = get_parameter(node, 'default_vx_max')
    assert value == 2.0
    assert isinstance(value, float)
    assert get_parameter(node, 'default_vw_min') == -1.0
    node.destroy_node()


def test_wrong_type_is_ignored(context):
    node = make_node(context, default_vx_max='fast', default_stamped=1)
    declare_parameters(node)
    assert get_parameter(node, 'default_vx_max') is None
    assert get_parameter(node, 'default_stamped') is None
    node.destroy_node()


def test_declare_twice(context):
    # All rqt plugins in Python share one node: a second instance of the
    # plugin declares the parameters again.
    node = make_node(context, default_vx_max=1.5)
    declare_parameters(node)
    declare_parameters(node)
    assert get_parameter(node, 'default_vx_max') == 1.5
    node.destroy_node()
