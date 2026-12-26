# 终端命令索引

RM-01 · 天山 OS 0.8.1　[文档中心](README.md)

在天山 OS 网页中用 `root` 打开「终端」。先输入 `help` 查看当前固件提供的命令。用 `help fan` 查看一个命令的参数。切换界面语言后重新查询即可。

- 确认目标计算机。管理端的 `uptime` 显示控制器运行时间。登录远程主机后，同名命令查询远端。
- 查看网络可用 `ifconfig`。查看存储可用 `df -h`。查看自动化配置来源可用 `auto --config status`。
- 运维锁定也会限制 root 的直接远程操作。命令执行前核对目标、权限与参数。

## 按注册模块查找

下表来自[内置命令](../components/ts_console/src/ts_console_builtin.c)和[命令注册入口](../components/ts_console/commands/ts_cmd_register.c)。包含别名。能否使用取决于构建选项和当前权限。

| 模块 | 命令 |
| --- | --- |
| [auto](../components/ts_console/commands/ts_cmd_auto.c) | `auto` |
| [config](../components/ts_console/commands/ts_cmd_config.c) | `config` |
| [device](../components/ts_console/commands/ts_cmd_device.c) | `device` |
| [dhcp](../components/ts_console/commands/ts_cmd_dhcp.c) | `dhcp` |
| [fan](../components/ts_console/commands/ts_cmd_fan.c) | `fan` |
| [fs](../components/ts_console/commands/ts_cmd_fs.c) | `ls`、`cat`、`cd`、`pwd`、`mkdir`、`rm`、`cp`、`mv`、`hexdump` |
| [gpio](../components/ts_console/commands/ts_cmd_gpio.c) | `gpio` |
| [hosts](../components/ts_console/commands/ts_cmd_hosts.c) | `hosts` |
| [key](../components/ts_console/commands/ts_cmd_key.c) | `key` |
| [led](../components/ts_console/commands/ts_cmd_led.c) | `led` |
| [monitor](../components/ts_console/commands/ts_cmd_monitor.c) | `monitor` |
| [nat](../components/ts_console/commands/ts_cmd_nat.c) | `nat` |
| [net](../components/ts_console/commands/ts_cmd_net.c) | `net`、`ip`、`ifconfig` |
| [ota](../components/ts_console/commands/ts_cmd_ota.c) | `ota` |
| [power](../components/ts_console/commands/ts_cmd_power.c) | `power` |
| [service](../components/ts_console/commands/ts_cmd_service.c) | `service` |
| [sftp](../components/ts_console/commands/ts_cmd_sftp.c) | `scp`、`sftp` |
| [ssh](../components/ts_console/commands/ts_cmd_ssh.c) | `ssh-keygen`、`ssh-copy-id`、`ssh` |
| [storage](../components/ts_console/commands/ts_cmd_storage.c) | `storage`、`df` |
| [system](../components/ts_console/commands/ts_cmd_system.c) | `system`、`uptime`、`uname` |
| [temp](../components/ts_console/commands/ts_cmd_temp.c) | `temp` |
| [voltprot](../components/ts_console/commands/ts_cmd_voltprot.c) | `voltprot` |
| [wifi](../components/ts_console/commands/ts_cmd_wifi.c) | `wifi` |
| [builtin](../components/ts_console/src/ts_console_builtin.c) | `help`、`version`、`sysinfo`、`tasks`、`free`、`reboot`、`clear`、`echo`、`lang`、`log`、`ps` |

[查看历史资料](archive/legacy/COMMAND_REFERENCE.md)
