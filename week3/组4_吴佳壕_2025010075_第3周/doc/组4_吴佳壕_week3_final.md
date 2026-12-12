# Week3 实验报告

GitHub 仓库：[Work_2025010075](https://github.com/Wbox123/Work_2025010075)

## 1. 实验任务

完成 ROS Service 两整数求和、车体与传感器三维 TF 树、RViz 参考系对比，以及 Gazebo 四轮小车建模、键盘控制、rosbag 录制和 RViz 运动回放。

实验环境：Ubuntu 20.04.6 LTS、ROS 1 Noetic（ros_comm 1.17.4）、Python 3.8.10、Catkin、Gazebo Classic 11、RViz、VSCode。工作空间为 `~/catkin_ws`，复用 Week2 的 `beginner_tutorials` 功能包。

## 2. 实现过程

### 2.1 任务 1：编写 Python 服务端和客户端

加载 ROS 与 Catkin 环境，检查 `rosversion -d` 和 `rospack find beginner_tutorials`，确认 ROS Noetic 及功能包可用。安装缺少的 `ros-noetic-tf2-tools` 和 `ros-noetic-teleop-twist-keyboard`。

创建 `srv/AddTwoInts.srv`，定义请求与响应：

```text
int64 a
int64 b
---
int64 sum
```

修改 `package.xml` 和 `CMakeLists.txt`，添加 `message_generation`、`message_runtime`、`add_service_files()`、`generate_messages()` 等配置。在 `~/catkin_ws` 执行 `catkin_make` 并重新加载环境。使用 `rossrv show beginner_tutorials/AddTwoInts` 和 Python 导入测试，确认服务类型生成成功。

编写 `add_two_ints_server.py` 与 `add_two_ints_client.py`，赋予执行权限。在不同终端分别启动 ROS Master、服务端和客户端：

```bash
roscore
rosrun beginner_tutorials add_two_ints_server.py
rosrun beginner_tutorials add_two_ints_client.py 2 3
rosrun beginner_tutorials add_two_ints_client.py -2 5
rosservice type /add_two_ints
```

| 测试 | a | b | 实际返回结果 |
|---|---:|---:|---:|
| 第一次 | 2 | 3 | 5 |
| 第二次 | -2 | 5 | 3 |

客户端从命令行读取整数，等待服务可用后向 `/add_two_ints` 发出请求；服务端收到请求后计算两数之和，返回 `sum`，并继续等待下一次请求。服务名称为 `/add_two_ints`，服务类型为 `beginner_tutorials/AddTwoInts`。

**图 1：服务端与客户端运行结果**

![服务端与客户端运行结果](../images/01-service-test.png)

### 2.2 任务 2：构建车体与传感器的三维 TF 树

停止服务端，保留 ROS Master，使用系统时间。启动单实例 Turtlesim 和键盘控制节点，运行动态 TF 脚本与静态 TF 启动文件：

```bash
rosparam set /use_sim_time false
rosrun turtlesim turtlesim_node
rosrun turtlesim turtle_teleop_key
rosrun beginner_tutorials pose_to_tf.py
roslaunch beginner_tutorials static_tf.launch
```

`pose_to_tf.py` 订阅 `/turtle1/pose`，以第一帧 X、Y 为平移原点，Z 为 0，通过乌龟偏航角计算四元数，使用当前 ROS 时间戳发布 `odom → base_link` 动态 TF。`static_tf.launch` 通过四个 `tf2_ros/static_transform_publisher` 节点建立传感器静态变换。

| 父坐标系 | 子坐标系 | 平移 XYZ（m） | 旋转 RPY（°） |
|---|---|---|---|
| `base_link` | `laser` | (0.15, 0, 0.40) | (0, 0, 0) |
| `base_link` | `imu_link` | (0, 0, 0.10) | (0, 0, 0) |
| `base_link` | `camera_link` | (0.20, 0, 0.30) | (0, 0, 0) |
| `camera_link` | `camera_optical_frame` | (0, 0, 0) | (-90, 0, -90) |

车体和相机安装坐标系采用 X 向前、Y 向左、Z 向上的约定。相机光学坐标系按 REP 103 设置：X 向右、Y 向下、Z 向前（光轴方向）。

使用 `tf_echo` 查询运动前的车体及相机光学坐标系相对 `odom` 的位姿：

```bash
rosrun tf tf_echo odom base_link
rosrun tf tf_echo odom camera_optical_frame
```

**图 2：运动前 TF 读数**

![运动前 TF 读数](../images/02-tf-before-motion.png)

查询传感器相对直接父坐标系的变换，核对安装平移和方向：

```bash
rosrun tf tf_echo base_link laser
rosrun tf tf_echo base_link imu_link
rosrun tf tf_echo base_link camera_link
rosrun tf tf_echo camera_link camera_optical_frame
```

**图 3：四组静态 TF 读数**

![四组静态 TF 读数](../images/03-static-tf.png)

通过键盘控制乌龟平移和转向，再次查询车体和相机的位姿，实际读数如下（RPY 采用度）：

| 变换 | 运动前 XYZ（m） | 运动后 XYZ（m） | 运动前 RPY（°） | 运动后 RPY（°） |
|---|---|---|---|---|
| `odom → base_link` | (0, 0, 0) | (1.495, -3.134, 0) | (0, 0, 0) | (0, 0, -128.983) |
| `odom → camera_optical_frame` | (0.200, 0, 0.300) | (1.370, -3.290, 0.300) | (-90, 0, -90) | (-90, 0, 141.017) |

**图 4：运动后 TF 读数及小乌龟轨迹**

![运动后 TF 读数及小乌龟轨迹](../images/04-tf-after-motion.png)

从 `odom` 到相机光学坐标系的路径为 `odom → base_link → camera_link → camera_optical_frame`。车体运动改变车体及其传感器相对 `odom` 的位姿，但传感器相对各自直接父坐标系的静态安装关系不变。例如运动后 `base_link → camera_link` 的平移仍为 (0.20, 0, 0.30)，旋转仍为零。

执行 `rosrun tf2_tools view_frames.py`，生成 [frames.pdf](../frames.pdf)。检查确认 TF 树以 `odom` 为根，包含 6 个坐标系和 5 条父子连接，各分支连通，每个子坐标系只有一个父坐标系。

### 2.3 任务 3：在 RViz 中对比参考系

保持任务 2 的 TF 树运行，执行 `rosrun rviz rviz`。添加 TF 和 Axes 显示项，Axes 的 Reference Frame 设置为 `camera_link`。

先将 Fixed Frame 设置为 `odom`，以里程计坐标系作为固定参考。移动和转动乌龟时，`base_link` 与 `camera_link` 相对 `odom` 一起发生平移和旋转。

**图 5：Fixed Frame 为 odom**

![Fixed Frame 为 odom](../images/05-rviz-odom.png)

将 Fixed Frame 改为 `base_link`，以车体作为固定参考。此时相机相对车体的安装平移和方向保持不变，`odom` 相对车体的显示位置和方向随车体位姿变化。

**图 6：Fixed Frame 为 base_link**

![Fixed Frame 为 base_link](../images/06-rviz-base-link.png)

两种参考系下 Global Status、TF 和 Axes 均为 OK。更改 Fixed Frame 仅改变 RViz 的显示基准，不改变 TF 树及相机的静态安装关系。

### 2.4 任务 4：构建四轮仿真车并录制、回放运动

#### 2.4.1 创建场景和四轮小车

结束 Turtlesim、键盘控制及 TF 发布进程，保留 ROS Master。启动 Gazebo 空世界，加入立方体障碍物，将场景保存为 `~/Week3/worlds/week3.world`，关闭后通过 `world_name` 重载。

```bash
roslaunch gazebo_ros empty_world.launch
roslaunch gazebo_ros empty_world.launch world_name:=$HOME/Week3/worlds/week3.world
```

编写 `urdf/week3_robot.urdf`，定义一个蓝色长方体底盘和四个黑色车轮，底盘与车轮均设置 visual、collision、mass 和 inertia 属性，通过四个 continuous 关节连接。

| 模型参数 | 设置值 |
|---|---|
| 底盘尺寸 | 0.50 × 0.30 × 0.15 m |
| 底盘质量 | 5.0 kg |
| 车轮半径 / 宽度 | 0.08 m / 0.05 m |
| 单轮质量 | 0.5 kg |
| 左右轮间距 | 0.36 m |
| 驱动插件 | `libgazebo_ros_skid_steer_drive.so` |
| 插件更新频率 | 50 Hz |

驱动插件配置四个轮关节、`/cmd_vel` 输入、`/odom` 输出及 `odom → base_link` TF 发布（`broadcastTF=true`）。

安装 URDF 检查工具后运行 `check_urdf ~/Week3/urdf/week3_robot.urdf`，确认 XML 可解析，`base_link` 有四个车轮子链接；检查驱动插件文件存在。修正 XML 声明前的空行后加载模型：

```bash
rosrun gazebo_ros spawn_model -file ~/Week3/urdf/week3_robot.urdf -urdf -model week3_robot -x 0 -y 0 -z 0.15
```

**图 7：Gazebo 中的四轮仿真车及重载场景**

![Gazebo 中的四轮仿真车](../images/07-gazebo-robot.png)

#### 2.4.2 键盘控制与 rosbag 录制

使用 `rostopic list` 确认 `/clock`、`/cmd_vel`、`/odom` 和 `/tf` 存在；仿真时间随 Gazebo 运行更新。清理残留的 Turtlesim 注册信息，使用 `rostopic info /tf` 确认发布者仅为 `/gazebo`。

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

使用 `i` 前进、`,` 后退、`j` 左转、`l` 右转、`k` 停车，向 `/cmd_vel` 发送 `geometry_msgs/Twist`。完成运动测试后，在另一个终端录制直行、转向及停车过程：

```bash
cd ~/Week3/bags
rosbag record -O week3_motion.bag /cmd_vel /odom /tf
```

录制结束后按 `Ctrl+C` 保存文件，再执行：

```bash
rosbag info ~/Week3/bags/week3_motion.bag
```

| 话题 | 消息类型 | 消息数量 | 记录内容 |
|---|---|---:|---|
| `/cmd_vel` | `geometry_msgs/Twist` | 758 | 线速度和角速度控制指令 |
| `/odom` | `nav_msgs/Odometry` | 5894 | 小车位置、姿态和速度 |
| `/tf` | `tf2_msgs/TFMessage` | 5894 | 坐标系之间的变换 |

录制时未出现 `/tf_static` 话题，因此没有录入该话题。文件大小为 5.3 MB，实际时长约 1 分 57 秒，消息总数为 12546。录制中含正、负线速度、正、负角速度及零速度指令，里程计中的位置和偏航角也发生变化。轨迹整体接近直线，包含前后移动及转向变化。

**图 8：rosbag info 录制结果**

![rosbag info 录制结果](../images/08-rosbag-info.png)

#### 2.4.3 关闭 Gazebo 后使用 RViz 回放

停止键盘控制和 Gazebo，确认 `gzserver`、`gzclient` 不再运行，清理残留节点，保留 ROS Master。设置仿真时间并启动 RViz：

```bash
rosparam set /use_sim_time true
rosrun rviz rviz
```

将 Fixed Frame 设为 `odom`，添加 TF 和 Odometry 显示，Odometry 订阅 `/odom`，Keep 设为 1000，Position Tolerance 和 Angle Tolerance 均设为 0.05，使用 Arrow 显示历史位姿，关闭 Covariance。

```bash
rosbag play --clock --loop ~/Week3/bags/week3_motion.bag
```

`--clock` 依据 bag 中的时间戳发布 `/clock`，作为 RViz 回放使用的仿真时间；`--loop` 用于循环观察。此时不需要 Gazebo 运行。通过 `rostopic echo -n 1 /tf`、`rostopic echo -n 1 /odom` 和 `rosrun tf tf_echo odom base_link` 确认录制的 TF 及里程计数据可恢复。RViz 中 Global Status、TF 和 Odometry 均为 OK，`base_link` 随数据移动，历史里程计形成红色轨迹。

**图 9：关闭 Gazebo 后的 RViz 运动回放**

![关闭 Gazebo 后的 RViz 运动回放](../images/09-rviz-bag-replay.png)

## 3. 遇到的问题与解决方法

| 问题 | 处理方法及结果 |
|---|---|
| 缺少 TF、键盘控制及 URDF 检查工具 | 使用 APT 安装对应软件包，重新检查成功。 |
| `catkin_make` 提示 CMake 语法错误 | 检查报错行，发现依赖列表误写到注释示例区域；将 `message_generation` 放入文件顶部实际的 `find_package()`，修复错误的依赖段，重新编译和导入服务类型成功。 |
| Gazebo 加载 URDF 提示 `XML or text declaration not at start of entity` | 删除 XML 声明前的空行，保存并重新加载，车模成功生成。 |
| Turtlesim 节点退出后仍在列表中 | 使用 `rosnode ping` 检查连接并用 `rosnode cleanup` 清理失效注册信息。 |
| 关闭 Gazebo 窗口后后台仍运行 | 通过 `pgrep` 检查并停止残留的 `gzserver`，清理节点后进行独立回放。 |
| RViz 初次回放提示 `Unknown frame odom` | 通过话题查询及 `tf_echo` 验证 bag 数据正常；重置 RViz 时间和显示状态，重新启用 TF、Odometry，最终正常显示轨迹。 |

## 4. 实验总结

本周完成四项实训任务，理解了 ROS 服务的请求与响应、TF 的动态与静态变换以及 RViz Fixed Frame 对显示的影响。通过 Gazebo 四轮车仿真完成键盘控制和运动数据录制，并在不运行 Gazebo 的情况下使用 rosbag 与 RViz 恢复车体坐标变换及运动轨迹，为后续机器人建模、定位和导航实验做好准备。
