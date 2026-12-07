import json
from sqlalchemy.orm import Session

from app.auth import hash_password
from app.models import Order, OrderItem, Product, Review, User


SEED_PRODUCTS = [
    {
        "sku": "BRK-HC-4501",
        "name": "Brembo Ceramic Front Brake Pad Set",
        "brand": "Brembo",
        "category": "Brakes",
        "car_make": "Honda",
        "car_model": "Civic",
        "year_range": "2016-2024",
        "price": 3499.00,
        "compare_at_price": 4299.00,
        "stock": 24,
        "short_desc": "Low-dust ceramic formulation engineered for quiet braking, consistent bite, and extended rotor life.",
        "specs": {
            "Position": "Front Axle",
            "Friction Material": "Ceramic Compound",
            "Chamfered & Slotted": "Yes",
            "Hardware Included": "Stainless Steel Clips",
            "Warranty": "24 Months / 40,000 km",
        },
        "image_url": "/static/images/parts/brake-pads.jpg",
        "is_featured": True,
        "is_new_arrival": False,
    },
    {
        "sku": "BRK-TC-4520",
        "name": "Bosch QuietCast Ventilated Brake Rotor (Pair)",
        "brand": "Bosch",
        "category": "Brakes",
        "car_make": "Toyota",
        "car_model": "Corolla",
        "year_range": "2018-2025",
        "price": 6850.00,
        "compare_at_price": 7999.00,
        "stock": 14,
        "short_desc": "Precision-balanced G3000 cast iron rotors with zinc-aluminum anti-corrosion coating.",
        "specs": {
            "Rotor Diameter": "282 mm",
            "Vented / Solid": "Ventilated",
            "Coating": "Geomet Anti-Rust",
            "Bolt Pattern": "5 x 114.3 mm",
            "Quantity": "2 Rotors (Left & Right)",
        },
        "image_url": "/static/images/parts/brake-rotor.jpg",
        "is_featured": True,
        "is_new_arrival": True,
    },
    {
        "sku": "BRK-FF-4588",
        "name": "PowerStop Heavy-Duty Carbon-Fiber Brake Kit",
        "brand": "PowerStop",
        "category": "Brakes",
        "car_make": "Ford",
        "car_model": "F-150",
        "year_range": "2015-2024",
        "price": 12499.00,
        "compare_at_price": 14999.00,
        "stock": 8,
        "short_desc": "Drilled and slotted rotors paired with carbon-fiber ceramic pads for towing and high-heat stability.",
        "specs": {
            "Position": "Front Axle",
            "Rotor Type": "Cross-Drilled & Slotted",
            "Pad Grade": "Z36 Truck & Tow",
            "Max Operating Temp": "650 C",
            "Kit Contents": "2 Rotors + 4 Pads + Hardware",
        },
        "image_url": "/static/images/parts/brake-kit.jpg",
        "is_featured": False,
        "is_new_arrival": True,
    },
    {
        "sku": "BAT-UN-7012",
        "name": "Optima YellowTop 12V AGM Deep-Cycle Battery",
        "brand": "Optima",
        "category": "Batteries",
        "car_make": "Universal",
        "car_model": "Group 35 / H6",
        "year_range": "2012-2025",
        "price": 14500.00,
        "compare_at_price": 16800.00,
        "stock": 11,
        "short_desc": "Spill-proof SpiralCell AGM battery delivering strong cold-cranking power and high vibration resistance.",
        "specs": {
            "Voltage": "12V",
            "Cold Cranking Amps (CCA)": "720 CCA",
            "Reserve Capacity": "110 Minutes",
            "Terminal Type": "SAE Top Post",
            "Warranty": "36 Months Free Replacement",
        },
        "image_url": "/static/images/parts/battery-agm.jpg",
        "is_featured": True,
        "is_new_arrival": False,
    },
    {
        "sku": "BAT-HY-7045",
        "name": "Exide Matrix Din55 Maintenance-Free Battery",
        "brand": "Exide",
        "category": "Batteries",
        "car_make": "Hyundai",
        "car_model": "Creta",
        "year_range": "2017-2025",
        "price": 6490.00,
        "compare_at_price": 7500.00,
        "stock": 18,
        "short_desc": "Factory-sealed calcium-calcium grid battery optimized for modern start-stop urban commuting.",
        "specs": {
            "Capacity": "55 Ah",
            "Voltage": "12V",
            "CCA": "510 CCA",
            "Dimensions": "242 x 175 x 190 mm",
            "Warranty": "30 Months",
        },
        "image_url": "/static/images/parts/battery-efb.jpg",
        "is_featured": False,
        "is_new_arrival": False,
    },
    {
        "sku": "TIR-MS-3102",
        "name": "Michelin Primacy 4 All-Season Touring Tire",
        "brand": "Michelin",
        "category": "Tires",
        "car_make": "Toyota",
        "car_model": "Corolla",
        "year_range": "2017-2025",
        "price": 8250.00,
        "compare_at_price": 9400.00,
        "stock": 20,
        "short_desc": "High-silica tread compound designed for short wet-braking distances and low cabin road noise.",
        "specs": {
            "Tire Size": "205/55R16",
            "Load / Speed Rating": "91V",
            "Treadwear Rating": "540 A A",
            "Season": "All-Season Touring",
            "Sidewall": "Blackwall",
        },
        "image_url": "/static/images/parts/tire-touring.jpg",
        "is_featured": True,
        "is_new_arrival": False,
    },
    {
        "sku": "TIR-HY-3144",
        "name": "Continental CrossContact LX25 SUV Tire",
        "brand": "Continental",
        "category": "Tires",
        "car_make": "Hyundai",
        "car_model": "Creta",
        "year_range": "2018-2025",
        "price": 9600.00,
        "compare_at_price": 10900.00,
        "stock": 12,
        "short_desc": "All-season crossover tire with EcoPlus technology for improved wet traction and fuel economy.",
        "specs": {
            "Tire Size": "215/60R17",
            "Load / Speed Rating": "96H",
            "Tread Depth": "10/32 in",
            "Warranty": "70,000 Miles",
            "Vehicle Class": "Compact SUV / Crossover",
        },
        "image_url": "/static/images/parts/tire-suv.jpg",
        "is_featured": False,
        "is_new_arrival": True,
    },
    {
        "sku": "ENG-HC-2201",
        "name": "NGK Laser Iridium Spark Plug Set (4-Pack)",
        "brand": "NGK",
        "category": "Engine",
        "car_make": "Honda",
        "car_model": "Civic",
        "year_range": "2016-2024",
        "price": 2890.00,
        "compare_at_price": 3490.00,
        "stock": 35,
        "short_desc": "OEM-spec laser-welded iridium center electrode for crisp cold starts and stable combustion.",
        "specs": {
            "Electrode Material": "Iridium / Platinum",
            "Pre-Gap": "0.8 mm (0.031 in)",
            "Thread Size": "12 mm",
            "Reach": "26.5 mm",
            "Pack Size": "4 Spark Plugs",
        },
        "image_url": "/static/images/parts/spark-plugs.jpg",
        "is_featured": True,
        "is_new_arrival": False,
    },
    {
        "sku": "ENG-FF-2280",
        "name": "Denso 160A High-Output Remanufactured Alternator",
        "brand": "Denso",
        "category": "Engine",
        "car_make": "Ford",
        "car_model": "F-150",
        "year_range": "2015-2023",
        "price": 15900.00,
        "compare_at_price": 18500.00,
        "stock": 4,
        "short_desc": "OEM-grade stator and voltage regulator tested under full thermal load for reliable charging.",
        "specs": {
            "Amperage": "160 Amps",
            "Voltage": "12V",
            "Pulley Type": "6-Groove Serpentine",
            "Rotation": "Clockwise",
            "Core Charge": "None",
        },
        "image_url": "/static/images/parts/alternator.jpg",
        "is_featured": False,
        "is_new_arrival": False,
    },
    {
        "sku": "ENG-MS-2295",
        "name": "Gates Timing Belt & Water Pump Service Kit",
        "brand": "Gates",
        "category": "Engine",
        "car_make": "Maruti",
        "car_model": "Swift",
        "year_range": "2015-2023",
        "price": 7450.00,
        "compare_at_price": 8900.00,
        "stock": 9,
        "short_desc": "Complete timing service package with PTFE-coated belt, tensioner bearing, and cast-impeller pump.",
        "specs": {
            "Belt Material": "HNBR / PTFE Reinforced",
            "Includes Water Pump": "Yes (With Gasket)",
            "Includes Tensioner": "Yes",
            "Service Interval": "90,000 km",
            "Grade": "OEM Equivalent",
        },
        "image_url": "/static/images/parts/timing-kit.jpg",
        "is_featured": False,
        "is_new_arrival": True,
    },
    {
        "sku": "LGT-HC-5501",
        "name": "Philips Ultinon Pro9000 LED Headlight Bulbs (H11)",
        "brand": "Philips",
        "category": "Lights",
        "car_make": "Honda",
        "car_model": "Civic",
        "year_range": "2016-2024",
        "price": 4999.00,
        "compare_at_price": 6200.00,
        "stock": 19,
        "short_desc": "5800K crisp white automotive LED beam with precision cutoff and integrated AirBoost cooling.",
        "specs": {
            "Bulb Fitment": "H11 / H8 / H16",
            "Color Temperature": "5800K Cool White",
            "Luminosity": "250% Brighter vs Halogen",
            "Lifespan": "5,000 Hours",
            "Pack Size": "2 Bulbs",
        },
        "image_url": "/static/images/parts/headlight-led.jpg",
        "is_featured": True,
        "is_new_arrival": True,
    },
    {
        "sku": "LGT-TC-5518",
        "name": "TYC Left & Right Fog Lamp Assembly Kit",
        "brand": "TYC",
        "category": "Lights",
        "car_make": "Toyota",
        "car_model": "Corolla",
        "year_range": "2019-2025",
        "price": 4250.00,
        "compare_at_price": 5100.00,
        "stock": 10,
        "short_desc": "SAE/DOT compliant polycarbonate lens fog light housings with wiring harness and dash switch.",
        "specs": {
            "Lens Material": "UV-Coated Polycarbonate",
            "Certifications": "DOT / SAE Certified",
            "Wiring Harness": "Included",
            "Position": "Front Bumper Lower",
            "Quantity": "Pair (Left + Right)",
        },
        "image_url": "/static/images/parts/fog-lamp.jpg",
        "is_featured": False,
        "is_new_arrival": False,
    },
    {
        "sku": "SUS-HY-6101",
        "name": "KYB Excel-G Twin-Tube Gas Shock Absorber",
        "brand": "KYB",
        "category": "Suspension",
        "car_make": "Hyundai",
        "car_model": "Creta",
        "year_range": "2016-2024",
        "price": 5490.00,
        "compare_at_price": 6500.00,
        "stock": 15,
        "short_desc": "Nitrogen gas-charged strut engineered to restore factory ride handling and lane-change stability.",
        "specs": {
            "Damping Type": "Twin-Tube Nitrogen Gas",
            "Piston Rod": "Triple-Chrome Plated",
            "Position": "Rear Axle",
            "Mounting Bushings": "Included",
            "Warranty": "24 Months",
        },
        "image_url": "/static/images/parts/shock-absorber.jpg",
        "is_featured": False,
        "is_new_arrival": False,
    },
    {
        "sku": "FLT-UN-1105",
        "name": "K&N High-Flow Synthetic Spin-On Oil Filter",
        "brand": "K&N",
        "category": "Filters",
        "car_make": "Universal",
        "car_model": "Multi-Fitment",
        "year_range": "2014-2025",
        "price": 1199.00,
        "compare_at_price": 1499.00,
        "stock": 48,
        "short_desc": "Pleated synthetic-blend media with 1-inch welded hex nut for fast wrench removal during oil changes.",
        "specs": {
            "Filter Media": "High-Flow Synthetic Blend",
            "Anti-Drainback Valve": "Silicone",
            "Bypass Valve": "Yes",
            "Wrench Nut": "1-Inch Heavy Duty Hex",
            "Oil Compatibility": "Conventional & Full Synthetic",
        },
        "image_url": "/static/images/parts/oil-filter.jpg",
        "is_featured": False,
        "is_new_arrival": False,
    },
    {
        "sku": "FLT-MS-1140",
        "name": "Mann-Filter Activated Carbon Cabin Air Filter",
        "brand": "Mann-Filter",
        "category": "Filters",
        "car_make": "Maruti",
        "car_model": "Swift",
        "year_range": "2016-2025",
        "price": 1450.00,
        "compare_at_price": 1850.00,
        "stock": 30,
        "short_desc": "Dual-layer particulate and activated charcoal filter blocking PM2.5 dust, pollen, and exhaust odors.",
        "specs": {
            "Filtration Rating": "99% PM2.5 Capture",
            "Layer Type": "Activated Charcoal",
            "Dimensions": "214 x 198 x 29 mm",
            "Install Time": "~5 Minutes (Glovebox)",
            "Replacement Interval": "15,000 km",
        },
        "image_url": "/static/images/parts/cabin-filter.jpg",
        "is_featured": False,
        "is_new_arrival": True,
    },
    {
        "sku": "TLS-UN-9001",
        "name": "Autel MaxiLink ML619 OBD-II & ABS Diagnostic Scanner",
        "brand": "Autel",
        "category": "Tools & Electronics",
        "car_make": "Universal",
        "car_model": "OBD-II (1996+)",
        "year_range": "1996-2025",
        "price": 7890.00,
        "compare_at_price": 9500.00,
        "stock": 13,
        "short_desc": "Full OBD-II engine, ABS, and SRS airbag code reader with live freeze-frame sensor graphing.",
        "specs": {
            "Supported Protocols": "CAN, ISO9141, KWP2000, J1850",
            "Display": "2.8-inch Color TFT LCD",
            "Special Functions": "ABS / SRS Code Read & Clear",
            "Live Data": "Real-Time PID Graphing",
            "Updates": "Lifetime Free USB Updates",
        },
        "image_url": "/static/images/parts/obd-scanner.jpg",
        "is_featured": True,
        "is_new_arrival": True,
    },
]


def seed_database(db: Session) -> None:
    """Seed initial demo users, automotive parts catalog, reviews, and sample order if empty."""
    admin = db.query(User).filter(User.email == "admin@apexautoparts.com").first()
    if not admin:
        admin = User(
            name="Operations Admin",
            email="admin@apexautoparts.com",
            password_hash=hash_password("Admin@123"),
            role="ADMIN",
        )
        db.add(admin)

    customer = db.query(User).filter(User.email == "customer@apexautoparts.com").first()
    if not customer:
        customer = User(
            name="Rohan Mehta",
            email="customer@apexautoparts.com",
            password_hash=hash_password("Customer@123"),
            role="CUSTOMER",
        )
        db.add(customer)

    db.flush()

    if db.query(Product).count() == 0:
        created_products = []
        for item in SEED_PRODUCTS:
            product = Product(
                sku=item["sku"],
                name=item["name"],
                brand=item["brand"],
                category=item["category"],
                car_make=item["car_make"],
                car_model=item["car_model"],
                year_range=item["year_range"],
                price=item["price"],
                compare_at_price=item["compare_at_price"],
                stock=item["stock"],
                short_desc=item["short_desc"],
                specs_json=json.dumps(item["specs"]),
                image_url=item["image_url"],
                is_featured=item["is_featured"],
                is_new_arrival=item["is_new_arrival"],
            )
            db.add(product)
            created_products.append(product)

        db.flush()

        # Seed realistic verified reviews on top products
        sample_reviews = [
            (created_products[0].id, 5, "Zero brake dust and quiet stops", "Installed on my 2020 Civic Touring in 45 minutes. Fitment was exact and pedal feel is smooth."),
            (created_products[1].id, 5, "Rust-free coating looks great", "No vibration at highway speeds after bedding in. Solid OEM replacement."),
            (created_products[3].id, 5, "Starts effortlessly in winter", "Cranks noticeably faster than the factory battery it replaced."),
            (created_products[7].id, 4, "Noticeably smoother idle", "Pre-gapped accurately out of the box. Fuel economy bumped slightly."),
            (created_products[15].id, 5, "Saved me a trip to the dealership", "Read an ABS wheel speed sensor code immediately and cleared it after replacing the sensor."),
        ]
        for prod_id, rating, title, comment in sample_reviews:
            db.add(
                Review(
                    product_id=prod_id,
                    user_id=customer.id,
                    rating=rating,
                    title=title,
                    comment=comment,
                )
            )

        # Seed one completed historical order for realistic customer & admin reporting
        sample_order = Order(
            order_number="ORD-2026-1001",
            tracking_number="TRK-APX-88412",
            user_id=customer.id,
            customer_name=customer.name,
            customer_email=customer.email,
            phone="+91 98201 44510",
            shipping_address="42 MG Road, Indiranagar, Bengaluru 560038",
            billing_address="42 MG Road, Indiranagar, Bengaluru 560038",
            payment_method="CARD",
            payment_ref="PAY-904812-CARD",
            subtotal=6389.00,
            shipping_cost=0.00,
            tax_amount=1150.02,
            total_amount=7539.02,
            status="DELIVERED",
        )
        db.add(sample_order)
        db.flush()

        db.add(
            OrderItem(
                order_id=sample_order.id,
                product_id=created_products[0].id,
                product_name=created_products[0].name,
                product_sku=created_products[0].sku,
                quantity=1,
                unit_price=created_products[0].price,
            )
        )
        db.add(
            OrderItem(
                order_id=sample_order.id,
                product_id=created_products[7].id,
                product_name=created_products[7].name,
                product_sku=created_products[7].sku,
                quantity=1,
                unit_price=created_products[7].price,
            )
        )

    else:
        # Update legacy placeholder thumbnails and USD seed prices to INR
        sku_map = {item["sku"]: item for item in SEED_PRODUCTS}
        for existing in db.query(Product).all():
            if existing.sku in sku_map:
                if existing.image_url.endswith(".svg"):
                    existing.image_url = sku_map[existing.sku]["image_url"]
                if existing.price < 500:
                    existing.price = sku_map[existing.sku]["price"]
                    existing.compare_at_price = sku_map[existing.sku]["compare_at_price"]
        sample = db.query(Order).filter(Order.order_number == "ORD-2026-1001").first()
        if sample and sample.total_amount < 500:
            sample.subtotal = 6389.00
            sample.shipping_cost = 0.00
            sample.tax_amount = 1150.02
            sample.total_amount = 7539.02
            for oi in sample.items:
                if oi.product_sku in sku_map:
                    oi.unit_price = sku_map[oi.product_sku]["price"]

    db.commit()
