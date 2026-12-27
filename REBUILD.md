# 在空目录中重建《冰脊回声》

仅需两个可直接阅读的 Python 文件和 Blender 4.5.18 LTS。无需下载逐帧包。工程中的队员、毛发、装备、表情、骨架和三段动作会从空场景重新生成。原版成片 6.5 秒，24 fps，共 156 帧。

[重建源码](RebuildIceEcho.py)  ·  [验证源码](VerifyIceEcho.py)  ·  [参考报告](native_test.json)  ·  [完整交付 v1.0.0](https://github.com/niutouchong/ice-echo-studio/releases/tag/v1.0.0)

## 启动和核验

先检查两个脚本，然后以原文件名保存到同一空目录。下面的 `blender` 指 Blender 可执行文件。如果它未加入 PATH，请换为本机的完整路径。已有目标文件时，程序会停止，避免覆盖原作。

```sh
blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 10 --python RebuildIceEcho.py -- --target IceEcho.blend
blender --background --factory-startup --disable-autoexec --threads 4 IceEcho.blend --python-exit-code 10 --python VerifyIceEcho.py -- --deep --report native.json
```

本机不同目录、两个独立进程复跑的末行结果如下。

```text
REBUILT IceEcho.blend
ICE_ECHO_OK 11 {"package": false, "deep": true}
```

验证检查全部 156 帧与八组工程内容摘要。此次报告与原生工程的参考报告逐字节一致。报告 SHA-256 为 `ec084e2d10080b736f2aa25c69e015bcdb51b14e40607e2e87cdac132fddd986`。不同操作系统的浮点结果、文件元数据和二进制大小可能不同。尚未在第二台实体机实测。

重建脚本按原始建模顺序串接 19 个模块，分段注释列出原路径与摘要。验证脚本内置原生摘要的算法和预期值。两份脚本只重建并检查角色主工程，未包含原帧、音轨和剪辑时间线。需要核查生产包时，请用 [正式版本](https://github.com/niutouchong/ice-echo-studio/releases/tag/v1.0.0) 和其中的 `verify.py -- --all --deep`。本补充未替换发布的原文件。

## 来源与权利文件

以下四份文件与交付包中 `02_assets/` 的同名文件逐字节相同，路径均按正式生产包描述，可查 [SHA256SUMS](SHA256SUMS)。

- [制作来源、参与方和权属记录](rights.md)
- [13 类部件及制作文件对应表](provenance.csv)
- [第三方创作素材表](third_party.csv) 仅有表头。作品没有引入第三方创作素材。
- [交付附件 A 草案](agreement.md) 未签署。实际提交与接收方、具体用途及许可范围留待双方确认。

公开文件供项目验收与复核。商用、转让、训练、评测等用途请按双方确认的约定处理。
