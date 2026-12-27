# 冰脊回声　Ice Echo

极地科考队员在营地外踩实冰面，压下探针，再抬腕核对读数。三个镜头各 52 帧，合计 6.500 秒。Blender 4.5.18 LTS，1920 × 1080，24 fps，原创拟音，含可编辑角色、相机和剪辑工程。

[下载成片 · 9.3 MB](https://raw.githubusercontent.com/niutouchong/ice-echo-studio/main/IceEcho.mp4)　·　[绑定演示](https://raw.githubusercontent.com/niutouchong/ice-echo-studio/main/RigControl.mp4)　·　[角色转面](Turnaround.png)　·　[完整工程发布区](https://github.com/niutouchong/ice-echo-studio/releases)

![三个镜头的首、中、末帧与制作信息](Overview.png)

## 审片顺序

| 镜头 | 源帧 | 建议检查 |
| --- | --- | --- |
| 测线 | 1–52 | 第 21 帧右脚抬起，36 帧落脚。防寒服、背负装备和冰爪随重心运动。 |
| 测深 | 53–104 | 第 53 帧探针触雪，74 帧下探约 20.7 厘米，98 帧看腕表。 |
| 呼应 | 105–156 | 第 112 帧闭眼，134 帧张口，156 帧恢复闭口。 |

角色有 10 组可拆服装及器材、63 根骨骼、4 条两骨 IK 和 22 条表情形态键驱动。角色是虚构成年人，按镜头需要塑造。眼角和眉根的极近景保留数字雕塑感。白雾与雪壳用程序材质、关键帧和体积表现。

## 工程与复核

- [分镜表](shotlist.csv)、[资源清单](manifest.json)、[原件校验值](SHA256SUMS) 与 [实际检查输出](verification.txt) 可独立阅读。
- [制作脚本和说明](Production-notes.zip) 只含源码和文档，便于先查生成方式与授权记录。完整生产文件请使用 Releases 中的 **IceEcho-v1.zip**，GitHub 自动生成的 Source code 压缩包只包含本页审片材料。
- 完整包展开到 IceEcho 文件夹，内含 01 至 08 八组目录。先打开 01_project/IceEcho.blend，再检查 05_edit/IceEcho_Edit.blend。保留相对目录结构。剪辑引用 156 张 16 位 PNG 和两条声音分轨。
- 同机另一路径重新打开归档工程，深度核验通过 19 项。完整核验需 Blender、FFmpeg 和 FFprobe。在解压后的 IceEcho 目录运行以下命令。

```sh
shasum -a 256 -c SHA256SUMS
blender --background --factory-startup --disable-autoexec 01_project/IceEcho.blend --python-exit-code 10 --python verify.py -- --all --deep
```

完整归档共 243 个文件。IceEcho-v1.zip 为 1,490,109,324 字节，SHA-256 为 `93360aafd9ddaee08f037b73faca698453ed52917906dc22d999cd291865f235`。

## 来源和使用

本作由 Codex 辅助制作，角色、几何、材质、动作、场景和音效均为本次原创。未引入第三方人物素材、语音、音乐或外部模型。随包列出工具、素材清单和未签署的附件草案。公开链接供订单交付和复核，其他使用依约定范围执行。未附开源授权。
