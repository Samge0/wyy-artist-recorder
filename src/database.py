"""
数据库操作模块
"""
from typing import Optional

import pymysql
from pymysql.cursors import DictCursor

from config import Config


class Database:
    def __init__(self):
        self.host = Config.DB_HOST
        self.port = Config.DB_PORT
        self.user = Config.DB_USER
        self.password = Config.DB_PASSWORD
        self.database = Config.DB_NAME
        self.connection = None

    def connect(self):
        """建立数据库连接"""
        self.connection = pymysql.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database,
            charset='utf8mb4',
            cursorclass=DictCursor
        )
        return self.connection

    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()

    def check_md5_exists(self, md5: str) -> bool:
        """检查MD5是否已存在"""
        cursor = self.connection.cursor()
        sql = "SELECT id FROM artist_records WHERE record_md5 = %s"
        cursor.execute(sql, (md5,))
        result = cursor.fetchone()
        return result is not None

    def get_latest_record(self, artist_id: int) -> Optional[dict]:
        """获取指定歌手的最新记录"""
        cursor = self.connection.cursor()
        sql = """
        SELECT * FROM artist_records
        WHERE artist_id = %s
        ORDER BY created_at DESC
        LIMIT 1
        """
        cursor.execute(sql, (artist_id,))
        return cursor.fetchone()

    def insert_record(self, record: dict) -> int:
        """插入记录"""
        cursor = self.connection.cursor()
        sql = """
        INSERT INTO artist_records (
            record_md5,
            artist_id, artist_birthday, artist_name, artist_brief_desc,
            artist_album_size, artist_music_size, artist_mv_size,
            artist_avatar, artist_cover,
            user_id, user_nickname, user_signature, user_city,
            user_last_login_ip, user_last_login_time, user_create_time, user_avatar_url,
            user_background_url, user_vip_type, user_vip_expire_time, remark, created_at
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
        """
        cursor.execute(sql, (
            record['record_md5'],
            record['artist_id'],
            record['artist_birthday'],
            record['artist_name'],
            record['artist_brief_desc'],
            record['artist_album_size'],
            record['artist_music_size'],
            record['artist_mv_size'],
            record['artist_avatar'],
            record['artist_cover'],
            record['user_id'],
            record['user_nickname'],
            record['user_signature'],
            record['user_city'],
            record['user_last_login_ip'],
            record['user_last_login_time'],
            record['user_create_time'],
            record['user_avatar_url'],
            record['user_background_url'],
            record['user_vip_type'],
            record['user_vip_expire_time'],
            record['remark'],
            record['created_at']
        ))
        self.connection.commit()
        return cursor.lastrowid
