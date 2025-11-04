#!/usr/bin/env python3
"""
Seed database with sample data for testing
"""
import sys
import os
from decimal import Decimal
from datetime import datetime, date, time, timedelta

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.models.school import School
from app.models.bus import Bus
from app.models.route import Route, RouteStop, RouteType
from app.models.student import Student
from app.models.branding import BrandingConfig
from app.models.subscription import Subscription, PlanType


def seed_database():
    db = SessionLocal()

    try:
        # ==============================
        # 1️⃣ Create Admin User
        # ==============================
        admin_user = User(
            email="admin@bustracker.com",
            hashed_password=get_password_hash("admin123"),
            first_name="Super",
            last_name="Admin",
            role=UserRole.ADMIN,
            phone_number="+1234567890"
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)

        # ==============================
        # 2️⃣ Create School
        # ==============================
        school = School(
            name="Greenwood Elementary",
            address="123 Education Street, Learning City, LC 12345",
            phone_number="+1987654321",
            email="info@greenwood.edu",
            website="https://greenwood.edu"
        )
        db.add(school)
        db.commit()
        db.refresh(school)

        # ==============================
        # 3️⃣ Create School Admin
        # ==============================
        school_admin = User(
            email="admin@greenwood.edu",
            hashed_password=get_password_hash("school123"),
            first_name="Jane",
            last_name="Principal",
            role=UserRole.SCHOOL_ADMIN,
            phone_number="+1555123456",
            school_id=school.id
        )
        db.add(school_admin)
        db.commit()
        db.refresh(school_admin)

        # ==============================
        # 4️⃣ Create Bus Attendant
        # ==============================
        attendant = User(
            email="attendant@greenwood.edu",
            hashed_password=get_password_hash("bus123"),
            first_name="Mike",
            last_name="Driver",
            role=UserRole.BUS_ATTENDANT,
            phone_number="+1555987654",
            school_id=school.id
        )
        db.add(attendant)
        db.commit()
        db.refresh(attendant)

        # ==============================
        # 5️⃣ Create Parent
        # ==============================
        parent = User(
            email="parent@example.com",
            hashed_password=get_password_hash("parent123"),
            first_name="Sarah",
            last_name="Johnson",
            role=UserRole.PARENT,
            phone_number="+1555456789",
            school_id=school.id
        )
        db.add(parent)
        db.commit()
        db.refresh(parent)

        # ==============================
        # 6️⃣ Create Buses
        # ==============================
        bus1 = Bus(
            bus_number="BUS001",
            license_plate="ABC123",
            capacity=50,
            model="Blue Bird",
            year=2020,
            school_id=school.id,
            attendant_id=attendant.id
        )
        db.add(bus1)

        bus2 = Bus(
            bus_number="BUS002",
            license_plate="XYZ789",
            capacity=45,
            model="Thomas Built",
            year=2019,
            school_id=school.id
        )
        db.add(bus2)
        db.commit()
        db.refresh(bus1)
        db.refresh(bus2)

        # ==============================
        # 7️⃣ Create Routes
        # ==============================
        morning_route = Route(
            name="Morning Route A",
            route_type=RouteType.MORNING,
            start_time=time(7, 0),
            end_time=time(8, 30),
            school_id=school.id,
            bus_id=bus1.id
        )
        db.add(morning_route)

        evening_route = Route(
            name="Evening Route A",
            route_type=RouteType.EVENING,
            start_time=time(15, 0),
            end_time=time(16, 30),
            school_id=school.id,
            bus_id=bus1.id
        )
        db.add(evening_route)
        db.commit()
        db.refresh(morning_route)
        db.refresh(evening_route)

        # ==============================
        # 8️⃣ Create Route Stops (fixed minutes issue)
        # ==============================
        stops_data = [
            {"name": "Main Street & Oak Ave", "lat": 40.7128, "lng": -74.0060, "order": 1},
            {"name": "Park Plaza", "lat": 40.7589, "lng": -73.9851, "order": 2},
            {"name": "Community Center", "lat": 40.7831, "lng": -73.9712, "order": 3},
            {"name": "Greenwood Elementary", "lat": 40.7614, "lng": -73.9776, "order": 4}
        ]

        morning_base_time = datetime.combine(date.today(), time(7, 15))
        evening_base_time = datetime.combine(date.today(), time(15, 15))

        for stop_data in stops_data:
            # Morning route stop
            est_time = (morning_base_time + timedelta(minutes=stop_data["order"] * 15)).time()
            morning_stop = RouteStop(
                name=stop_data["name"],
                latitude=stop_data["lat"],
                longitude=stop_data["lng"],
                stop_order=stop_data["order"],
                route_id=morning_route.id,
                estimated_time=est_time
            )
            db.add(morning_stop)

            # Evening route stop (reverse order)
            evening_order = len(stops_data) - stop_data["order"] + 1
            est_evening_time = (evening_base_time + timedelta(minutes=evening_order * 15)).time()
            evening_stop = RouteStop(
                name=stop_data["name"],
                latitude=stop_data["lat"],
                longitude=stop_data["lng"],
                stop_order=evening_order,
                route_id=evening_route.id,
                estimated_time=est_evening_time
            )
            db.add(evening_stop)

        # ==============================
        # 9️⃣ Create Students
        # ==============================
        student1 = Student(
            student_id="GW2023001",
            first_name="Emily",
            last_name="Johnson",
            date_of_birth=date(2015, 3, 15),
            grade="3rd Grade",
            emergency_contact="+1555999888",
            school_id=school.id,
            parent_id=parent.id,
            route_id=morning_route.id,
            qr_code="QR001EMILY"
        )
        db.add(student1)

        student2 = Student(
            student_id="GW2023002",
            first_name="Alex",
            last_name="Johnson",
            date_of_birth=date(2017, 8, 22),
            grade="1st Grade",
            emergency_contact="+1555999888",
            school_id=school.id,
            parent_id=parent.id,
            route_id=morning_route.id,
            qr_code="QR002ALEX"
        )
        db.add(student2)

        # ==============================
        # 🔟 Create Branding Config
        # ==============================
        branding = BrandingConfig(
            school_id=school.id,
            primary_color="#2563eb",
            secondary_color="#64748b",
            accent_color="#f59e0b",
            app_name="Greenwood Bus Tracker",
            enable_qr_attendance=True,
            enable_parent_notifications=True,
            enable_real_time_tracking=True
        )
        db.add(branding)

        # ==============================
        # 1️⃣1️⃣ Create Subscription
        # ==============================
        subscription = Subscription(
            school_id=school.id,
            plan_type=PlanType.PREMIUM,
            monthly_price=Decimal("199.99"),
            max_buses=10,
            max_students=500
        )
        db.add(subscription)

        db.commit()

        # ==============================
        # ✅ Success message
        # ==============================
        print("✅ Database seeded successfully!\n")
        print("Login Credentials:")
        print("==================")
        print("Admin: admin@bustracker.com / admin123")
        print("School Admin: admin@greenwood.edu / school123")
        print("Bus Attendant: attendant@greenwood.edu / bus123")
        print("Parent: parent@example.com / parent123")
        print("\nSchool ID:", school.id)
        print("Bus IDs:", [bus1.id, bus2.id])
        print("Route IDs:", [morning_route.id, evening_route.id])
        print("Student IDs:", [student1.id, student2.id])

    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
