-- Create restaurants table
CREATE TABLE IF NOT EXISTS restaurants (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    address VARCHAR NOT NULL,
    phone VARCHAR,
    cuisine_type VARCHAR,
    rating FLOAT DEFAULT 0.0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create menu_items table
CREATE TABLE IF NOT EXISTS menu_items (
    id SERIAL PRIMARY KEY,
    restaurant_id INTEGER NOT NULL REFERENCES restaurants(id) ON DELETE CASCADE,
    name VARCHAR NOT NULL,
    description TEXT,
    price FLOAT NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create drivers table
CREATE TABLE IF NOT EXISTS drivers (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    vehicle_type VARCHAR NOT NULL,
    license_plate VARCHAR NOT NULL,
    phone VARCHAR NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    rating FLOAT DEFAULT 0.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create driver_locations table (for Feature 3: WebSocket)
CREATE TABLE IF NOT EXISTS driver_locations (
    id SERIAL PRIMARY KEY,
    driver_id INTEGER NOT NULL REFERENCES drivers(id) ON DELETE CASCADE,
    latitude FLOAT NOT NULL,
    longitude FLOAT NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create orders table
CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    restaurant_id INTEGER NOT NULL REFERENCES restaurants(id),
    driver_id INTEGER REFERENCES drivers(id),
    status VARCHAR NOT NULL DEFAULT 'pending',
    total_amount FLOAT NOT NULL,
    delivery_address VARCHAR NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create order_items table
CREATE TABLE IF NOT EXISTS order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    menu_item_id INTEGER NOT NULL REFERENCES menu_items(id),
    quantity INTEGER NOT NULL,
    price FLOAT NOT NULL
);

-- Insert sample restaurants
INSERT INTO restaurants (name, address, phone, cuisine_type, rating) VALUES
('Pizza Palace', '123 Main St', '555-0101', 'Italian', 4.5),
('Burger Junction', '456 Oak Ave', '555-0102', 'American', 4.2),
('Sushi Master', '789 Pine Rd', '555-0103', 'Japanese', 4.8)
ON CONFLICT DO NOTHING;

-- Insert sample menu items
INSERT INTO menu_items (restaurant_id, name, description, price, is_available) VALUES
(1, 'Margherita Pizza', 'Classic tomato and mozzarella', 12.99, true),
(1, 'Pepperoni Pizza', 'Spicy pepperoni with cheese', 14.99, true),
(2, 'Classic Burger', 'Beef patty with lettuce and tomato', 9.99, true),
(2, 'Cheese Burger', 'Double cheese with bacon', 11.99, true),
(3, 'California Roll', 'Crab, avocado, cucumber', 8.99, true),
(3, 'Salmon Sashimi', 'Fresh salmon slices', 15.99, true)
ON CONFLICT DO NOTHING;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_orders_user_id ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_menu_items_restaurant ON menu_items(restaurant_id);
CREATE INDEX IF NOT EXISTS idx_driver_locations_driver ON driver_locations(driver_id);
