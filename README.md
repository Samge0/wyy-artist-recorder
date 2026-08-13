# 网易云歌手状态记录工具

定时监控网易云音乐歌手信息变化，记录数据变更并发送通知。


> 🌐 **[在线宣传页](https://samge0.github.io/wyy-artist-recorder/)** — 可视化了解功能特性与工作流程

## 功能特性

- 🎵 定时监控歌手详情（默认每小时）
- 📊 记录歌手和用户的详细状态信息
- 🔍 MD5去重，仅保存变化的数据
- 📝 自动生成变更备注，对比前后差异
- 🔔 支持 [Server酱](https://sct.ftqq.com/) 微信推送通知
- 🐳 Docker 一键部署
- 🌏 所有时间统一使用上海时区

## 技术栈

- Python 3.12
- MySQL 8.0
- requests - HTTP请求
- pymysql - 数据库操作
- pytz - 时区处理
- python-dotenv - 环境变量管理

## 项目结构

```
wyy-artist-recorder/
├── src/
│   ├── api.py          # API请求处理模块
│   ├── database.py     # 数据库操作模块
│   ├── config.py       # 配置管理模块
│   ├── notify.py       # 通知模块
│   └── main.py         # 主程序入口
├── sql/
│   └── init.sql        # 数据库初始化脚本
├── .env.example        # 环境变量示例
├── docker-compose.yml  # Docker编排配置
├── Dockerfile          # Docker镜像构建
└── requirements.txt    # Python依赖
```

## 环境配置

复制 `.env.example` 为 `.env` 并配置：

```bash
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=wyy_artist

# API配置（网易云第三方API接口地址）
API_BASE_URL=http://localhost:3000

# 歌手ID（多个用逗号分隔）
ARTIST_IDS=122448251,123456789

# 请求间隔（小时）
INTERVAL_HOURS=1

# Server酱通知（可选，不配置则不发送通知）
SERVER_CHAN_SEND_KEY=your_send_key
```

## 本地运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库

执行 `sql/init.sql` 脚本创建数据库和表。

### 3. 运行程序

```bash
python src/main.py
```

## Docker 部署

### 方式一：使用内置MySQL（推荐给没有MySQL的用户）

如果你本地没有MySQL数据库，可以使用以下配置自动启动自带MySQL的容器：

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，数据库配置保持默认即可（DB_HOST=mysql）

# 2. 启动服务（包含MySQL）
docker-compose -f docker-compose.with-mysql.yml -p wyy-artist-recorder-with-mysql up -d --build

# 3. 查看日志（所有服务）
docker-compose -f docker-compose.with-mysql.yml -p wyy-artist-recorder-with-mysql logs -f

# 查看特定服务的日志
docker-compose -f docker-compose.with-mysql.yml -p wyy-artist-recorder-with-mysql logs -f wyy-artist-recorder
docker-compose -f docker-compose.with-mysql.yml -p wyy-artist-recorder-with-mysql logs -f mysql

# [可选]销毁容器
docker-compose -f docker-compose.with-mysql.yml -p wyy-artist-recorder-with-mysql down

# [可选]销毁容器 - 连数据库文件一起销毁
docker-compose -f docker-compose.with-mysql.yml -p wyy-artist-recorder-with-mysql down -v
```

**说明**：
- MySQL数据会持久化存储在Docker volume `mysql_data` 中
- 默认root密码：`wyy_password`
- 数据库会自动执行 `sql/init.sql` 初始化脚本
- 应用服务会等待MySQL完全启动后再运行
- MySQL端口 `3306` 已映射到宿主机，可从宿主机连接访问

**连接容器中的MySQL并查询**：
```bash
# 直接执行docker中的SQL命令查询
docker exec -it wyy-mysql mysql -u root -pwyy_password --default-character-set=utf8mb4 -e "USE wyy_artist; SELECT * FROM artist_records;"
```

**查询数据示例**：
```sql
-- 先执行命令进入docker容器中的mysql: docker exec -it wyy-mysql mysql -u root -p --default-character-set=utf8mb4
-- 密码: wyy_password

-- 使用数据库
USE wyy_artist;

-- 查看所有记录
SELECT * FROM artist_records;

-- 查看指定歌手的最新记录
SELECT * FROM artist_records WHERE artist_id = 122448251 ORDER BY created_at DESC LIMIT 10;

-- 查看有变化的记录
SELECT * FROM artist_records WHERE remark != '首次记录' ORDER BY created_at DESC;

-- 统计每个歌手的记录数量
SELECT artist_id, artist_name, COUNT(*) as record_count
FROM artist_records
GROUP BY artist_id, artist_name
ORDER BY record_count DESC;
```

### 方式二：使用已有MySQL

如果你已经有MySQL数据库，可以使用基础配置：

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，修改数据库配置（DB_HOST、DB_PORT等）

# 2. 初始化数据库
# 在你的MySQL中执行 sql/init.sql 脚本

# 3. 启动服务
docker-compose up -d --build

# 4. 查看日志
docker-compose logs -f wyy-artist-recorder

# [可选]销毁容器
docker-compose down
```

### 单独构建运行

```bash
# 构建镜像，或可直接使用 `samge/wyy-artist-recorder`
docker build -t wyy-artist-recorder .

# 运行容器
docker run -d \
  --name wyy-artist-recorder \
  --env-file .env \
  --restart unless-stopped \
  wyy-artist-recorder
```

## 数据字段说明

| 字段 | 说明 |
|------|------|
| 歌手信息 | |
| artist_id | 歌手ID |
| artist_name | 歌手昵称 |
| artist_brief_desc | 歌手签名 |
| artist_album_size | 专辑数量 |
| artist_music_size | 音乐数量 |
| artist_mv_size | MV数量 |
| artist_avatar | 歌手头像链接 |
| artist_cover | 歌手背景图片链接 |
| 用户信息 | |
| user_id | 用户ID |
| user_nickname | 用户昵称 |
| user_signature | 用户签名 |
| user_city | 用户城市 |
| user_last_login_ip | 最后登录IP |
| user_last_login_time | 最后登录日期 |
| user_create_time | 用户创建日期 |
| user_avatar_url | 用户头像链接 |
| user_background_url | 用户背景图片链接 |
| user_vip_type | VIP类型 |
| user_vip_expire_time | VIP有效期（最大到期时间） |
| 记录信息 | |
| remark | 变化备注 |
| created_at | 记录创建日期（上海时区） |

## 注意事项

1. **URL去重**：计算MD5时，头像/背景链接只取文件名部分，避免CDN域名差异导致的误判
2. **时区处理**：所有时间字段统一转换为上海时区（Asia/Shanghai）
3. **MD5去重**：相同数据不会重复保存，仅记录有变化的快照
4. **变更对比**：每次保存时会对比上一条记录，自动生成变更备注

## 鸣谢
- [网易云音乐第三方 Node.js API-neteasecloudmusicapienhanced/api-enhanced](https://github.com/neteasecloudmusicapienhanced/api-enhanced)

## 相关截图
<img width="563" height="392" alt="image" src="https://github.com/user-attachments/assets/2f137161-5263-4160-90ff-537e0ea40ff9" />

<img width="1350" height="468" alt="image" src="https://github.com/user-attachments/assets/7a4c745b-2fdb-4d8c-9ec0-501f3be6106c" />

<img width="473" height="581" alt="image" src="https://github.com/user-attachments/assets/8a0c1690-62d4-44bf-96bc-7082617024db" />

<img width="757" height="554" alt="image" src="https://github.com/user-attachments/assets/73f99981-c631-4adc-9f41-48cf8569f930" />

## 许可证

MIT
