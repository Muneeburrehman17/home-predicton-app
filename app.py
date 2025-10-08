import streamlit as st
import time
import json
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from PIL import Image
import random

# Page config
st.set_page_config(
    page_title="Advanced Smart Home System",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.metric-container {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 0.5rem;
    margin: 0.5rem 0;
}
.stButton > button {
    width: 100%;
    border-radius: 20px;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'devices' not in st.session_state:
    st.session_state.devices = {
        'living_room_light': {'status': False, 'brightness': 50},
        'bedroom_light': {'status': False, 'brightness': 70},
        'kitchen_light': {'status': False, 'brightness': 80},
        'living_room_fan': {'status': False, 'speed': 2},
        'bedroom_fan': {'status': False, 'speed': 1},
        'ac': {'status': False, 'temperature': 24},
        'front_door': {'locked': True},
        'back_door': {'locked': True},
        'security_camera': {'status': True, 'recording': False}
    }

if 'energy_data' not in st.session_state:
    st.session_state.energy_data = {
        'lights': 45, 'fans': 30, 'ac': 120, 'others': 25
    }

if 'schedules' not in st.session_state:
    st.session_state.schedules = []

if 'notifications' not in st.session_state:
    st.session_state.notifications = []

if 'weather' not in st.session_state:
    st.session_state.weather = {
        'temperature': 28, 'humidity': 65, 'condition': 'Sunny'
    }

if 'energy_history' not in st.session_state:
    dates = [datetime.now() - timedelta(days=i) for i in range(7, 0, -1)]
    st.session_state.energy_history = {
        'dates': dates,
        'usage': [random.randint(180, 250) for _ in range(7)]
    }

# Header
st.title("🏠 Smart Home Control System")
st.markdown("---")

# Sidebar for navigation
st.sidebar.title("🏠 Navigation")
page = st.sidebar.selectbox("Select Page", ["Dashboard", "Lighting", "Climate", "Security", "Energy", "Automation", "Weather", "Settings"])

# Quick controls in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("⚡ Quick Actions")
if st.sidebar.button("🔄 Refresh All"):
    st.rerun()
if st.sidebar.button("🚨 Emergency Mode"):
    for device in st.session_state.devices:
        if 'status' in st.session_state.devices[device]:
            st.session_state.devices[device]['status'] = False
    st.sidebar.success("Emergency mode activated!")

if page == "Dashboard":
    # Real-time metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    active_devices = sum(1 for d in st.session_state.devices.values() if d.get('status', False))
    total_energy = sum(st.session_state.energy_data.values())
    
    with col1:
        st.metric("Active Devices", active_devices, f"+{random.randint(0,2)}")
    with col2:
        st.metric("Energy Usage", f"{total_energy}W", f"↑{random.randint(5,15)}W")
    with col3:
        st.metric("Temperature", f"{st.session_state.weather['temperature']}°C", "↓2°C")
    with col4:
        security_status = "🔒 Secure" if all(d.get('locked', True) for d in st.session_state.devices.values() if 'locked' in d) else "🔓 Unlocked"
        st.metric("Security", security_status)
    with col5:
        st.metric("Humidity", f"{st.session_state.weather['humidity']}%", "↑3%")
    
    # Live status indicators
    st.markdown("### 📊 Live Status")
    col1, col2 = st.columns(2)
    
    with col1:
        # Device status chart
        device_status = {'On': active_devices, 'Off': len(st.session_state.devices) - active_devices}
        fig = px.pie(values=list(device_status.values()), names=list(device_status.keys()), 
                    title="Device Status")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Energy trend
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=st.session_state.energy_history['dates'], 
                                y=st.session_state.energy_history['usage'],
                                mode='lines+markers', name='Energy Usage'))
        fig.update_layout(title="7-Day Energy Trend", xaxis_title="Date", yaxis_title="Usage (W)")
        st.plotly_chart(fig, use_container_width=True)
    
    # Smart controls
    st.markdown("### 🎛️ Smart Controls")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🌙 Night Mode"):
            st.session_state.devices['living_room_light']['status'] = False
            st.session_state.devices['bedroom_light']['status'] = True
            st.session_state.devices['bedroom_light']['brightness'] = 20
            st.session_state.devices['ac']['temperature'] = 22
            st.success("Night mode activated!")
    
    with col2:
        if st.button("🌅 Morning Mode"):
            for light in ['living_room_light', 'kitchen_light']:
                st.session_state.devices[light]['status'] = True
                st.session_state.devices[light]['brightness'] = 80
            st.session_state.devices['ac']['temperature'] = 24
            st.success("Morning mode activated!")
    
    with col3:
        if st.button("🏠 Away Mode"):
            for device in st.session_state.devices:
                if 'status' in st.session_state.devices[device]:
                    st.session_state.devices[device]['status'] = False
            for door in ['front_door', 'back_door']:
                st.session_state.devices[door]['locked'] = True
            st.success("Away mode activated!")
    
    with col4:
        if st.button("🎉 Party Mode"):
            for light in ['living_room_light', 'bedroom_light', 'kitchen_light']:
                st.session_state.devices[light]['status'] = True
                st.session_state.devices[light]['brightness'] = 100
            st.success("Party mode activated!")
    
    # Notifications
    if st.session_state.notifications:
        st.markdown("### 🔔 Recent Notifications")
        for notif in st.session_state.notifications[-3:]:
            st.info(f"⏰ {notif['time']} - {notif['message']}")

elif page == "Lighting":
    st.header("💡 Lighting Control")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Living Room")
        living_light = st.toggle("Living Room Light", st.session_state.devices['living_room_light']['status'])
        st.session_state.devices['living_room_light']['status'] = living_light
        
        if living_light:
            brightness = st.slider("Brightness", 0, 100, st.session_state.devices['living_room_light']['brightness'])
            st.session_state.devices['living_room_light']['brightness'] = brightness
        
        st.subheader("Kitchen")
        kitchen_light = st.toggle("Kitchen Light", st.session_state.devices['kitchen_light']['status'])
        st.session_state.devices['kitchen_light']['status'] = kitchen_light
        
        if kitchen_light:
            brightness = st.slider("Kitchen Brightness", 0, 100, st.session_state.devices['kitchen_light']['brightness'])
            st.session_state.devices['kitchen_light']['brightness'] = brightness
    
    with col2:
        st.subheader("Bedroom")
        bedroom_light = st.toggle("Bedroom Light", st.session_state.devices['bedroom_light']['status'])
        st.session_state.devices['bedroom_light']['status'] = bedroom_light
        
        if bedroom_light:
            brightness = st.slider("Bedroom Brightness", 0, 100, st.session_state.devices['bedroom_light']['brightness'])
            st.session_state.devices['bedroom_light']['brightness'] = brightness

elif page == "Climate":
    st.header("🌡️ Climate Control")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Air Conditioning")
        ac_status = st.toggle("AC Power", st.session_state.devices['ac']['status'])
        st.session_state.devices['ac']['status'] = ac_status
        
        if ac_status:
            temp = st.slider("Temperature", 16, 30, st.session_state.devices['ac']['temperature'])
            st.session_state.devices['ac']['temperature'] = temp
        
        st.subheader("Living Room Fan")
        fan_status = st.toggle("Living Room Fan", st.session_state.devices['living_room_fan']['status'])
        st.session_state.devices['living_room_fan']['status'] = fan_status
        
        if fan_status:
            speed = st.select_slider("Speed", [1, 2, 3, 4, 5], st.session_state.devices['living_room_fan']['speed'])
            st.session_state.devices['living_room_fan']['speed'] = speed
    
    with col2:
        st.subheader("Bedroom Fan")
        bedroom_fan = st.toggle("Bedroom Fan", st.session_state.devices['bedroom_fan']['status'])
        st.session_state.devices['bedroom_fan']['status'] = bedroom_fan
        
        if bedroom_fan:
            speed = st.select_slider("Bedroom Fan Speed", [1, 2, 3, 4, 5], st.session_state.devices['bedroom_fan']['speed'])
            st.session_state.devices['bedroom_fan']['speed'] = speed

elif page == "Security":
    st.header("🔒 Security System")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Door Locks")
        front_door = st.toggle("Front Door Lock", st.session_state.devices['front_door']['locked'])
        st.session_state.devices['front_door']['locked'] = front_door
        
        back_door = st.toggle("Back Door Lock", st.session_state.devices['back_door']['locked'])
        st.session_state.devices['back_door']['locked'] = back_door
        
        if st.button("🚨 Emergency Unlock All"):
            st.session_state.devices['front_door']['locked'] = False
            st.session_state.devices['back_door']['locked'] = False
            st.warning("All doors unlocked!")
    
    with col2:
        st.subheader("Security Camera")
        camera_status = st.toggle("Camera Active", st.session_state.devices['security_camera']['status'])
        st.session_state.devices['security_camera']['status'] = camera_status
        
        if camera_status:
            recording = st.toggle("Recording", st.session_state.devices['security_camera']['recording'])
            st.session_state.devices['security_camera']['recording'] = recording
            
            if recording:
                st.success("🔴 Recording active")

elif page == "Energy":
    st.header("⚡ Advanced Energy Monitoring")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Current usage
        fig = go.Figure(data=[
            go.Bar(name='Energy Usage (W)', 
                   x=list(st.session_state.energy_data.keys()), 
                   y=list(st.session_state.energy_data.values()),
                   marker_color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
        ])
        fig.update_layout(title="Current Energy Consumption")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Cost calculator
        st.subheader("💰 Cost Calculator")
        rate = st.number_input("Electricity Rate (₹/kWh)", value=5.0, step=0.1)
        total_usage = sum(st.session_state.energy_data.values())
        daily_cost = (total_usage * 24 * rate) / 1000
        monthly_cost = daily_cost * 30
        
        st.metric("Daily Cost", f"₹{daily_cost:.2f}")
        st.metric("Monthly Cost", f"₹{monthly_cost:.2f}")
        st.metric("Total Power", f"{total_usage}W")
    
    # Historical data
    st.subheader("📈 Usage History")
    df = pd.DataFrame({
        'Date': st.session_state.energy_history['dates'],
        'Usage (W)': st.session_state.energy_history['usage']
    })
    st.line_chart(df.set_index('Date'))
    
    # Smart recommendations
    st.subheader("🤖 AI Recommendations")
    if total_usage > 200:
        st.warning("⚠️ High energy usage detected! Consider reducing AC usage.")
    elif total_usage < 100:
        st.success("✅ Great! Your energy usage is optimal.")
    else:
        st.info("💡 Good energy usage. Small optimizations possible.")
    
    # Energy saving tips
    with st.expander("💡 Energy Saving Tips"):
        st.write("• Use LED lights instead of regular bulbs")
        st.write("• Set AC to 24°C for optimal efficiency")
        st.write("• Turn off devices when not in use")
        st.write("• Use natural light during day time")

elif page == "Automation":
    st.header("🤖 Smart Automation")
    
    # Schedule management
    st.subheader("⏰ Device Scheduling")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Create New Schedule**")
        device = st.selectbox("Select Device", list(st.session_state.devices.keys()))
        action = st.selectbox("Action", ["Turn On", "Turn Off", "Set Brightness", "Set Temperature"])
        schedule_time = st.time_input("Time")
        
        if st.button("Add Schedule"):
            schedule = {
                'device': device,
                'action': action,
                'time': schedule_time.strftime('%H:%M'),
                'active': True
            }
            st.session_state.schedules.append(schedule)
            st.success("Schedule added!")
    
    with col2:
        st.write("**Active Schedules**")
        for i, schedule in enumerate(st.session_state.schedules):
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.write(f"{schedule['time']} - {schedule['action']} {schedule['device']}")
            with col_b:
                if st.button("Delete", key=f"del_{i}"):
                    st.session_state.schedules.pop(i)
                    st.rerun()
    
    # Smart scenes
    st.subheader("🎨 Smart Scenes")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🍽️ Dinner Scene"):
            st.session_state.devices['kitchen_light']['status'] = True
            st.session_state.devices['kitchen_light']['brightness'] = 70
            st.session_state.devices['living_room_light']['brightness'] = 40
            st.success("Dinner scene activated!")
    
    with col2:
        if st.button("📺 Movie Scene"):
            st.session_state.devices['living_room_light']['brightness'] = 10
            st.session_state.devices['bedroom_light']['status'] = False
            st.session_state.devices['ac']['temperature'] = 22
            st.success("Movie scene activated!")
    
    with col3:
        if st.button("📚 Study Scene"):
            st.session_state.devices['bedroom_light']['status'] = True
            st.session_state.devices['bedroom_light']['brightness'] = 90
            st.session_state.devices['bedroom_fan']['status'] = True
            st.success("Study scene activated!")

elif page == "Weather":
    st.header("🌦️ Weather Integration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Current Weather")
        st.metric("Temperature", f"{st.session_state.weather['temperature']}°C")
        st.metric("Humidity", f"{st.session_state.weather['humidity']}%")
        st.metric("Condition", st.session_state.weather['condition'])
        
        # Weather-based suggestions
        if st.session_state.weather['temperature'] > 30:
            st.warning("🌡️ It's hot outside! Consider turning on AC.")
            if st.button("Auto Cool"):
                st.session_state.devices['ac']['status'] = True
                st.session_state.devices['ac']['temperature'] = 22
                st.success("AC turned on automatically!")
        
        elif st.session_state.weather['temperature'] < 20:
            st.info("❄️ It's cool outside! You can turn off AC.")
            if st.button("Turn Off AC"):
                st.session_state.devices['ac']['status'] = False
                st.success("AC turned off!")
    
    with col2:
        st.subheader("Smart Weather Actions")
        
        # Simulate weather data update
        if st.button("Update Weather"):
            st.session_state.weather['temperature'] = random.randint(18, 35)
            st.session_state.weather['humidity'] = random.randint(40, 80)
            conditions = ['Sunny', 'Cloudy', 'Rainy', 'Windy']
            st.session_state.weather['condition'] = random.choice(conditions)
            st.success("Weather updated!")
        
        # Weather-based automation
        st.write("**Auto Actions**")
        auto_ac = st.checkbox("Auto AC based on temperature")
        auto_lights = st.checkbox("Auto lights based on weather")
        
        if auto_ac and st.session_state.weather['temperature'] > 28:
            st.session_state.devices['ac']['status'] = True
        
        if auto_lights and st.session_state.weather['condition'] == 'Cloudy':
            for light in ['living_room_light', 'kitchen_light']:
                st.session_state.devices[light]['status'] = True

elif page == "Settings":
    st.header("⚙️ System Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Device Management")
        
        # Add new device
        st.write("**Add New Device**")
        new_device = st.text_input("Device Name")
        device_type = st.selectbox("Device Type", ["Light", "Fan", "AC", "Security"])
        
        if st.button("Add Device") and new_device:
            if device_type == "Light":
                st.session_state.devices[new_device] = {'status': False, 'brightness': 50}
            elif device_type == "Fan":
                st.session_state.devices[new_device] = {'status': False, 'speed': 1}
            elif device_type == "AC":
                st.session_state.devices[new_device] = {'status': False, 'temperature': 24}
            else:
                st.session_state.devices[new_device] = {'status': False}
            st.success(f"{new_device} added!")
        
        # System info
        st.subheader("System Information")
        st.info(f"Total Devices: {len(st.session_state.devices)}")
        st.info(f"Active Schedules: {len(st.session_state.schedules)}")
        st.info(f"System Uptime: {datetime.now().strftime('%H:%M:%S')}")
    
    with col2:
        st.subheader("Backup & Reset")
        
        # Export settings
        if st.button("Export Settings"):
            settings = {
                'devices': st.session_state.devices,
                'schedules': st.session_state.schedules,
                'energy_data': st.session_state.energy_data
            }
            st.download_button(
                "Download Settings",
                json.dumps(settings, indent=2),
                "smart_home_settings.json",
                "application/json"
            )
        
        # Reset system
        if st.button("Reset All Settings", type="secondary"):
            if st.checkbox("I confirm reset"):
                for key in ['devices', 'schedules', 'energy_data', 'notifications']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.success("System reset complete!")
                st.rerun()
        
        # Notifications settings
        st.subheader("Notifications")
        enable_notifications = st.checkbox("Enable Notifications", value=True)
        
        if enable_notifications:
            # Add sample notification
            if st.button("Test Notification"):
                notification = {
                    'time': datetime.now().strftime('%H:%M'),
                    'message': 'Test notification sent successfully!'
                }
                st.session_state.notifications.append(notification)
                st.success("Test notification added!")

# Footer with real-time info
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"**🔄 Last Updated:** {datetime.now().strftime('%H:%M:%S')}")
with col2:
    st.markdown(f"**📊 Active Devices:** {sum(1 for d in st.session_state.devices.values() if d.get('status', False))}")
with col3:
    st.markdown(f"**⚡ Total Power:** {sum(st.session_state.energy_data.values())}W")

st.markdown("**🏠 Advanced Smart Home System** - Complete home automation solution!")