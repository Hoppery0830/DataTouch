# DataTouch

DataTouch 包含 STM32 主控、电机控制、ESP32 联网网关、K230 视觉处理和微信小程序。电机控制命令从小程序经云函数入库，由云托管控制服务通过 WebSocket 下发给 ESP32，再经 STM32F407VET6 控制电机。

触觉接线、标定及上位机入口见 [F4 触觉整合说明](STM32F407VET6/README_触觉整合.md)。视觉实验的数据流和接线见 [视觉实验结果联调](docs/integration/视觉实验结果联调_2026-11-14.md)。

## 仓库结构

| 目录 | 用途 | 工程入口 |
| --- | --- | --- |
| `STM32F407VET6/` | F4 主控、FreeRTOS 任务、电机及外设驱动 | `CMakeLists.txt`、CubeMX `.ioc` |
| `STM32F1/` | 早期 F1 原型 | `CMakeLists.txt`、CubeMX `.ioc` |
| `K230/` | 视觉处理、部署脚本和测试 | `README.md` |
| `ESP32/` | 串口通信、Wi-Fi、网页和云端通信 | `platformio.ini`、`README.md` |
| `miniprogram/` | 微信小程序及云函数 | `project.config.json`、`README.md` |
| `cloudrun/command-wake/` | ESP32 WebSocket 控制服务 | [部署与测试说明](cloudrun/command-wake/README.md) |
| `docs/` | 系统架构、硬件接线和跨端联调 | [文档索引](docs/README.md) |

## 打开和构建

- ESP32：使用 VS Code / PlatformIO 打开 `ESP32/`，或在仓库根目录执行 `pio run -d ESP32`。烧录时执行 `pio run -d ESP32 -t upload`。
- F4 / F1：分别打开相应目录，使用 ARM GCC、CMake 和 Ninja。在工程目录执行 `cmake --preset Debug`，然后执行 `cmake --build --preset Debug`。
- 小程序：微信开发者工具导入 `miniprogram/`，其中包含 `miniprogram/` 页面源码和 `cloudfunctions/` 云函数。
- K230：部署与测试命令见 [K230 说明](K230/README.md)。
- 多工程浏览：打开根目录 `DataTouch.code-workspace`；各工程保留自己的构建配置。

## 目录迁移说明

原 `stm32_f407/` 改为 `STM32F407VET6/`，原 `stm32/` 改为 `STM32F1/`，原 `k230/` 改为 `K230/`。原根目录的 `src/`、`include/`、`lib/`、`test/`、`platformio.ini` 和 ESP32 编辑器配置移入 `ESP32/`。

历史技术方案中的源码路径以编写时目录为准，查阅时按上述映射定位。迁移前生成的构建缓存可能含绝对路径，不能跨目录直接复用；请在新工程目录重新配置和构建。

跨端文档放在 `docs/`，单个工程的说明随源码维护。机械模型、PCB 工程、工具与交付包见 [DataTouch 资料目录](../DataTouch-资料/00_项目入口.md)。
