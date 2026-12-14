# WebExtract Studio 1.0.0 · 简体中文

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md)

## 从获准访问的网页提取数据

在波斯语桌面界面中选择静态 HTML 表格或列表的重复行，预览字段并导出 Excel、CSV 或 JSONL。SQLite 按页保存进度，支持去重和中断后续跑。只有应用开启时才执行计划任务。

## 安装与试运行

**1.** 从可信仓库下载并解压源码。在项目根目录用 Python 3.11 创建虚拟环境。

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

激活环境后，安装锁定版本的依赖和浏览器。首次下载需要联网。请为本地示例指定一个尚不存在的目录。

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** 命令行示例应生成三条唯一记录。第一条命令打开桌面界面；第二条仅用于恢复已中断的任务，项目定义和输出目录必须与原来一致。

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

遵守访问权限和 robots 规则。备份未加密；向外部模型发送数据需要明确授权。Windows 版本尚未通过验收。

> [!WARNING]
> ⚠️ **免责声明与商业使用条款:**
> 本项目由个人独立开发，仅用于教学、科研和学术用途。任何商业利用、工业复制或在营利性系统中使用，均须事先取得原发布者和源材料所有者的明确书面许可。作者不对超出研究范围的使用或未经授权的商业部署承担责任。
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
