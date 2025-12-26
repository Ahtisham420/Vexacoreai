-- VexaCore AI - Database Schema
-- Complete database structure for the VexaCore AI platform

-- Users table (core user management)
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    plan_type ENUM('free', 'pro', 'expert') DEFAULT 'free',
    daily_query_count INT DEFAULT 0,
    daily_premium_count INT DEFAULT 0,
    last_login DATETIME,
    is_active BOOLEAN DEFAULT TRUE,
    email_verified BOOLEAN DEFAULT FALSE,
    INDEX idx_email (email),
    INDEX idx_plan_type (plan_type),
    INDEX idx_created_at (created_at)
);

-- AI queries table (tracking all AI interactions)
CREATE TABLE ai_queries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    session_id VARCHAR(255) NOT NULL,
    query_text TEXT NOT NULL,
    model_used VARCHAR(50) NOT NULL,
    response TEXT,
    tokens_used INT DEFAULT 0,
    cost_usd DECIMAL(8,6) DEFAULT 0.000000,
    processing_time FLOAT DEFAULT 0,
    status ENUM('pending', 'completed', 'failed', 'cancelled') DEFAULT 'pending',
    error_message TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id),
    INDEX idx_model_used (model_used),
    INDEX idx_created_at (created_at),
    INDEX idx_status (status)
);

-- Subscriptions table (subscription management)
CREATE TABLE subscriptions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    plan_name VARCHAR(50) NOT NULL,
    status ENUM('active', 'cancelled', 'expired', 'pending', 'past_due') NOT NULL,
    current_period_start DATETIME,
    current_period_end DATETIME,
    cancel_at_period_end BOOLEAN DEFAULT FALSE,
    cancelled_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_plan_name (plan_name),
    INDEX idx_period_end (current_period_end)
);

-- Usage analytics table (daily usage tracking)
CREATE TABLE usage_analytics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    date DATE NOT NULL,
    query_count INT DEFAULT 0,
    premium_query_count INT DEFAULT 0,
    total_tokens INT DEFAULT 0,
    total_cost DECIMAL(10,6) DEFAULT 0.000000,
    models_used JSON,
    avg_processing_time FLOAT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_date (user_id, date),
    INDEX idx_user_id (user_id),
    INDEX idx_date (date),
    INDEX idx_total_cost (total_cost)
);

-- Sessions table (chat session management)
CREATE TABLE sessions (
    id VARCHAR(255) PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    message_count INT DEFAULT 0,
    total_tokens INT DEFAULT 0,
    total_cost DECIMAL(10,6) DEFAULT 0.000000,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at),
    INDEX idx_is_active (is_active)
);

-- Rate limiting table (rate limit tracking)
CREATE TABLE rate_limits (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    endpoint VARCHAR(100) NOT NULL,
    window_start DATETIME NOT NULL,
    request_count INT DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_endpoint_window (user_id, endpoint, window_start),
    INDEX idx_user_id (user_id),
    INDEX idx_window_start (window_start)
);

-- API keys table (for external integrations)
CREATE TABLE api_keys (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    key_hash VARCHAR(255) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    permissions JSON,
    last_used DATETIME,
    expires_at DATETIME,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_key_hash (key_hash),
    INDEX idx_is_active (is_active)
);

-- Billing table (billing history)
CREATE TABLE billing (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    subscription_id INT,
    amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    status ENUM('pending', 'paid', 'failed', 'refunded') DEFAULT 'pending',
    billing_period_start DATE,
    billing_period_end DATE,
    description TEXT,
    stripe_invoice_id VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    paid_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);

-- Model performance table (tracking AI model performance)
CREATE TABLE model_performance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_name VARCHAR(50) NOT NULL,
    date DATE NOT NULL,
    total_queries INT DEFAULT 0,
    successful_queries INT DEFAULT 0,
    failed_queries INT DEFAULT 0,
    avg_processing_time FLOAT DEFAULT 0,
    avg_tokens_per_query FLOAT DEFAULT 0,
    total_cost DECIMAL(10,6) DEFAULT 0.000000,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_model_date (model_name, date),
    INDEX idx_model_name (model_name),
    INDEX idx_date (date)
);

-- User preferences table (user settings and preferences)
CREATE TABLE user_preferences (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    default_model VARCHAR(50) DEFAULT 'gpt-4o-mini',
    theme ENUM('light', 'dark', 'auto') DEFAULT 'auto',
    language VARCHAR(10) DEFAULT 'en',
    notifications_enabled BOOLEAN DEFAULT TRUE,
    email_notifications BOOLEAN DEFAULT TRUE,
    max_tokens_per_query INT DEFAULT 4096,
    auto_save_sessions BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id)
);

-- Audit log table (for security and compliance)
CREATE TABLE audit_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50),
    resource_id VARCHAR(255),
    details JSON,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_action (action),
    INDEX idx_created_at (created_at),
    INDEX idx_resource (resource_type, resource_id)
);

-- Create indexes for better performance
CREATE INDEX idx_ai_queries_user_session ON ai_queries(user_id, session_id);
CREATE INDEX idx_usage_analytics_user_date ON usage_analytics(user_id, date);
CREATE INDEX idx_sessions_user_active ON sessions(user_id, is_active);
CREATE INDEX idx_rate_limits_user_window ON rate_limits(user_id, window_start);

-- Add comments for documentation
ALTER TABLE users COMMENT = 'Core user accounts and plan information';
ALTER TABLE ai_queries COMMENT = 'All AI query interactions and responses';
ALTER TABLE subscriptions COMMENT = 'User subscription plans and billing periods';
ALTER TABLE usage_analytics COMMENT = 'Daily usage statistics and cost tracking';
ALTER TABLE sessions COMMENT = 'Chat session management and metadata';
ALTER TABLE rate_limits COMMENT = 'Rate limiting enforcement tracking';
ALTER TABLE api_keys COMMENT = 'API key management for external integrations';
ALTER TABLE billing COMMENT = 'Billing history and payment tracking';
ALTER TABLE model_performance COMMENT = 'AI model performance metrics';
ALTER TABLE user_preferences COMMENT = 'User settings and customization preferences';
ALTER TABLE audit_log COMMENT = 'Security audit trail for compliance'; 