-- Check all users
SELECT id, email, full_name FROM users ORDER BY id;

-- Check chat rooms
SELECT id, customer_id, agent_id, status FROM chat_rooms ORDER BY id DESC LIMIT 5;

-- Check recent messages with sender info
SELECT
    cm.id,
    cm.chat_room_id,
    cm.sender_id,
    u.email as sender_email,
    cm.message,
    cm.created_at
FROM chat_messages cm
JOIN users u ON cm.sender_id = u.id
WHERE cm.is_system_message = false
ORDER BY cm.created_at DESC
LIMIT 10;
