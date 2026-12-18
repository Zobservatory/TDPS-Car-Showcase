# TDPS Car | Dual-controller line following

**Embedded systems · STM32 · Sensor integration**  
智能小车项目展示 ｜ 双控制器分工、循迹调试与离线验证

部分赛道设计的有问题导致必须加个计数器来做特解，想要做通解的可以把counter和部分buffer删了再把PID调回对称状态。
用双板是因为一块板子时钟要做通信轮询的话太卡了，挂中断上部分情况下会影响counter计数而且uart会出毛病，所以用板间通信了
Some track designs have issues that necessitate the addition of a counter to find a particular solution; if you wish to find a general solution, you can remove the counter and some buffers, then reset the PID to its symmetric state.
We use two boards because, with a single board, the clock becomes too sluggish when performing communication polling; in some cases, using interrupts can affect the counter count and cause the UART to malfunction, so we have opted for inter-board communication instead.
## Why a car can steer the wrong way

A line appeared on the expected side of the display while the wheels turned in the opposite direction. The physical sensor order and the bit order read by the steering logic had to agree. We adopted a single left-to-right representation across both paths.

~~~mermaid
flowchart LR
  IR[Eight reflectance sensors] --> Main[Main STM32]
  Range[Radar and ultrasound] --> Side[Secondary STM32]
  Side -->|Obstacle and finish events| Main
  Side --> Telemetry[Radio and display]
  Main --> Drive[Steering and motors]
~~~

The main controller handles line tracking, branch selection and recovery on a nominal 10 ms tick. The secondary board interprets range measurements and reports discrete events. This keeps communication work out of the steering loop.

## Run a sensor experiment

Use Python 3.10 or later. No external packages or hardware are required.

~~~sh
python sensor_demo.py
~~~

The [standalone example](sensor_demo.py) decodes an active-low byte. A dark sensor is shown as `#`. The illustrative offset averages active positions relative to the array center. It is measured in sensor spacings and is not a motor command.

| Input | Physical pattern | Offset |
|---|---|---:|
| 0x7F | `#.......` | −3.5 |
| 0xE7 | `...##...` | 0 |
| 0xFE | `.......#` | +3.5 |
| 0xFF | `........` | No line |

An offset of zero can also mean every sensor is active. A controller must distinguish that case from a narrow centered line before choosing how to steer.

## Verification

| Check | Result |
|---|---|
| Public example | All 256 byte patterns checked for consistency, plus four direction and loss cases |
| Firmware decoder, separate host test | 2,048 sensor states and 256 branch decisions passed |
| Main board rebuild | 14,328 bytes of code, 0 errors, 0 warnings |
| Secondary board rebuild | 10,844 bytes of code, 0 errors, 0 warnings |

The firmware builds used ARM Compiler 5.06 update 5 for STM32F103C8. 

