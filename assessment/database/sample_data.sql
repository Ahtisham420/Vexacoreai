-- VexaCore AI - Sample Data
-- Sample data for testing and demonstration

-- Insert sample users
INSERT INTO users (id, email, name, hashed_password, plan_type, daily_query_count, daily_premium_count) VALUES
(1, 'john.doe@example.com', 'John Doe', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8i', 'free', 15, 0),
(2, 'jane.smith@example.com', 'Jane Smith', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8i', 'pro', 45, 12),
(3, 'bob.wilson@example.com', 'Bob Wilson', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8i', 'expert', 120, 85),
(4, 'alice.johnson@example.com', 'Alice Johnson', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8i', 'free', 8, 0),
(5, 'mike.brown@example.com', 'Mike Brown', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8i', 'pro', 67, 23);

-- Insert sample sessions
INSERT INTO sessions (id, user_id, title, message_count, total_tokens, total_cost) VALUES
('session_001', 1, 'Python Web Development Help', 12, 2450, 0.00367),
('session_002', 1, 'Data Analysis Questions', 8, 1890, 0.00283),
('session_003', 2, 'Creative Writing Project', 25, 5670, 0.00850),
('session_004', 2, 'Code Review Assistance', 15, 3200, 0.00480),
('session_005', 3, 'Machine Learning Discussion', 40, 8900, 0.01335),
('session_006', 4, 'General Questions', 5, 890, 0.00133),
('session_007', 5, 'API Integration Help', 18, 4100, 0.00615);

-- Insert sample AI queries
INSERT INTO ai_queries (user_id, session_id, query_text, model_used, response, tokens_used, cost_usd, processing_time, status) VALUES
(1, 'session_001', 'How do I create a FastAPI endpoint that accepts JSON data?', 'gpt-4o', 'Here\'s how to create a FastAPI endpoint that accepts JSON data:\n\n```python\nfrom fastapi import FastAPI\nfrom pydantic import BaseModel\n\napp = FastAPI()\n\nclass Item(BaseModel):\n    name: str\n    price: float\n    is_offer: bool = None\n\n@app.post("/items/")\nasync def create_item(item: Item):\n    return item\n```\n\nThis creates a POST endpoint at `/items/` that automatically validates and deserializes JSON data.', 245, 0.00123, 1.2, 'completed'),
(1, 'session_001', 'What\'s the difference between async and sync functions in Python?', 'gpt-4o-mini', 'Async functions use `async def` and can be paused/resumed, while sync functions use regular `def` and run to completion. Async is better for I/O operations like API calls.', 156, 0.00023, 0.8, 'completed'),
(2, 'session_003', 'Write a short story about a robot learning to paint', 'claude-sonnet', 'The robot\'s metallic fingers trembled as it held the brush. For weeks, it had studied the great masters - Van Gogh\'s swirling stars, Monet\'s water lilies, Picasso\'s fractured perspectives. But now, facing the blank canvas, it felt something new: uncertainty.\n\n"Begin," whispered its programming, but the robot hesitated. It had calculated thousands of brush strokes, analyzed color theory, memorized composition rules. Yet something was missing.\n\nThen it remembered the human artist who had smiled at its first clumsy attempts. "Art isn\'t about perfection," she had said. "It\'s about feeling."\n\nThe robot dipped its brush in red paint and made the first stroke. It wasn\'t perfect, but it was honest. And for the first time, the robot understood what it meant to create.', 342, 0.00103, 2.1, 'completed'),
(2, 'session_004', 'Review this React component for best practices', 'gpt-4o', 'Looking at your React component, here are some suggestions for improvement:\n\n1. **Use TypeScript** for better type safety\n2. **Extract reusable logic** into custom hooks\n3. **Implement proper error boundaries**\n4. **Add loading states** for better UX\n5. **Use React.memo()** for performance optimization\n\nHere\'s an improved version:\n\n```jsx\nimport React, { useState, useEffect, useCallback } from \'react\';\nimport { useCustomHook } from \'./hooks\';\n\nconst MyComponent = React.memo(({ data, onUpdate }) => {\n  const { loading, error, result } = useCustomHook(data);\n  \n  const handleClick = useCallback(() => {\n    onUpdate(result);\n  }, [result, onUpdate]);\n  \n  if (loading) return <div>Loading...</div>;\n  if (error) return <div>Error: {error}</div>;\n  \n  return (\n    <button onClick={handleClick}>\n      {result}\n    </button>\n  );\n});\n```', 298, 0.00149, 1.5, 'completed'),
(3, 'session_005', 'Explain the difference between supervised and unsupervised learning', 'gpt-4o', '**Supervised Learning:**\n- Uses labeled training data (input-output pairs)\n- Goal: Learn a mapping from inputs to outputs\n- Examples: Classification, Regression\n- Algorithms: Linear Regression, Random Forest, Neural Networks\n\n**Unsupervised Learning:**\n- Uses unlabeled data (only inputs)\n- Goal: Discover hidden patterns or structure\n- Examples: Clustering, Dimensionality Reduction\n- Algorithms: K-means, PCA, Autoencoders\n\n**Key Differences:**\n1. **Data Requirements:** Supervised needs labels, unsupervised doesn\'t\n2. **Objective:** Supervised predicts outputs, unsupervised finds patterns\n3. **Evaluation:** Supervised uses accuracy metrics, unsupervised uses clustering quality\n4. **Applications:** Supervised for prediction tasks, unsupervised for exploration', 267, 0.00134, 1.3, 'completed'),
(4, 'session_006', 'What\'s the weather like today?', 'gpt-4o-mini', 'I don\'t have access to real-time weather data. You can check your local weather by visiting a weather website or using a weather app on your device.', 45, 0.00007, 0.3, 'completed'),
(5, 'session_007', 'How do I integrate Stripe payments into my Node.js app?', 'gpt-4o', 'Here\'s how to integrate Stripe payments in Node.js:\n\n1. **Install Stripe:**\n```bash\nnpm install stripe\n```\n\n2. **Initialize Stripe:**\n```javascript\nconst stripe = require(\'stripe\')(process.env.STRIPE_SECRET_KEY);\n```\n\n3. **Create a payment intent:**\n```javascript\napp.post(\'/create-payment-intent\', async (req, res) => {\n  try {\n    const paymentIntent = await stripe.paymentIntents.create({\n      amount: req.body.amount,\n      currency: \'usd\',\n    });\n    res.json({ clientSecret: paymentIntent.client_secret });\n  } catch (error) {\n    res.status(500).json({ error: error.message });\n  }\n});\n```\n\n4. **Frontend integration with Stripe Elements**\n\nRemember to handle webhooks for payment confirmation!', 234, 0.00117, 1.1, 'completed');

-- Insert sample subscriptions
INSERT INTO subscriptions (user_id, plan_name, status, current_period_start, current_period_end) VALUES
(2, 'pro', 'active', '2024-01-01 00:00:00', '2024-02-01 00:00:00'),
(3, 'expert', 'active', '2024-01-01 00:00:00', '2024-02-01 00:00:00'),
(5, 'pro', 'active', '2024-01-15 00:00:00', '2024-02-15 00:00:00');

-- Insert sample usage analytics
INSERT INTO usage_analytics (user_id, date, query_count, premium_query_count, total_tokens, total_cost, models_used) VALUES
(1, CURDATE(), 15, 0, 2450, 0.00367, '{"gpt-4o": 1, "gpt-4o-mini": 1}'),
(2, CURDATE(), 45, 12, 5670, 0.00850, '{"claude-sonnet": 1, "gpt-4o": 1}'),
(3, CURDATE(), 120, 85, 8900, 0.01335, '{"gpt-4o": 1}'),
(4, CURDATE(), 8, 0, 890, 0.00133, '{"gpt-4o-mini": 1}'),
(5, CURDATE(), 67, 23, 4100, 0.00615, '{"gpt-4o": 1}'),
(1, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 12, 0, 1890, 0.00283, '{"gpt-4o-mini": 1}'),
(2, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 38, 10, 4800, 0.00720, '{"gpt-4o": 2}'),
(3, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 95, 70, 7200, 0.01080, '{"gpt-4o": 3}');

-- Insert sample rate limits
INSERT INTO rate_limits (user_id, endpoint, window_start, request_count) VALUES
(1, '/api/v1/ai/query', DATE_FORMAT(NOW(), '%Y-%m-%d %H:00:00'), 3),
(2, '/api/v1/ai/query', DATE_FORMAT(NOW(), '%Y-%m-%d %H:00:00'), 8),
(3, '/api/v1/ai/query', DATE_FORMAT(NOW(), '%Y-%m-%d %H:00:00'), 15),
(4, '/api/v1/ai/query', DATE_FORMAT(NOW(), '%Y-%m-%d %H:00:00'), 2),
(5, '/api/v1/ai/query', DATE_FORMAT(NOW(), '%Y-%m-%d %H:00:00'), 12);

-- Insert sample model performance data
INSERT INTO model_performance (model_name, date, total_queries, successful_queries, failed_queries, avg_processing_time, avg_tokens_per_query, total_cost) VALUES
('gpt-4o', CURDATE(), 45, 44, 1, 1.3, 245, 0.0225),
('gpt-4o-mini', CURDATE(), 23, 23, 0, 0.8, 156, 0.00345),
('claude-sonnet', CURDATE(), 12, 12, 0, 2.1, 342, 0.01236),
('gpt-4o', DATE_SUB(CURDATE(), INTERVAL 1 DAY), 38, 37, 1, 1.4, 267, 0.01906),
('gpt-4o-mini', DATE_SUB(CURDATE(), INTERVAL 1 DAY), 15, 15, 0, 0.7, 145, 0.00218);

-- Insert sample user preferences
INSERT INTO user_preferences (user_id, default_model, theme, language, notifications_enabled, email_notifications) VALUES
(1, 'gpt-4o-mini', 'light', 'en', TRUE, TRUE),
(2, 'gpt-4o', 'dark', 'en', TRUE, TRUE),
(3, 'gpt-4o', 'auto', 'en', TRUE, FALSE),
(4, 'gpt-4o-mini', 'light', 'en', FALSE, FALSE),
(5, 'gpt-4o', 'dark', 'en', TRUE, TRUE);

-- Insert sample billing records
INSERT INTO billing (user_id, subscription_id, amount, currency, status, billing_period_start, billing_period_end, description) VALUES
(2, 1, 29.99, 'USD', 'paid', '2024-01-01', '2024-02-01', 'Pro Plan - Monthly'),
(3, 2, 99.99, 'USD', 'paid', '2024-01-01', '2024-02-01', 'Expert Plan - Monthly'),
(5, 3, 29.99, 'USD', 'pending', '2024-01-15', '2024-02-15', 'Pro Plan - Monthly');

-- Insert sample audit log entries
INSERT INTO audit_log (user_id, action, resource_type, resource_id, details, ip_address) VALUES
(1, 'login', 'user', '1', '{"method": "email", "success": true}', '192.168.1.100'),
(2, 'plan_upgrade', 'subscription', '1', '{"old_plan": "free", "new_plan": "pro"}', '192.168.1.101'),
(3, 'api_query', 'ai_query', '5', '{"model": "gpt-4o", "tokens": 267}', '192.168.1.102'),
(4, 'session_create', 'session', 'session_006', '{"title": "General Questions"}', '192.168.1.103'),
(5, 'file_upload', 'file', 'upload_001', '{"filename": "code.py", "size": 2048}', '192.168.1.104'); 