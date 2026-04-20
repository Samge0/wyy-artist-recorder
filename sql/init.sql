-- 创建数据库
CREATE DATABASE IF NOT EXISTS wyy_artist DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE wyy_artist;

-- 创建歌手状态记录表
CREATE TABLE IF NOT EXISTS artist_records (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    record_md5 VARCHAR(32) NOT NULL UNIQUE COMMENT '记录MD5，用于去重',

    -- 歌手信息
    artist_id BIGINT COMMENT '歌手ID',
    artist_birthday VARCHAR(32) COMMENT '歌手生日',
    artist_name VARCHAR(255) COMMENT '歌手昵称',
    artist_brief_desc TEXT COMMENT '歌手签名',
    artist_album_size INT COMMENT '歌手专辑数量',
    artist_music_size INT COMMENT '歌手音乐数量',
    artist_mv_size INT COMMENT '歌手MV数量',
    artist_avatar VARCHAR(512) COMMENT '歌手头像链接',
    artist_cover VARCHAR(512) COMMENT '歌手背景图片链接',

    -- 用户信息
    user_id BIGINT COMMENT '用户ID',
    user_nickname VARCHAR(255) COMMENT '用户昵称',
    user_signature TEXT COMMENT '用户签名',
    user_city INT COMMENT '用户城市',
    user_last_login_ip VARCHAR(64) COMMENT '最后登录IP',
    user_last_login_time VARCHAR(32) COMMENT '最后登录日期',
    user_create_time VARCHAR(32) COMMENT '用户创建日期',
    user_avatar_url VARCHAR(512) COMMENT '用户头像链接',
    user_background_url VARCHAR(512) COMMENT '用户背景图片链接',
    user_vip_type INT COMMENT 'VIP类型',
    user_vip_expire_time VARCHAR(32) COMMENT 'VIP有效期（最大到期时间）',

    -- 记录信息
    remark TEXT COMMENT '变化备注',
    created_at DATETIME COMMENT '记录创建日期',

    INDEX idx_md5 (record_md5),
    INDEX idx_artist_id (artist_id),
    INDEX idx_user_id (user_id),
    INDEX idx_user_last_login_time (user_last_login_time),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='歌手状态记录表';
