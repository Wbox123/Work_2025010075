# Week2 实验报告

GitHub 仓库：[Work_2025010075](https://github.com/Wbox123/Work_2025010075)

## 1. 实验任务

完成 Linux 基础命令、Python 基础编程、ROS1 Noetic 安装验证、Catkin 工作空间与功能包创建，以及 Turtlesim 小乌龟控制实验。

实验环境：Ubuntu 20.04.6 LTS、Python 3.8.10、ROS Noetic（ros_comm 1.17.4）、Catkin 0.8.12、VSCode。

## 2. 实现过程

### 2.1 任务 1：Linux 基础命令

使用 `mkdir` 创建目录，`touch` 创建文件，`mv` 移动文件，`rm` 删除文件，最后通过 `ls -la` 确认文件已删除。

**图 1：文件创建、移动与删除**

![文件创建、移动与删除](../imgs/01-file-operations.webp)

使用 `echo` 将 `Hello Linux` 和 `Learning Linux` 分别写入两个文件，执行 `grep -rn "Linux" .`，成功查找到两条匹配记录。`-r` 表示递归搜索，`-n` 表示显示匹配行号。

**图 2：grep 关键字搜索**

![grep 关键字搜索](../imgs/02-grep.webp)

执行 `sudo apt update` 和 `sudo apt install tree -y` 安装软件，通过 `dpkg -l | grep tree` 验证安装成功（版本 1.8.0-1），运行 `tree` 显示目录结构。

**图 3：tree 安装与验证**

![tree 安装与验证](../imgs/03-apt-install.webp)

通过 `sleep 600 &` 启动后台进程，使用 `ps -ef | grep sleep` 查询进程（PID 5331），执行 `kill $!` 终止进程，再次查询确认该进程已结束。

**图 4：进程查看与终止**

![进程查看与终止](../imgs/04-process.webp)

### 2.2 任务 2：Python 基础编程

使用 `python3 --version` 确认 Python 3.8.10 可用。在 `task2` 目录中编写 `hello.py`，执行 `python3 hello.py`，成功输出 `Hello, Python!`。

**图 5：hello.py 运行结果**

![hello.py 运行结果](../imgs/05-python-hello.webp)

编写 `sum.py`，使用 `input()` 读取两个整数，通过 `int()` 转换类型并输出两数之和。执行 `python3 sum.py` 两次，实际结果如下：

| 测试 | 输入 1 | 输入 2 | 实际输出 |
|---|---:|---:|---:|
| 第一次 | 2 | 3 | 5 |
| 第二次 | -2 | 5 | 3 |

**图 6：sum.py 两次运行结果**

![sum.py 两次运行结果](../imgs/06-python-sum.webp)

### 2.3 任务 3：ROS1 安装验证

添加 ROS 软件源及签名密钥，通过 `sudo apt install ros-noetic-desktop-full -y` 安装 ROS。加载 `/opt/ros/noetic/setup.bash` 并写入 `~/.bashrc`，完成 rosdep 初始化及更新。执行 `rosversion -d`，输出 `noetic`。

运行 `roscore`，成功启动核心服务 `/rosout`。

**图 7：roscore 启动**

![roscore 启动](../imgs/07-roscore.webp)

在另一个终端执行 `rosnode list` 和 `printenv | grep ROS`，确认节点 `/rosout` 存在，环境变量 `ROS_VERSION=1`、`ROS_PYTHON_VERSION=3`、`ROS_DISTRO=noetic`、`ROS_MASTER_URI=http://localhost:11311` 均正确。

**图 8：ROS 节点列表与环境变量**

![ROS 节点列表与环境变量](../imgs/08-ros-environment.webp)

### 2.4 任务 4：CATKIN 工作空间与功能包

创建 `~/catkin_ws/src`，进入工作空间执行 `catkin_make`，成功生成 `build`、`devel` 和 `src` 目录。

**图 9：Catkin 工作空间编译**

![Catkin 工作空间编译](../imgs/09-catkin-workspace.webp)

在 `src` 目录执行：

```bash
catkin_create_pkg beginner_tutorials std_msgs rospy roscpp geometry_msgs
```

成功创建功能包及 `CMakeLists.txt`、`package.xml` 等文件。

**图 10：功能包创建**

![功能包创建](../imgs/10-catkin-package.webp)

在 `scripts` 目录编写 `hello_ros.py`，通过 `chmod +x` 赋予执行权限，编译并加载工作空间环境后，执行 `rosrun beginner_tutorials hello_ros.py`，成功输出 `Hello World!`。

**图 11：HelloWorld ROS 节点**

![HelloWorld ROS 节点](../imgs/11-hello-ros.webp)

编写 `talker.py` 和 `listener.py`，赋予执行权限，并在 `CMakeLists.txt` 末尾添加以下配置：

```cmake
catkin_install_python(PROGRAMS scripts/talker.py scripts/listener.py DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION})
```

**图 12：CMakeLists.txt 新增配置**

![CMakeLists.txt 新增配置](../imgs/12-cmake.webp)

分别运行 `roscore`、`rosrun beginner_tutorials talker.py` 和 `rosrun beginner_tutorials listener.py`。发布者以 10 Hz 发布 `hello world` 消息，订阅者成功接收并输出 `I heard: [hello world ...]`。

**图 13：发布者与订阅者通信**

![发布者与订阅者通信](../imgs/13-talker-listener.webp)

使用 `rqt_graph` 查看通信关系，确认 talker 通过 `/chatter` 话题向 listener 发送消息。

**图 14：rqt_graph 通信关系**

![rqt_graph 通信关系](../imgs/14-rqt-graph.webp)

删除 `listener.py` 中的 `anonymous=True` 后启动两个同名 listener，第一个节点收到 `new node registered with same name` 提示并自动关闭，第二个节点继续接收消息。测试结束后恢复原配置。

**图 15：重复节点名称测试**

![重复节点名称测试](../imgs/15-node-conflict.webp)

### 2.5 任务 5：Turtlesim 小乌龟基础

**键盘控制：** 分别运行 `rosrun turtlesim turtlesim_node` 和 `rosrun turtlesim turtle_teleop_key`，使用方向键控制小乌龟移动，成功留下运动轨迹。完成后停止键盘控制节点。

**图 16：小乌龟键盘控制**

![小乌龟键盘控制](../imgs/16-turtlesim-keyboard.webp)

**终端话题控制：** 使用 `rostopic list` 和 `rostopic info /turtle1/cmd_vel` 查询话题信息，确认速度话题为 `/turtle1/cmd_vel`，消息类型为 `geometry_msgs/Twist`，订阅节点为 `/turtlesim`。位置话题 `/turtle1/pose` 用于发布位置和朝向。

```bash
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

小乌龟成功沿当前方向移动并留下直线轨迹，到达窗口边界后停止发布指令。

**图 17：话题发布命令与运动轨迹**

![话题发布命令与运动轨迹](../imgs/17-rostopic-pub.webp)

**Python 画圆：** 执行 `rosservice call /reset` 重置仿真环境。在功能包的 `scripts` 目录编写 `draw_circle.py`，使用 `rospy` 和 `Twist` 消息向 `/turtle1/cmd_vel` 以 10 Hz 发布速度指令，设置 `linear.x=1.0`、`angular.z=1.0`。赋予执行权限后执行 `rosrun beginner_tutorials draw_circle.py`，成功绘制圆形轨迹。

**图 18：Python 画圆结果**

![Python 画圆结果](../imgs/18-draw-circle.webp)

## 3. 遇到的问题及解决方法

### 3.1 rosdep 更新失败

首次执行 `rosdep update --include-eol-distros` 时，下载 `osx-homebrew.yaml` 出现 `Connection reset by peer` 网络错误。重新执行同一命令后，依赖缓存更新成功，未再出现报错。

### 3.2 小乌龟到达边界

持续发布直线速度指令后，小乌龟到达窗口边界，终端提示 `Oh no! I hit the wall!`。使用 Ctrl+C 停止发布，再调用 `/reset` 服务重置位置和轨迹，继续完成画圆实验。

## 4. 实验总结

本周完成了全部五项必做任务，掌握了 Linux 基础命令与 Python 输入输出，成功搭建 ROS Noetic 环境，完成 Catkin 功能包创建、节点发布订阅通信及 Turtlesim 键盘、话题和 Python 程序控制。相关源码与实验图片分别保存在对应目录中。
