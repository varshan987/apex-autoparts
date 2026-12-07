Weekly Progress Report
Name: [varshan R]
Domain: Full Stack Web Development (Python)
Date of submission: 2026-12-07
Week Ending: 01

I. Overview:
This week, the primary focus was on understanding USC_TIA internship guidelines and building the full-stack Python project "Apex AutoParts" — an automotive parts e-commerce web application. Additionally, efforts were made to leverage official documentation and testing practices for clean architecture, security, and UI polish.

II. Achievements:
1. USC_TIA Familiarization:
   - Explored USC_TIA project deliverables and documentation to align the scope, database design, and reporting structure.
   - Successfully completed project setup, database initialization, and core functional milestones on schedule.
2. Python Project Contributions:
   Name of the project: Apex AutoParts (E-Commerce Website for Automotive Parts)
   - Contributed full-stack code to Apex AutoParts with a focus on vehicle Make/Model/Category fitment filtering, product detail & specification pages, customer reviews, persistent database-backed shopping cart, INR (₹) pricing & 18% GST checkout workflow, order tracking receipts, and a role-protected Admin Operations Console.
   - Structured modular FastAPI routers, SQLAlchemy ORM models, and automated integration tests (`tests/test_app.py`) for reliable end-to-end execution.
3. Learning Python:
   - Acquired proficiency in essential Python libraries, such as FastAPI, SQLAlchemy 2.0, Pydantic v2, Jinja2, bcrypt, itsdangerous, Uvicorn, and Pillow.
   - Applied Python skills to real-world e-commerce problems within the USC_TIA context, including transactional stock validation during checkout and role-based access control (`CUSTOMER` vs. `ADMIN`).

III. Challenges:
1. USC_TIA Integration:
   - Encountered challenges while mapping all real-world automotive e-commerce requirements (fitment filtering, persistent cart, atomic checkout, and admin inventory management) into a clean, maintainable project structure.
   - Resolved file-handle cleanup and database seeding/migration behavior on Windows SQLite during automated testing and local runs.
2. Python Project Complexity:
   - Faced complexity in designing atomic stock deduction during checkout, preventing double-submission/overselling, and structuring immutable `OrderItem` snapshots alongside mutable `Product` records.
   - Addressed currency localization across backend calculations and frontend templates (converting catalog pricing, shipping thresholds, and GST to INR), as well as sourcing and formatting uniform 640×480 automotive part photography locally.

IV. Learning Resources:
1. USC_TIA Documentation:
   - Utilized USC_TIA project scope guidelines and deliverables checklists for reference and milestone tracking.
   - Reviewed architecture and ER modeling references to structure the system design and project report.
2. Python Learning Resources:
   - Engaged with official FastAPI, SQLAlchemy 2.0, and Pydantic documentation to strengthen backend API and ORM skills.
   - Practiced automated API/UI integration testing using FastAPI `TestClient` and Python's `unittest` framework.

V. Next Week's Goals:
1. USC_TIA Enhancement:
   - Finalize GitHub repository upload, review all project report sections, and incorporate any mentor feedback.
   - Explore deployment options (such as PostgreSQL migration and cloud hosting) for live production readiness.
2. Python Project Development:
   - Extend Apex AutoParts with email order confirmations, pagination for larger catalogs, and enhanced sales analytics charts in the Admin Console.
   - Seek feedback from mentors and peers for continuous code quality and UX improvements.

VI. Additional Comments:
Overall progress for Week 01 was strong: Apex AutoParts progressed from initial schema design to a complete, tested full-stack application with 16 seeded automotive SKUs, real part photography, INR pricing, role-based authentication, and full documentation (`README.md` and `REPORT.md`).
