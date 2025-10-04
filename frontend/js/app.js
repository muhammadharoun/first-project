const API_BASE = 'http://localhost:8000/api/v1';
let authToken = localStorage.getItem('authToken');
let currentUser = JSON.parse(localStorage.getItem('currentUser') || 'null');

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    if (authToken && currentUser) {
        showDashboard();
        loadUserData();
        loadPaymentMethods();
    } else {
        showAuth();
    }
});

// Show/Hide Sections
function showAuth() {
    document.getElementById('authSection').classList.remove('hidden');
    document.getElementById('dashboardSection').classList.add('hidden');
}

function showDashboard() {
    document.getElementById('authSection').classList.add('hidden');
    document.getElementById('dashboardSection').classList.remove('hidden');
    document.getElementById('userName').textContent = currentUser?.full_name || '';
}

function showLogin() {
    document.getElementById('loginForm').classList.remove('hidden');
    document.getElementById('registerForm').classList.add('hidden');
    clearMessage();
}

function showRegister() {
    document.getElementById('loginForm').classList.add('hidden');
    document.getElementById('registerForm').classList.remove('hidden');
    clearMessage();
}

// Tab Navigation
function showTab(tab) {
    const tabs = document.querySelectorAll('.tab');
    tabs.forEach(t => t.classList.remove('active'));
    event.target.classList.add('active');

    document.getElementById('profileTab').classList.add('hidden');
    document.getElementById('paymentTab').classList.add('hidden');
    document.getElementById('ordersTab').classList.add('hidden');

    if (tab === 'profile') {
        document.getElementById('profileTab').classList.remove('hidden');
    } else if (tab === 'payment') {
        document.getElementById('paymentTab').classList.remove('hidden');
        loadPaymentMethods();
    } else if (tab === 'orders') {
        document.getElementById('ordersTab').classList.remove('hidden');
        loadOrders();
    }
}

// Message Handling
function showMessage(message, type, containerId = 'messageContainer') {
    const container = document.getElementById(containerId);
    container.innerHTML = `<div class="message ${type}">${message}</div>`;
    setTimeout(() => clearMessage(containerId), 5000);
}

function clearMessage(containerId = 'messageContainer') {
    const container = document.getElementById(containerId);
    if (container) container.innerHTML = '';
}

// API Helper
async function apiRequest(endpoint, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        ...(authToken && { 'Authorization': `Bearer ${authToken}` })
    };

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers: { ...headers, ...options.headers }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Request failed');
        }

        return data;
    } catch (error) {
        throw error;
    }
}

// Authentication Handlers
async function handleRegister(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.classList.add('loading');
    btn.textContent = 'Creating account...';

    try {
        const userData = {
            email: document.getElementById('regEmail').value,
            password: document.getElementById('regPassword').value,
            full_name: document.getElementById('regFullName').value,
            phone: document.getElementById('regPhone').value || null
        };

        const response = await apiRequest('/auth/register', {
            method: 'POST',
            body: JSON.stringify(userData)
        });

        authToken = response.access_token;
        currentUser = response.user;
        localStorage.setItem('authToken', authToken);
        localStorage.setItem('currentUser', JSON.stringify(currentUser));

        showMessage('Account created successfully!', 'success');
        setTimeout(() => {
            showDashboard();
            loadUserData();
        }, 1000);

    } catch (error) {
        showMessage(error.message, 'error');
    } finally {
        btn.classList.remove('loading');
        btn.textContent = 'Register';
    }
}

async function handleLogin(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.classList.add('loading');
    btn.textContent = 'Logging in...';

    try {
        const credentials = {
            email: document.getElementById('loginEmail').value,
            password: document.getElementById('loginPassword').value
        };

        const response = await apiRequest('/auth/login', {
            method: 'POST',
            body: JSON.stringify(credentials)
        });

        authToken = response.access_token;
        currentUser = response.user;
        localStorage.setItem('authToken', authToken);
        localStorage.setItem('currentUser', JSON.stringify(currentUser));

        showMessage('Login successful!', 'success');
        setTimeout(() => {
            showDashboard();
            loadUserData();
            loadPaymentMethods();
        }, 1000);

    } catch (error) {
        showMessage(error.message, 'error');
    } finally {
        btn.classList.remove('loading');
        btn.textContent = 'Login';
    }
}

function handleLogout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('authToken');
    localStorage.removeItem('currentUser');
    showAuth();
    showLogin();
}

// Profile Handlers
async function loadUserData() {
    try {
        const user = await apiRequest('/account/profile');
        currentUser = user;
        localStorage.setItem('currentUser', JSON.stringify(user));

        document.getElementById('profileEmail').textContent = user.email;
        document.getElementById('profileName').textContent = user.full_name;
        document.getElementById('profilePhone').textContent = user.phone || 'Not provided';
        document.getElementById('profileDate').textContent = new Date(user.created_at).toLocaleDateString();

        document.getElementById('updateName').value = user.full_name;
        document.getElementById('updatePhone').value = user.phone || '';
    } catch (error) {
        showMessage(error.message, 'error', 'dashboardMessage');
    }
}

async function handleUpdateProfile(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.classList.add('loading');
    btn.textContent = 'Updating...';

    try {
        const updateData = {
            full_name: document.getElementById('updateName').value,
            phone: document.getElementById('updatePhone').value || null
        };

        const user = await apiRequest('/account/profile', {
            method: 'PUT',
            body: JSON.stringify(updateData)
        });

        currentUser = user;
        localStorage.setItem('currentUser', JSON.stringify(user));
        document.getElementById('userName').textContent = user.full_name;

        showMessage('Profile updated successfully!', 'success', 'dashboardMessage');
        loadUserData();

    } catch (error) {
        showMessage(error.message, 'error', 'dashboardMessage');
    } finally {
        btn.classList.remove('loading');
        btn.textContent = 'Update Profile';
    }
}

// Payment Methods Handlers
async function loadPaymentMethods() {
    try {
        const response = await apiRequest('/account/payment-methods');
        const container = document.getElementById('paymentMethodsList');

        if (response.payment_methods.length === 0) {
            container.innerHTML = '<p style="color: #666;">No payment methods added yet.</p>';
            return;
        }

        container.innerHTML = response.payment_methods.map(pm => `
            <div class="payment-card">
                <div class="card-info">
                    <div class="card-type">${pm.card_type.toUpperCase()}</div>
                    <div class="card-details">
                        <p><strong>**** **** **** ${pm.card_last4}</strong></p>
                        <p>${pm.card_holder_name}</p>
                        <p>Expires: ${pm.expiry_month}/${pm.expiry_year}</p>
                    </div>
                </div>
                <div style="display: flex; align-items: center; gap: 10px;">
                    ${pm.is_default ? '<span class="default-badge">Default</span>' : ''}
                    <button onclick="deletePaymentMethod(${pm.id})" class="delete-btn">Delete</button>
                </div>
            </div>
        `).join('');

    } catch (error) {
        showMessage(error.message, 'error', 'dashboardMessage');
    }
}

async function handleAddPayment(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.classList.add('loading');
    btn.textContent = 'Adding...';

    try {
        const paymentData = {
            card_number: document.getElementById('cardNumber').value,
            card_holder_name: document.getElementById('cardHolder').value,
            expiry_month: parseInt(document.getElementById('expiryMonth').value),
            expiry_year: parseInt(document.getElementById('expiryYear').value),
            card_type: document.getElementById('cardType').value,
            is_default: document.getElementById('isDefault').checked
        };

        await apiRequest('/account/payment-methods', {
            method: 'POST',
            body: JSON.stringify(paymentData)
        });

        showMessage('Payment method added successfully!', 'success', 'dashboardMessage');
        e.target.reset();
        loadPaymentMethods();

    } catch (error) {
        showMessage(error.message, 'error', 'dashboardMessage');
    } finally {
        btn.classList.remove('loading');
        btn.textContent = 'Add Payment Method';
    }
}

async function deletePaymentMethod(id) {
    if (!confirm('Are you sure you want to delete this payment method?')) return;

    try {
        await apiRequest(`/account/payment-methods/${id}`, {
            method: 'DELETE'
        });

        showMessage('Payment method deleted successfully!', 'success', 'dashboardMessage');
        loadPaymentMethods();

    } catch (error) {
        showMessage(error.message, 'error', 'dashboardMessage');
    }
}

// ============================================
// Feature 2: Orders with SSE Tracking
// ============================================

// Store active EventSource connections
const activeStreams = {};

// Create Order
async function handleCreateOrder(e) {
    e.preventDefault();
    const menuItemData = document.getElementById('menuItemSelect').value.split(':');
    
    const orderData = {
        restaurant_id: parseInt(document.getElementById('restaurantSelect').value),
        delivery_address: document.getElementById('deliveryAddress').value,
        items: [{
            menu_item_id: parseInt(menuItemData[0]),
            quantity: parseInt(document.getElementById('quantity').value)
        }]
    };

    try {
        const response = await apiRequest('/orders', {
            method: 'POST',
            body: JSON.stringify(orderData)
        });
        
        showMessage('Order placed successfully! 🎉', 'success', 'dashboardMessage');
        document.querySelector('#ordersTab form').reset();
        await loadOrders();
        
        // Auto-start tracking
        setTimeout(() => startOrderTracking(response.id), 1000);
    } catch (error) {
        showMessage(error.message || 'Failed to create order', 'error', 'dashboardMessage');
    }
}

// Load Orders
async function loadOrders() {
    try {
        const orders = await apiRequest('/orders');
        displayOrders(orders);
    } catch (error) {
        showMessage('Failed to load orders', 'error', 'dashboardMessage');
    }
}

// Display Orders
function displayOrders(orders) {
    const container = document.getElementById('ordersList');
    
    if (orders.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #999;">No orders yet. Place your first order!</p>';
        return;
    }

    container.innerHTML = orders.map(order => `
        <div class="order-card" id="order-${order.id}">
            <div class="order-header">
                <div class="order-id">Order #${order.id}</div>
                <div class="order-status status-${order.status.replace('_', '-')}">${order.status.replace('_', ' ').toUpperCase()}</div>
            </div>
            <div class="order-details">
                <p><strong>Restaurant:</strong> Restaurant #${order.restaurant_id}</p>
                <p><strong>Delivery Address:</strong> ${order.delivery_address}</p>
                <p><strong>Driver:</strong> ${order.driver_id ? `Driver #${order.driver_id}` : 'Not assigned yet'}</p>
                <p><strong>Total:</strong> <span class="order-amount">$${order.total_amount.toFixed(2)}</span></p>
                <p><strong>Created:</strong> ${new Date(order.created_at).toLocaleString()}</p>
            </div>
            <div id="driver-location-${order.id}" class="driver-location">
                <!-- Driver location will appear here -->
            </div>
            <div class="status-timeline" id="timeline-${order.id}">
                <!-- Status updates will appear here -->
            </div>
            <div class="order-actions">
                <button class="btn-track" onclick="startOrderTracking(${order.id})">
                    📡 Track Order Status
                </button>
                ${order.driver_id ? `
                <button class="btn-track" onclick="startDriverTracking(${order.id})">
                    🚗 Track Driver Location
                </button>
                <button class="btn-track" onclick="stopDriverTracking(${order.id})" style="background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);">
                    🛑 Stop Tracking
                </button>
                <button class="btn-simulate" onclick="simulateDriverMovement(${order.driver_id}, ${order.id})">
                    📍 Simulate Driver Movement
                </button>` : ''}
                <button class="btn-simulate" onclick="simulateOrderProgress(${order.id}, '${order.status}')">
                    🔄 Simulate Next Status
                </button>
            </div>
            <div id="sse-status-${order.id}"></div>
        </div>
    `).join('');
}

// Start SSE Order Tracking
function startOrderTracking(orderId) {
    // Close existing connection if any
    if (activeStreams[orderId]) {
        activeStreams[orderId].close();
    }

    // EventSource doesn't support custom headers, so pass token as query parameter
    const eventSource = new EventSource(`${API_BASE}/orders/${orderId}/stream?token=${authToken}`);

    activeStreams[orderId] = eventSource;

    // Show SSE indicator
    const statusContainer = document.getElementById(`sse-status-${orderId}`);
    statusContainer.innerHTML = '<div class="sse-indicator">SSE Connected - Live Updates</div>';

    eventSource.addEventListener('connected', (event) => {
        const data = JSON.parse(event.data);
        console.log('SSE Connected:', data);
        addStatusUpdate(orderId, 'Connected to real-time tracking');
    });

    eventSource.addEventListener('status', (event) => {
        const data = JSON.parse(event.data);
        console.log('Status Update:', data);
        
        // Update order status badge
        const statusBadge = document.querySelector(`#order-${orderId} .order-status`);
        if (statusBadge) {
            statusBadge.className = `order-status status-${data.status.replace('_', '-')}`;
            statusBadge.textContent = data.status.replace('_', ' ').toUpperCase();
        }
        
        // Add to timeline
        addStatusUpdate(orderId, data.message, data.timestamp);
    });

    eventSource.onerror = (error) => {
        console.error('SSE Error:', error);
        statusContainer.innerHTML = '<div class="message error">Connection lost. Trying to reconnect...</div>';
        
        // Auto-reconnect after 3 seconds
        setTimeout(() => {
            if (document.getElementById(`order-${orderId}`)) {
                startOrderTracking(orderId);
            }
        }, 3000);
    };
}

// Add Status Update to Timeline
function addStatusUpdate(orderId, message, timestamp) {
    const timeline = document.getElementById(`timeline-${orderId}`);
    if (!timeline) return;

    const time = timestamp ? new Date(timestamp).toLocaleTimeString() : new Date().toLocaleTimeString();
    const updateHtml = `
        <div class="status-update">
            <span class="status-update-time">${time}</span>
            <span>${message}</span>
        </div>
    `;
    
    timeline.insertAdjacentHTML('afterbegin', updateHtml);
}

// Simulate Order Progress (for testing)
async function simulateOrderProgress(orderId, currentStatus) {
    const statusFlow = ['pending', 'confirmed', 'preparing', 'ready', 'picked_up', 'delivering', 'delivered'];
    const currentIndex = statusFlow.indexOf(currentStatus);
    
    if (currentIndex === -1 || currentIndex >= statusFlow.length - 1) {
        showMessage('Order is already at final status', 'error', 'dashboardMessage');
        return;
    }
    
    const nextStatus = statusFlow[currentIndex + 1];
    
    try {
        await apiRequest(`/orders/${orderId}/status`, {
            method: 'PUT',
            body: JSON.stringify({ status: nextStatus })
        });
        
        showMessage(`Order status updated to: ${nextStatus}`, 'success', 'dashboardMessage');
    } catch (error) {
        showMessage('Failed to update order status', 'error', 'dashboardMessage');
    }
}

// Cleanup SSE connections when user logs out
const originalHandleLogout = handleLogout;
handleLogout = function() {
    // Close all active SSE connections
    Object.values(activeStreams).forEach(stream => stream.close());
    originalHandleLogout();
};

// ============================================
// Feature 3: Driver Location Tracking with SSE
// ============================================

// Store active driver location streams
const activeDriverStreams = {};

// Store previous locations for interpolation
const driverLocationHistory = {};

// Location interpolation for smooth movement
function interpolateLocation(orderId, newLat, newLng) {
    const history = driverLocationHistory[orderId] || [];
    
    // Add new location to history
    const newLocation = {
        lat: newLat,
        lng: newLng,
        timestamp: Date.now()
    };
    
    history.push(newLocation);
    
    // Keep only last 5 locations for interpolation
    if (history.length > 5) {
        history.shift();
    }
    
    driverLocationHistory[orderId] = history;
    
    // If we have previous location, animate between them
    if (history.length >= 2) {
        const prevLocation = history[history.length - 2];
        const currentLocation = history[history.length - 1];
        
        animateDriverMovement(orderId, prevLocation, currentLocation);
    }
    
    return newLocation;
}

// Animate driver movement between two points
function animateDriverMovement(orderId, fromLocation, toLocation) {
    const steps = 20; // Number of animation steps
    const duration = 2000; // 2 seconds animation
    const stepDuration = duration / steps;
    
    const latDiff = toLocation.lat - fromLocation.lat;
    const lngDiff = toLocation.lng - fromLocation.lng;
    
    let currentStep = 0;
    
    const animationInterval = setInterval(() => {
        currentStep++;
        const progress = currentStep / steps;
        
        // Smooth easing function
        const easedProgress = 1 - Math.pow(1 - progress, 3);
        
        const currentLat = fromLocation.lat + (latDiff * easedProgress);
        const currentLng = fromLocation.lng + (lngDiff * easedProgress);
        
        updateDriverMarker(orderId, currentLat, currentLng, progress < 1);
        
        if (currentStep >= steps) {
            clearInterval(animationInterval);
        }
    }, stepDuration);
}

// Update driver marker on map
function updateDriverMarker(orderId, lat, lng, isAnimating = false) {
    const mapContainer = document.getElementById(`driver-map-${orderId}`);
    if (!mapContainer) return;
    
    const marker = mapContainer.querySelector('.driver-marker');
    if (marker) {
        // Calculate position on mini-map (simplified)
        const mapWidth = mapContainer.offsetWidth;
        const mapHeight = mapContainer.offsetHeight;
        
        // Simple projection (this would be more complex with real maps)
        const x = ((lng + 180) / 360) * mapWidth;
        const y = ((90 - lat) / 180) * mapHeight;
        
        marker.style.left = `${Math.max(10, Math.min(mapWidth - 20, x))}px`;
        marker.style.top = `${Math.max(10, Math.min(mapHeight - 20, y))}px`;
        marker.style.opacity = isAnimating ? '0.8' : '1';
        
        // Add pulse animation for new updates
        if (!isAnimating) {
            marker.classList.add('pulse');
            setTimeout(() => marker.classList.remove('pulse'), 1000);
        }
    }
}

// Start Driver Location Tracking (SSE)
function startDriverTracking(orderId) {
    // Close existing connection if any
    if (activeDriverStreams[orderId]) {
        activeDriverStreams[orderId].close();
    }

    const eventSource = new EventSource(`${API_BASE}/drivers/orders/${orderId}/location/stream?token=${authToken}`);
    activeDriverStreams[orderId] = eventSource;

    // Show tracking indicator
    const locationContainer = document.getElementById(`driver-location-${orderId}`);
    locationContainer.innerHTML = `
        <div class="driver-tracking-active">
            <div class="sse-indicator">🚗 Driver Location Tracking Active</div>
            <div id="driver-position-${orderId}" class="driver-position">
                <p>Waiting for driver location...</p>
            </div>
        </div>
    `;

    // Health check - send ping every 30 seconds to keep connection alive
    const healthCheckInterval = setInterval(() => {
        if (activeDriverStreams[orderId] && activeDriverStreams[orderId].readyState === EventSource.OPEN) {
            // Connection is healthy, continue
            console.log(`Driver tracking health check OK for order ${orderId}`);
        } else {
            // Connection lost, clear interval
            clearInterval(healthCheckInterval);
        }
    }, 30000);

    // Store health check interval for cleanup
    if (!activeDriverStreams[orderId]) {
        activeDriverStreams[orderId] = {};
    }
    activeDriverStreams[orderId].healthCheck = healthCheckInterval;

    eventSource.addEventListener('connected', (event) => {
        const data = JSON.parse(event.data);
        console.log('Driver Tracking Connected:', data);
        
        const positionDiv = document.getElementById(`driver-position-${orderId}`);
        positionDiv.innerHTML = `
            <p><strong>Driver:</strong> ${data.driver_name}</p>
            <p>Tracking started... Waiting for location updates</p>
        `;
    });

    eventSource.addEventListener('location', (event) => {
        const data = JSON.parse(event.data);
        console.log('Driver Location Update:', data);
        
        // Use interpolation for smooth movement
        const interpolatedLocation = interpolateLocation(orderId, data.latitude, data.longitude);
        
        const positionDiv = document.getElementById(`driver-position-${orderId}`);
        positionDiv.innerHTML = `
            <div class="location-update">
                <div class="driver-info">
                    <p><strong>Driver:</strong> ${data.driver_name}</p>
                    <p><strong>📍 Location:</strong> ${data.latitude.toFixed(6)}, ${data.longitude.toFixed(6)}</p>
                    <p><strong>🕐 Updated:</strong> ${new Date(data.timestamp).toLocaleTimeString()}</p>
                </div>
                <div class="driver-map" id="driver-map-${orderId}">
                    <div class="map-background"></div>
                    <div class="driver-marker" title="Driver Location">
                        <div class="marker-icon">🚗</div>
                    </div>
                    <div class="map-coordinates">
                        Lat: ${data.latitude.toFixed(4)}° | Lng: ${data.longitude.toFixed(4)}°
                    </div>
                </div>
                <div class="location-stats">
                    <div class="stat">
                        <span class="stat-label">Updates Received:</span>
                        <span class="stat-value">${driverLocationHistory[orderId]?.length || 1}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Connection:</span>
                        <span class="stat-value connection-status">🟢 Live</span>
                    </div>
                </div>
            </div>
        `;
        
        // Initialize the marker position
        setTimeout(() => updateDriverMarker(orderId, data.latitude, data.longitude), 100);
    });

    eventSource.onerror = (error) => {
        console.error('Driver Tracking Error:', error);
        const locationContainer = document.getElementById(`driver-location-${orderId}`);
        locationContainer.innerHTML = `
            <div class="connection-error">
                <div class="message error">🔌 Driver tracking connection lost. Reconnecting...</div>
                <div class="reconnect-progress">
                    <div class="progress-bar"></div>
                </div>
            </div>
        `;
        
        // Update connection status if stats exist
        const connectionStatus = document.querySelector(`#driver-position-${orderId} .connection-status`);
        if (connectionStatus) {
            connectionStatus.innerHTML = '🔴 Reconnecting...';
        }
        
        // Auto-reconnect with exponential backoff
        const reconnectDelay = Math.min(3000 * Math.pow(2, (activeDriverStreams[orderId]?.reconnectAttempts || 0)), 30000);
        
        setTimeout(() => {
            if (document.getElementById(`order-${orderId}`)) {
                if (!activeDriverStreams[orderId]) {
                    activeDriverStreams[orderId] = { reconnectAttempts: 0 };
                }
                activeDriverStreams[orderId].reconnectAttempts = (activeDriverStreams[orderId].reconnectAttempts || 0) + 1;
                startDriverTracking(orderId);
            }
        }, reconnectDelay);
    };
}

// Simulate Driver Movement
async function simulateDriverMovement(driverId, orderId) {
    try {
        const response = await apiRequest(`/drivers/simulate-movement/${driverId}/${orderId}`, {
            method: 'POST'
        });
        
        showMessage(`Driver location updated! ${response.message}`, 'success', 'dashboardMessage');
    } catch (error) {
        showMessage('Failed to simulate driver movement', 'error', 'dashboardMessage');
    }
}

// Enhanced cleanup function
function cleanupDriverStreams() {
    // Close all active driver location streams and health checks
    Object.entries(activeDriverStreams).forEach(([orderId, streamData]) => {
        if (streamData) {
            // Close SSE connection
            if (typeof streamData.close === 'function') {
                streamData.close();
            }
            // Clear health check interval
            if (streamData.healthCheck) {
                clearInterval(streamData.healthCheck);
            }
        }
    });
    
    // Clear location history
    Object.keys(driverLocationHistory).forEach(key => {
        delete driverLocationHistory[key];
    });
    
    // Clear active streams
    Object.keys(activeDriverStreams).forEach(key => {
        delete activeDriverStreams[key];
    });
}

// Update cleanup to close driver streams too
const originalCleanup = handleLogout;
handleLogout = function() {
    cleanupDriverStreams();
    originalCleanup();
};

// Stop specific driver tracking
function stopDriverTracking(orderId) {
    const streamData = activeDriverStreams[orderId];
    if (streamData) {
        // Close SSE connection
        if (typeof streamData.close === 'function') {
            streamData.close();
        }
        // Clear health check interval
        if (streamData.healthCheck) {
            clearInterval(streamData.healthCheck);
        }
        delete activeDriverStreams[orderId];
    }
    
    if (driverLocationHistory[orderId]) {
        delete driverLocationHistory[orderId];
    }
    
    const locationContainer = document.getElementById(`driver-location-${orderId}`);
    if (locationContainer) {
        locationContainer.innerHTML = '<div class="message info">🛑 Driver tracking stopped</div>';
    }
}
