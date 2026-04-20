"""
主程序入口
"""
import time
import sys

from api import WyyAPI
from database import Database
from config import Config
from notify import Notifier


def fetch_and_save_artist(api: WyyAPI, db: Database, artist_id: int) -> bool:
    """
    获取并保存歌手数据

    Args:
        api: API客户端
        db: 数据库客户端
        artist_id: 歌手ID

    Returns:
        bool: 是否成功保存（True表示保存成功，False表示跳过或失败）
    """
    print(f"正在获取歌手 {artist_id} 的详情...")

    # 获取歌手详情
    data = api.get_artist_detail(artist_id)
    if not data:
        print(f"获取歌手 {artist_id} 详情失败")
        return False

    # 解析数据
    record = api.parse_record(data)
    artist_name = record['artist_name']

    # 检查MD5是否已存在
    if db.check_md5_exists(record['record_md5']):
        print(f"歌手 {artist_id} 数据无变化，跳过记录 (MD5: {record['record_md5']})")
        return False

    # 获取最新记录，对比变化
    old_record = db.get_latest_record(artist_id)
    if old_record:
        # 对比变化并填充remark
        record['remark'] = api.compare_records(old_record, record)
        if record['remark']:
            print(f"歌手 {artist_id} 数据发生变化:\n{record['remark']}")
    else:
        record['remark'] = "首次记录"

    # 插入记录
    try:
        record_id = db.insert_record(record)
        print(f"成功保存歌手 {artist_id} 的记录 (ID: {record_id}, MD5: {record['record_md5']})")

        # 发送通知（非首次记录且有变化）
        if old_record and record['remark']:
            title = f"网易云音乐歌手信息变化 - {artist_name}"
            content = f"歌手ID: {artist_id}\n\n{record['remark']}\n\n时间: {record['created_at']}"
            Notifier.send_server_chan(title, content)

        return True
    except Exception as e:
        print(f"保存歌手 {artist_id} 记录失败: {e}")
        return False


def main():
    """主函数"""
    # 验证配置
    is_valid, error_msg = Config.validate()
    if not is_valid:
        print(f"配置错误: {error_msg}")
        sys.exit(1)

    # 获取配置
    artist_ids = Config.get_artist_id_list()
    interval_hours = Config.INTERVAL_HOURS

    print(f"配置: 监控 {len(artist_ids)} 个歌手，间隔 {interval_hours} 小时")
    print(f"歌手ID列表: {artist_ids}")

    # 初始化客户端
    api = WyyAPI()
    db = Database()

    # 连接数据库（带重试机制）
    max_retries = 30
    retry_interval = 2
    for attempt in range(1, max_retries + 1):
        try:
            db.connect()
            print("数据库连接成功")
            break
        except Exception as e:
            if attempt < max_retries:
                print(f"数据库连接失败，请检查配置是否正确 ({Config.DB_HOST}:{Config.DB_PORT} | 尝试 {attempt}/{max_retries}): {e}")
                print(f"等待 {retry_interval} 秒后重试...")
                time.sleep(retry_interval)
            else:
                print(f"数据库连接失败，已达到最大重试次数，请检查配置是否正确: {Config.DB_HOST}:{Config.DB_PORT} | {e}")
                sys.exit(1)

    # 首次执行
    print("=" * 50)
    print("开始首次执行...")
    print("=" * 50)

    for artist_id in artist_ids:
        fetch_and_save_artist(api, db, artist_id)

    print("=" * 50)
    print("首次执行完成")

    # 定时循环
    interval_seconds = int(interval_hours * 3600)
    print(f"等待 {interval_hours} 小时后再次执行...")

    while True:
        try:
            time.sleep(interval_seconds)

            # 重新连接数据库（防止连接超时）
            db.close()
            db.connect()

            print("=" * 50)
            print("开始新一轮执行...")
            print("=" * 50)

            for artist_id in artist_ids:
                fetch_and_save_artist(api, db, artist_id)

            print("=" * 50)
            print(f"执行完成，等待 {interval_hours} 小时后再次执行...")

        except KeyboardInterrupt:
            print("\n收到中断信号，退出程序")
            break
        except Exception as e:
            print(f"执行过程中发生错误: {e}")
            print(f"将在 {interval_hours} 小时后重试...")

    # 清理资源
    db.close()


if __name__ == "__main__":
    main()
