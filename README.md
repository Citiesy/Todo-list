# Todo List（Python 后端 + HTML 前端）

这是一个可在多端运行的 Todo-list 程序，包含：

- Python 后端（本地 JSON 文件持久化）
- HTML/CSS/JavaScript 前端
- 支持任务新增、删除、状态切换
- 创建任务时可设置：
  - 重要程度：1~5
  - 类型：长期任务 / 短期任务
- 看板筛选：全部、未开始、进行中、已完成

> 界面无 Emoji、无渐变，适合手机与桌面浏览器访问，也可在 Termux 场景中使用。

---

## 1. 项目结构

```text
Todo-list/
├── backend.py      # Python 后端：API + 静态文件服务
├── index.html      # 页面结构
├── styles.css      # 页面样式
├── script.js       # 前端交互逻辑（调用后端 API）
└── tasks.json      # 运行后自动生成，本地任务数据
```

---

## 2. 运行环境要求

- Python 3.9+（推荐 3.10 及以上）
- 现代浏览器（Chrome / Edge / Firefox / Android 浏览器）

无需安装第三方 Python 包（使用标准库实现）。

---

## 3. 快速启动（桌面 Linux/macOS）

在项目目录执行：

```bash
python3 backend.py --host 127.0.0.1 --port 8000
```

看到以下信息说明启动成功：

```text
Todo backend is running on http://127.0.0.1:8000
```

在浏览器打开：

```text
http://127.0.0.1:8000
```

---

## 4. Termux 详细部署教程（Android）

### 4.1 安装基础工具

```bash
pkg update -y && pkg upgrade -y
pkg install -y python git
```

### 4.2 获取项目代码

如果你有仓库地址：

```bash
git clone <你的仓库地址> Todo-list
cd Todo-list
```

如果是本地拷贝，直接 `cd` 到项目目录即可。

### 4.3 启动服务

```bash
python backend.py --host 0.0.0.0 --port 8000
```

默认示例使用 `0.0.0.0:8000`（允许局域网设备访问）。

如果仅本机访问，建议使用：`python backend.py --host 127.0.0.1 --port 8000`。

### 4.4 在手机浏览器访问

同一台手机上可直接访问：

```text
http://127.0.0.1:8000
```

如果你希望在局域网其它设备访问，请先查看手机 IP（示例命令）：

```bash
ip addr show wlan0
```

然后在其他设备访问：

```text
http://<你的手机IP>:8000
```

> 注意：需要保证设备在同一局域网，并允许对应端口访问。

---

## 5. 数据存储说明

- 所有任务存储在项目目录下的 `tasks.json`。
- 文件会在首次启动时自动创建。
- 你可以定期备份该文件，实现任务数据迁移。

---

## 6. 功能说明

### 6.1 添加任务

在“创建任务”中填写：

- 任务名称
- 重要程度（1~5）
- 任务类型（长期/短期）
- 初始状态（未开始/进行中/已完成）

点击“添加任务”后立即写入后端存储。

### 6.2 删除任务

每个任务卡片右侧有“删除”按钮，点击即可删除并持久化。

### 6.3 状态切换

每个任务可切换状态：

- 未开始
- 进行中
- 已完成

状态更新后会实时保存。

### 6.4 四个看板筛选

- 全部
- 未开始
- 进行中
- 已完成

点击 Tab 可按状态过滤显示。

---

## 7. 后端 API（可选）

- `GET /api/tasks`：获取全部任务
- `POST /api/tasks`：创建任务
- `PUT /api/tasks/<id>`：更新任务状态
- `DELETE /api/tasks/<id>`：删除任务

创建任务请求体示例：

```json
{
  "id": "uuid",
  "title": "完成周报",
  "priority": 4,
  "type": "long",
  "status": "doing",
  "createdAt": 1700000000000
}
```

---

## 8. 常见问题

### 8.1 页面打不开

- 确认 `python backend.py` 仍在运行。
- 确认访问地址和端口正确（默认 `8000`）。

### 8.2 任务未保存

- 检查项目目录是否有写权限。
- 查看 `tasks.json` 是否存在并可写。

### 8.3 端口冲突

可使用参数或环境变量指定监听地址和端口：

```bash
python backend.py --host 127.0.0.1 --port 9000
```

或：

```bash
HOST=0.0.0.0 PORT=9000 python backend.py
```

然后访问：

```text
http://127.0.0.1:9000
```

---

## 9. 开发者检查命令

```bash
python3 -m py_compile backend.py
node --check script.js
```

