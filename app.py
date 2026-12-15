import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime
import re

# ==========================================
# VELOGO - SMART RIDE BOOKING APPLICATION
# ==========================================

st.set_page_config(
    page_title="VeloGo - Smart Ride Booking",
    page_icon="🏍️",
    layout="wide"
)

# ==========================================
# 1. FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

DATA_DIR.mkdir(exist_ok=True)
ASSETS_DIR.mkdir(exist_ok=True)

CUSTOMERS_FILE = DATA_DIR / "customers.csv"
BOOKINGS_FILE = DATA_DIR / "bookings.csv"
PRICING_FILE = DATA_DIR / "pricing.csv"
COUPONS_FILE = DATA_DIR / "coupons.csv"
FEEDBACK_FILE = DATA_DIR / "feedback.csv"


# ==========================================
# 2. CREATE CSV FILES
# ==========================================

def create_csv(path, columns, rows=None):
    if not path.exists():
        pd.DataFrame(rows or [], columns=columns).to_csv(
            path, index=False
        )


create_csv(
    CUSTOMERS_FILE,
    ["Customer_ID", "Customer_Name", "Username",
     "Password", "Phone", "Email", "Registration_Date"],
    [
        ["C001", "Demo Customer", "admin", "admin123",
         "9000000001", "admin@example.com", "2026-12-15"],
        ["C002", "Priya", "priya123", "priya@123",
         "9000000002", "priya@example.com", "2026-12-15"],
        ["C003", "Anjali", "anjali21", "anjali@123",
         "9000000003", "anjali@example.com", "2026-12-15"]
    ]
)

create_csv(
    PRICING_FILE,
    ["Vehicle", "Base_Fare", "Per_KM_Rate", "Minimum_Fare"],
    [
        ["Bike", 20, 8, 30],
        ["Auto", 30, 12, 50],
        ["Cab", 50, 15, 80]
    ]
)

create_csv(
    COUPONS_FILE,
    ["Coupon_Code", "Discount_Percent", "Active"],
    [
        ["FIRST20", 20, True],
        ["VELO10", 10, True],
        ["SAVE15", 15, True]
    ]
)

create_csv(
    BOOKINGS_FILE,
    ["Booking_ID", "Username", "Source", "Destination",
     "Distance_KM", "Vehicle", "Base_Fare", "Discount",
     "Final_Fare", "Booking_Date", "Status"]
)

create_csv(
    FEEDBACK_FILE,
    ["Feedback_ID", "Booking_ID", "Username",
     "Rating", "Comments", "Submitted_At"]
)


# ==========================================
# 3. DATA CLEANING
# ==========================================

def clean_text(value):
    if pd.isna(value):
        return ""

    value = str(value).strip()
    value = re.sub(r"\s+", " ", value)

    return value


def load_data(path):
    try:
        return pd.read_csv(path).fillna("")
    except (FileNotFoundError, pd.errors.EmptyDataError):
        return pd.DataFrame()


def save_data(path, new_data):
    old_data = load_data(path)

    updated_data = pd.concat(
        [old_data, pd.DataFrame([new_data])],
        ignore_index=True
    )

    updated_data.to_csv(path, index=False)


# ==========================================
# 4. FARE CALCULATION
# ==========================================

def calculate_fare(distance, vehicle):

    pricing = load_data(PRICING_FILE)

    vehicle_data = pricing[
        pricing["Vehicle"].astype(str).str.lower()
        == vehicle.lower()
    ]

    if vehicle_data.empty:
        return 0

    rate = vehicle_data.iloc[0]

    fare = (
        float(rate["Base_Fare"])
        + distance * float(rate["Per_KM_Rate"])
    )

    return max(fare, float(rate["Minimum_Fare"]))


# ==========================================
# 5. COUPON SYSTEM
# ==========================================

def apply_coupon(fare, coupon_code):

    coupons = load_data(COUPONS_FILE)

    coupon_code = clean_text(coupon_code).upper()

    if not coupon_code:
        return fare, 0, "No coupon applied."

    valid_coupon = coupons[
        (coupons["Coupon_Code"].astype(str).str.upper()
         == coupon_code)
        &
        (coupons["Active"].astype(str).str.lower()
         .isin(["true", "1", "yes"]))
    ]

    if valid_coupon.empty:
        return fare, 0, "Invalid coupon code."

    discount_percentage = float(
        valid_coupon.iloc[0]["Discount_Percent"]
    )

    discount = fare * discount_percentage / 100

    final_fare = fare - discount

    return final_fare, discount, "Coupon applied successfully!"


# ==========================================
# 6. SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "customer_name" not in st.session_state:
    st.session_state.customer_name = ""


# ==========================================
# 7. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F4F6FA;
}

.main-title {
    background: linear-gradient(110deg, #111827, #26364D);
    color: #FACC15;
    padding: 25px;
    border-radius: 15px;
    text-align: center;
    font-size: 38px;
    font-weight: bold;
}

.subtitle {
    text-align: center;
    color: #555;
    font-size: 17px;
    margin-bottom: 25px;
}

.vehicle-card {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    text-align: center;
    box-shadow: 0px 2px 8px #dddddd;
}

div.stButton > button {
    background-color: #FACC15;
    color: #111827;
    border-radius: 8px;
    font-weight: bold;
    border: none;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 8. APPLICATION HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🏍️ VeloGo</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Ride Smart. Travel Easy. Choose Better Journeys.'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================
# 9. LOGIN AND REGISTRATION
# ==========================================

def login_page():

    login_tab, register_tab = st.tabs(
        ["🔐 Login", "📝 Register"]
    )

    with login_tab:

        st.subheader("Customer Login")

        st.info(
            "Demo Username: admin | Password: admin123"
        )

        with st.form("login_form"):

            username = st.text_input("Username")
            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if login_button:

                customers = load_data(CUSTOMERS_FILE)

                username = clean_text(username).lower()

                matched_user = customers[
                    (customers["Username"].astype(str).str.lower()
                     == username)
                    &
                    (customers["Password"].astype(str)
                     == password)
                ]

                if not matched_user.empty:

                    st.session_state.logged_in = True

                    st.session_state.username = (
                        matched_user.iloc[0]["Username"]
                    )

                    st.session_state.customer_name = (
                        matched_user.iloc[0]["Customer_Name"]
                    )

                    st.success("Login successful!")

                    st.rerun()

                else:

                    st.error("Invalid username or password.")

    with register_tab:

        st.subheader("Create Your Account")

        with st.form("register_form"):

            name = st.text_input("Full Name")

            new_username = st.text_input(
                "Create Username"
            )

            new_password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            phone = st.text_input("Phone Number")

            email = st.text_input("Email Address")

            register_button = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if register_button:

                customers = load_data(CUSTOMERS_FILE)

                new_username = clean_text(
                    new_username
                ).lower()

                existing_users = (
                    customers["Username"]
                    .astype(str).str.lower().tolist()
                )

                if not clean_text(name) or not new_username or not new_password:

                    st.error("Please fill all required fields.")

                elif new_password != confirm_password:

                    st.error("Passwords do not match.")

                elif len(new_password) < 6:

                    st.error("Password must contain at least 6 characters.")

                elif new_username in existing_users:

                    st.error("Username already exists.")

                else:

                    customer_id = f"C{len(customers) + 1:03d}"

                    save_data(
                        CUSTOMERS_FILE,
                        {
                            "Customer_ID": customer_id,
                            "Customer_Name": clean_text(name).title(),
                            "Username": new_username,
                            "Password": new_password,
                            "Phone": clean_text(phone),
                            "Email": clean_text(email).lower(),
                            "Registration_Date": datetime.now().strftime(
                                "%Y-%m-%d"
                            )
                        }
                    )

                    st.success(
                        "Account created! Please log in."
                    )


if not st.session_state.logged_in:

    login_page()

    st.stop()


# ==========================================
# 10. SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.title("🏍️ VeloGo")

    st.write(
        f"Welcome, {st.session_state.customer_name}!"
    )

    page = st.radio(
        "Navigation",
        [
            "Home Dashboard",
            "Book a Ride",
            "My Trips",
            "Travel Analytics",
            "Safety Assistant",
            "Feedback",
            "Account Information"
        ]
    )

    st.divider()

    if st.button("Logout", use_container_width=True):

        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.customer_name = ""

        st.rerun()


username = st.session_state.username

bookings = load_data(BOOKINGS_FILE)

my_bookings = bookings[
    bookings["Username"].astype(str) == username
]


# ==========================================
# 11. HOME DASHBOARD
# ==========================================

if page == "Home Dashboard":

    st.title("📊 My Travel Dashboard")

    total_rides = len(my_bookings)

    total_spent = (
        pd.to_numeric(
            my_bookings["Final_Fare"],
            errors="coerce"
        ).fillna(0).sum()
        if total_rides else 0
    )

    total_distance = (
        pd.to_numeric(
            my_bookings["Distance_KM"],
            errors="coerce"
        ).fillna(0).sum()
        if total_rides else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Rides", total_rides)

    col2.metric("Total Spending", f"₹{total_spent:.2f}")

    col3.metric("Distance Travelled", f"{total_distance:.1f} KM")

    st.divider()

    st.subheader("Welcome to VeloGo!")

    st.write(
        "Book affordable rides, compare vehicle prices, "
        "save money with coupons and manage your travel history."
    )

    st.subheader("Our Vehicles")

    v1, v2, v3 = st.columns(3)

    with v1:
        st.markdown(
            '<div class="vehicle-card">'
            '<h1>🏍️</h1><h3>Bike</h3>'
            '<p>Fast and affordable</p></div>',
            unsafe_allow_html=True
        )

    with v2:
        st.markdown(
            '<div class="vehicle-card">'
            '<h1>🛺</h1><h3>Auto</h3>'
            '<p>Comfortable city travel</p></div>',
            unsafe_allow_html=True
        )

    with v3:
        st.markdown(
            '<div class="vehicle-card">'
            '<h1>🚕</h1><h3>Cab</h3>'
            '<p>Comfortable journeys</p></div>',
            unsafe_allow_html=True
        )

    st.subheader("Recent Bookings")

    if not my_bookings.empty:

        st.dataframe(
            my_bookings.tail(5),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("You have not booked any rides yet.")


# ==========================================
# 12. BOOK A RIDE
# ==========================================

elif page == "Book a Ride":

    st.title("🚕 Book Your Ride")

    col1, col2 = st.columns(2)

    with col1:

        source = st.text_input(
            "📍 Pickup Location",
            placeholder="Enter pickup location"
        )

    with col2:

        destination = st.text_input(
            "🏁 Destination",
            placeholder="Enter destination"
        )

    col3, col4 = st.columns(2)

    with col3:

        distance = st.number_input(
            "Distance (KM)",
            min_value=0.5,
            max_value=500.0,
            value=5.0,
            step=0.5
        )

    with col4:

        coupon = st.text_input(
            "Coupon Code",
            placeholder="Example: FIRST20"
        )

    st.divider()

    st.subheader("Compare Vehicle Prices")

    pricing = load_data(PRICING_FILE)

    if pricing.empty:

        st.error("No pricing information available.")

        st.stop()

    fare_columns = st.columns(len(pricing))

    for index, row in pricing.iterrows():

        vehicle_name = row["Vehicle"]

        fare = calculate_fare(
            distance,
            vehicle_name
        )

        icon = {
            "Bike": "🏍️",
            "Auto": "🛺",
            "Cab": "🚕"
        }.get(vehicle_name, "🚘")

        with fare_columns[index]:

            st.markdown(
                f'<div class="vehicle-card">'
                f'<h1>{icon}</h1>'
                f'<h3>{vehicle_name}</h3>'
                f'<h2>₹{fare:.2f}</h2>'
                f'</div>',
                unsafe_allow_html=True
            )

    vehicle = st.selectbox(
        "Select Your Vehicle",
        pricing["Vehicle"].tolist()
    )

    base_fare = calculate_fare(
        distance,
        vehicle
    )

    final_fare, discount, message = apply_coupon(
        base_fare,
        coupon
    )

    st.info(message)

    f1, f2, f3 = st.columns(3)

    f1.metric(
        "Original Fare",
        f"₹{base_fare:.2f}"
    )

    f2.metric(
        "Discount",
        f"-₹{discount:.2f}"
    )

    f3.metric(
        "Final Fare",
        f"₹{final_fare:.2f}"
    )

    if st.button(
        "🚀 Book My Ride",
        type="primary",
        use_container_width=True
    ):

        source = clean_text(source)
        destination = clean_text(destination)

        if not source or not destination:

            st.error("Enter pickup and destination.")

        elif source.lower() == destination.lower():

            st.error(
                "Pickup and destination cannot be the same."
            )

        else:

            booking_id = "VG" + datetime.now().strftime(
                "%Y%m%d%H%M%S%f"
            )

            booking_data = {
                "Booking_ID": booking_id,
                "Username": username,
                "Source": source.title(),
                "Destination": destination.title(),
                "Distance_KM": distance,
                "Vehicle": vehicle,
                "Base_Fare": round(base_fare, 2),
                "Discount": round(discount, 2),
                "Final_Fare": round(final_fare, 2),
                "Booking_Date": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "Status": "Confirmed"
            }

            save_data(
                BOOKINGS_FILE,
                booking_data
            )

            st.success(
                "🎉 Your VeloGo ride has been booked successfully!"
            )

            st.write("### Booking Details")

            st.write("Booking ID:", booking_id)

            st.write("Customer:", st.session_state.customer_name)

            st.write(
                "Route:",
                f"{source.title()} → {destination.title()}"
            )

            st.write("Distance:", distance, "KM")

            st.write("Vehicle:", vehicle)

            st.write("Final Fare:", f"₹{final_fare:.2f}")

            st.balloons()


# ==========================================
# 13. MY TRIPS
# ==========================================

elif page == "My Trips":

    st.title("📋 My Booking History")

    bookings = load_data(BOOKINGS_FILE)

    my_bookings = bookings[
        bookings["Username"].astype(str) == username
    ]

    if not my_bookings.empty:

        st.dataframe(
            my_bookings.sort_values(
                "Booking_Date",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        csv_data = my_bookings.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download Booking History",
            csv_data,
            "VeloGo_Booking_History.csv",
            "text/csv"
        )

    else:

        st.info("No booking history available.")


# ==========================================
# 14. TRAVEL ANALYTICS
# ==========================================

elif page == "Travel Analytics":

    st.title("📈 Travel Analytics")

    if my_bookings.empty:

        st.info(
            "Book rides to view your travel analytics."
        )

    else:

        analytics = my_bookings.copy()

        analytics["Final_Fare"] = pd.to_numeric(
            analytics["Final_Fare"],
            errors="coerce"
        ).fillna(0)

        analytics["Distance_KM"] = pd.to_numeric(
            analytics["Distance_KM"],
            errors="coerce"
        ).fillna(0)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Spending",
            f"₹{analytics['Final_Fare'].sum():.2f}"
        )

        col2.metric(
            "Total Distance",
            f"{analytics['Distance_KM'].sum():.1f} KM"
        )

        col3.metric(
            "Average Fare",
            f"₹{analytics['Final_Fare'].mean():.2f}"
        )

        st.subheader("Vehicle Usage")

        st.bar_chart(
            analytics["Vehicle"].value_counts()
        )

        st.subheader("Ride Spending")

        st.bar_chart(
            analytics.set_index("Booking_ID")["Final_Fare"]
        )


# ==========================================
# 15. SAFETY ASSISTANT
# ==========================================

elif page == "Safety Assistant":

    st.title("🛡️ VeloGo Safety Assistant")

    st.warning(
        "This is a safety information feature, "
        "not a real emergency-response service."
    )

    st.subheader("Travel Safety Tips")

    st.markdown("""
    1. Verify your vehicle and driver details.
    2. Confirm your pickup and destination.
    3. Share your trip details with someone you trust.
    4. Keep your mobile phone charged.
    5. Avoid sharing personal information with strangers.
    6. Follow traffic and road safety rules.
    """)

    contact = st.text_input(
        "Emergency Contact Number"
    )

    if st.button("Save Emergency Contact"):

        if contact.strip():

            st.session_state.emergency_contact = (
                contact.strip()
            )

            st.success(
                "Emergency contact saved for this session."
            )

        else:

            st.error("Enter a valid contact number.")

    if st.session_state.get("emergency_contact"):

        st.write(
            "Saved Contact:",
            st.session_state.emergency_contact
        )


# ==========================================
# 16. FEEDBACK AND RATINGS
# ==========================================

elif page == "Feedback":

    st.title("⭐ Customer Feedback")

    if my_bookings.empty:

        st.info(
            "Book a ride before submitting feedback."
        )

    else:

        with st.form("feedback_form"):

            booking_id = st.selectbox(
                "Select Booking",
                my_bookings["Booking_ID"].tolist()
            )

            rating = st.slider(
                "Rate Your Experience",
                1,
                5,
                5
            )

            comments = st.text_area(
                "Your Comments"
            )

            submit = st.form_submit_button(
                "Submit Feedback"
            )

            if submit:

                feedback_id = "FB" + datetime.now().strftime(
                    "%Y%m%d%H%M%S%f"
                )

                save_data(
                    FEEDBACK_FILE,
                    {
                        "Feedback_ID": feedback_id,
                        "Booking_ID": booking_id,
                        "Username": username,
                        "Rating": rating,
                        "Comments": clean_text(comments),
                        "Submitted_At": datetime.now().strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                    }
                )

                st.success(
                    "Thank you for sharing your feedback!"
                )


# ==========================================
# 17. ACCOUNT INFORMATION
# ==========================================

elif page == "Account Information":

    st.title("👤 My Account")

    customers = load_data(CUSTOMERS_FILE)

    account = customers[
        customers["Username"].astype(str) == username
    ]

    if not account.empty:

        customer = account.iloc[0]

        st.write(
            "**Customer Name:**",
            customer["Customer_Name"]
        )

        st.write(
            "**Username:**",
            customer["Username"]
        )

        st.write(
            "**Phone:**",
            customer["Phone"]
        )

        st.write(
            "**Email:**",
            customer["Email"]
        )

    st.divider()

    st.subheader("Project Information")

    st.write("Project Name: VeloGo")

    st.write("Technology: Python and Streamlit")

    st.write("Data Processing: Pandas")

    st.write("Project Directory:", str(BASE_DIR))

    st.write("Customers File:", str(CUSTOMERS_FILE))

    st.write("Bookings File:", str(BOOKINGS_FILE))

    st.write("Pricing File:", str(PRICING_FILE))

    st.write("Coupons File:", str(COUPONS_FILE))

    st.write("Feedback File:", str(FEEDBACK_FILE))

    st.caption(
        "VeloGo is a student project prototype. "
        "It does not currently connect to real drivers, "
        "GPS, maps, payments or emergency services."
    )