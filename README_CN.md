# Image Downloader / 图片批量下载工具

一个简单的 GUI 工具，从 Unsplash 批量下载高清图片。输入名称和文件名，点下载，完事。

<img width="506" height="487" alt="image" src="https://github.com/user-attachments/assets/5f05a311-9659-4753-8f96-32550775d56d" />
<br>
<img width="323" height="133" alt="image" src="https://github.com/user-attachments/assets/8b33bdb4-b282-418a-9604-4502cc5e21ef" />


## 功能

- **批量下载** — 粘贴多个搜索名称（每行一个，或逗号分隔）
- **Unsplash API** — 高质量、免费商用图片
- **可配置数量** — 每个名称下载 1 到 10 张
- **自定义文件名** — 每个搜索名称对应你指定的文件名
- **自动编号** — 下载多张时自动加序号，如 `cat_1.jpg`、`cat_2.jpg`

## 快速开始

### 方式一：便携版（Windows）

1. 从 [Releases](https://github.com/qingzhizhu517-rgb/image-downloader/releases) 下载 `ImageDownloader.exe`
2. 去 [unsplash.com/developers](https://unsplash.com/developers) 免费注册获取 Access Key
3. 双击运行 `ImageDownloader.exe`
4. 首次启动输入 Access Key（自动保存，下次不用再输）
5. 粘贴搜索名称和文件名，点击 Download

### 方式二：源码运行

```bash
git clone https://github.com/qingzhizhu517-rgb/image-downloader.git
cd tools
pip install -r requirements.txt
python image_downloader.py
```

## 使用说明

| 字段 | 说明 | 示例 |
|---|---|---|
| 搜索名称 | 每行一个，支持逗号分隔 | `猫, 狗, 兔子` |
| 文件名 | 每行一个，与名称一一对应 | `cat.jpg, dog.jpg, rabbit.jpg` |
| 每个名称下载数量 | 1-10 可选 | `3` |

图片保存在程序同级的 `downloads/` 文件夹。

## 自行打包

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --name ImageDownloader image_downloader.py
# 输出文件：dist/ImageDownloader.exe
```

## 技术栈

- Python 3.10+
- [customtkinter](https://github.com/TomSchimansky/CustomTkinter) — 现代 GUI 框架
- [Unsplash API](https://unsplash.com/developers) — 图片搜索
- [requests](https://github.com/psf/requests) — HTTP 请求
- [PyInstaller](https://pyinstaller.org) — 打包工具

## 获取 Unsplash Access Key

1. 打开 [unsplash.com/developers](https://unsplash.com/developers)
2. 点击 "Register as a developer"
3. 用你的 Unsplash 账号登录或注册
4. 同意 API 条款，进入 Dashboard
5. 点击 "New Application"（名称随便填）
6. 复制 Access Key，粘贴到程序里

> 免费额度：50 次请求/小时，个人使用足够。

## 许可证

MIT
