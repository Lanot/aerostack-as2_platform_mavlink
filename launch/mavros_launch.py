#!/usr/bin/env python3

# Copyright 2023 Universidad Politécnica de Madrid
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
#    * Redistributions of source code must retain the above copyright
#      notice, this list of conditions and the following disclaimer.
#
#    * Redistributions in binary form must reproduce the above copyright
#      notice, this list of conditions and the following disclaimer in the
#      documentation and/or other materials provided with the distribution.
#
#    * Neither the name of the Universidad Politécnica de Madrid nor the names of its
#      contributors may be used to endorse or promote products derived from
#      this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.
"""Launch the MAVROS node for the autopilot of the platform."""

__authors__ = 'Miguel Fernández Cortizas, Rafael Pérez Seguí'
__copyright__ = 'Copyright (c) 2022 Universidad Politécnica de Madrid'
__license__ = 'BSD-3-Clause'

import os

from ament_index_python.packages import get_package_share_directory
from as2_core.declare_launch_arguments_from_config_file import DeclareLaunchArgumentsFromConfigFile
from as2_core.launch_configuration_from_config_file import LaunchConfigurationFromConfigFile
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.parameter_descriptions import ParameterValue

def get_mavros_config_file():
    """Return the mavros config file."""
    package_folder = get_package_share_directory('as2_platform_mavlink')
    return os.path.join(package_folder,
                        'config/mavros_config.yaml')


def get_node(context, *args, **kwargs) -> list:
    """
    Get node.

    :param context: Launch context
    :type context: LaunchContext
    :return: List with node
    :rtype: list
    """
    # Get plugin name
    config_yaml = PathJoinSubstitution(
        [FindPackageShare('mavros'), 'launch', 'apm_config.yaml'])
    pluginlists_yaml = PathJoinSubstitution(
        [FindPackageShare('mavros'), 'launch', 'apm_pluginlists.yaml'])
    namespace = LaunchConfiguration('namespace').perform(context)

    # MAVROS puts its UAS and plugin topics below its own "mavros" name.
    # Give the container only the drone namespace to avoid /mavros/mavros.
    # if namespace == 'mavros':
    #     ns = 'mavros'
    # else:
    #     ns = namespace + '/mavros'
    # print(f'Namespace: {ns}')

    return [
        Node(
            package='mavros',
            executable='mavros_node',
            namespace=namespace, #fix
            output=LaunchConfiguration('log_output'),
            parameters=[config_yaml,
                        pluginlists_yaml,
                        LaunchConfigurationFromConfigFile(
                            'mavros_config_file',
                            default_file=get_mavros_config_file()),
                        {
                            'use_sim_time': ParameterValue(LaunchConfiguration('use_sim_time'),
                                                           value_type=bool)},
                        ],
            remappings=[('imu/data', f'/{namespace}/sensor_measurements/imu'),
                        ('global_position/global', f'/{namespace}/sensor_measurements/gps'),
                        ('battery', f'/{namespace}/sensor_measurements/battery'),
                        ],
        )]


def generate_launch_description():
    """Entrypoint."""
    # Declare the launch arguments
    return LaunchDescription([
        DeclareLaunchArgument(
            'namespace',
            default_value='mavros',
            description='Namespace for the mavros node'
        ),
        DeclareLaunchArgumentsFromConfigFile(name='mavros_config_file',
                                             source_file=get_mavros_config_file(),
                                             description='Mavros configuration file'),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use the simulator /clock for the ROS node clock.',
        ),

        OpaqueFunction(function=get_node),

        # Include the node launch file
    ])
