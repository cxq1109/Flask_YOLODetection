-- MySQL数据库初始化脚本
-- 创建数据库
CREATE DATABASE IF NOT EXISTS defect_detection CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 使用数据库
USE defect_detection;

-- 创建用户表
-- 注意：created_at使用DATETIME类型但不设置默认值，兼容旧版MySQL
-- 在插入数据时使用NOW()函数设置created_at的值
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100),
    created_at DATETIME,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 创建图片上传记录表
CREATE TABLE IF NOT EXISTS uploads (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending',
    detection_result TEXT,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 插入默认管理员账户（密码：admin123）
-- 注意：使用NOW()函数设置created_at字段
INSERT IGNORE INTO users (username, password, email, created_at) VALUES 
('admin', 'scrypt:32768:8:1$2b$12$8K1p/a0dL1x0S0S0S0S0$2b$12$8K1p/a0dL1x0S0S0S0S0S0', 'admin@example.com', NOW());
