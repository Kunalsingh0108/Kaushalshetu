"""
KaushalSetu Synthetic Data Generator
Generates realistic synthetic dataset for hackathon demonstration.
Clearly labelled as DEMO DATA.
"""
import random
import json
import sys
import os
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.database.connection import SessionLocal, engine
from app.database.base import Base
from app.core.config import settings
from app.core.security import get_password_hash
from app.core.permissions import UserRole
from app.models.feedback_request import FeedbackRequest, EmployerFeedbackV2, EmployerFeedbackSkill, CourseRating, Notification
from app.models import (
    User, District, Organisation, Trainee, Programme, ProgrammeDistrict,
    Attendance, Assessment, Certification,
    Employment, EmploymentFollowup, EmployerFeedback,
    Skill, SkillAlias, ProgrammeSkill, Job, JobSkill,
    LabourMarketDemand, SkillGapAnalysis, Alert, Recommendation,
)

random.seed(42)

# ===================== CONFIGURATION =====================

MAHARASHTRA_DISTRICTS = [
    ("Pune", "MH-PUN"), ("Mumbai", "MH-MUM"), ("Nagpur", "MH-NGP"),
    ("Nashik", "MH-NSK"), ("Aurangabad", "MH-AUR"), ("Solapur", "MH-SOL"),
    ("Amravati", "MH-AMR"), ("Jalna", "MH-JLNA"), ("Kolhapur", "MH-KLH"),
    ("Satara", "MH-SAT"), ("Thane", "MH-THN"), ("Raigad", "MH-RAI"),
    ("Sangli", "MH-SGL"), ("Akola", "MH-AKL"), ("Chandrapur", "MH-CHP"),
]

PROGRAMMES = [
    ("Data Analytics", "IT", "Data analytics and visualization"),
    ("Web Development", "IT", "Full-stack web development"),
    ("Digital Marketing", "Services", "Online marketing and SEO"),
    ("Cloud Computing", "IT", "AWS, Azure, cloud infrastructure"),
    ("Healthcare Assistant", "Healthcare", "Patient care and medical records"),
    ("Electrical Technician", "Manufacturing", "Electrical systems and PLC"),
    ("Solar Technician", "Energy", "Solar panel installation and maintenance"),
    ("Automotive Technician", "Manufacturing", "Automotive repair and EV systems"),
    ("Retail Operations", "Retail", "POS systems and inventory management"),
    ("Construction Technician", "Construction", "Building and safety protocols"),
    ("Cybersecurity", "IT", "Network security and threat detection"),
    ("Data Science", "IT", "Machine learning and statistical analysis"),
    ("Food Processing", "Manufacturing", "Food safety and processing"),
    ("Textile Technology", "Manufacturing", "Textile production and quality"),
    ("Agriculture Technology", "Agriculture", "Modern farming techniques"),
    ("Hospitality Management", "Services", "Hotel and restaurant management"),
    ("Logistics & Supply Chain", "Services", "Warehouse and supply management"),
    ("Renewable Energy", "Energy", "Wind and solar energy systems"),
    ("Beauty & Wellness", "Services", "Cosmetology and wellness"),
    ("Banking & Finance", "Finance", "Financial services and compliance"),
    ("Mechanical Technician", "Manufacturing", "CNC and precision machining"),
    ("IoT & Embedded Systems", "IT", "Internet of Things development"),
]

SKILLS_LIST = [
    ("Python Programming", "Programming"), ("JavaScript", "Programming"),
    ("React", "Web Development"), ("Node.js", "Web Development"),
    ("SQL", "Database"), ("Excel", "Productivity"),
    ("Power BI", "Analytics"), ("AWS", "Cloud"),
    ("Azure", "Cloud"), ("Docker", "DevOps"),
    ("Kubernetes", "DevOps"), ("Linux", "Operating Systems"),
    ("Machine Learning", "AI/ML"), ("Data Analysis", "Analytics"),
    ("Statistics", "Analytics"), ("SEO", "Marketing"),
    ("Google Ads", "Marketing"), ("Social Media Marketing", "Marketing"),
    ("Content Writing", "Marketing"), ("Patient Care", "Healthcare"),
    ("First Aid", "Healthcare"), ("Medical Records", "Healthcare"),
    ("PLC Programming", "Manufacturing"), ("Circuit Design", "Electronics"),
    ("Wiring", "Electrical"), ("Safety Protocols", "General"),
    ("CNC Machining", "Manufacturing"), ("AutoCAD", "Engineering"),
    ("Digital Marketing", "Marketing"), ("Communication Skills", "Soft Skills"),
    ("Problem Solving", "Soft Skills"), ("Team Leadership", "Soft Skills"),
    ("Customer Service", "Services"), ("Inventory Management", "Logistics"),
    ("Supply Chain", "Logistics"), ("Financial Analysis", "Finance"),
    ("Cybersecurity", "IT Security"), ("Network Security", "IT Security"),
    ("Penetration Testing", "IT Security"), ("Cloud Architecture", "Cloud"),
    ("UI/UX Design", "Design"), ("Mobile App Development", "Programming"),
    ("EV Systems", "Manufacturing"), ("IoT", "IT"),
    ("Embedded C", "Programming"), ("Java", "Programming"),
    ("Git", "DevOps"), ("Agile", "Management"),
    ("HTML/CSS", "Web Development"), ("TypeScript", "Programming"),
]

INDUSTRIES = [
    "IT Services", "Banking", "Healthcare", "Manufacturing", "Retail",
    "Energy", "Construction", "Hospitality", "Logistics", "Agriculture",
]

EMPLOYER_NAMES = [
    "TCS", "Infosys", "Wipro", "Tech Mahindra", "HCL Technologies",
    "Genpact", "EXL Service", "WNS", "Capgemini", "Cognizant",
    "Reliance Retail", "DMart", "Shoppers Stop", "Pantaloons",
    "Apollo Hospitals", "Max Healthcare", "Fortis", "Manipal Hospitals",
    "L&T", "Adani Power", "NTPC", "BHEL", "Tata Power Solar",
    "Amazon India", "Microsoft India", "Razorpay", "Freshworks",
    "Zomato", "Swiggy", "PhonePe", "Paytm", "Flipkart",
    "Tata Motors", "Maruti Suzuki", "M&M", "Hero MotoCorp",
    "DLF", "Oberoi Realty", "Godrej Properties",
    "Tata Consultancy Services", "Mindtree", "Mphasis", "Hexaware",
    "Bajaj Finance", "HDFC Bank", "ICICI Bank", "SBI Life",
    "Vodafone Idea", "Airtel", "Jio", "BSNL",
    "Sun Pharma", "Dr Reddy's", "Cipla", "Lupin",
    "ITC", "Godrej Consumer", "HUL", "Nestle India",
    "PepsiCo India", "Coca-Cola India", "Britannia", "Parle",
    "Tata Steel", "JSW Steel", "Jindal Steel", "SAIL",
    "Vedanta", "Hindalco", "NALCO", "Coal India",
    "IRCTC", "Indian Railways", "Air India", "IndiGo",
    "Ola", "Uber India", "Rivigo", "Delhivery",
    "Licious", "BigBasket", "Grofers", "Lenskart",
    "CRED", "Zerodha", "Groww", "PolicyBazaar",
    "BYJU'S", "Unacademy", "Vedantu", "Simplilearn",
    "Practo", "1mg", "PharmEasy", "MediBuddy",
    "Urban Company", "Housejoy", "NoBroker", "MagicBricks",
    "Titan Company", "Tanishq", "FabIndia", "Manyavar",
]

DEMO_TRAINEE_CODE = "C004821"
DEMO_TRAINEE_PROGRAMME = "Data Analytics"
DEMO_TRAINEE_DISTRICT = "Pune"


def generate_dates(enrollment_date=None):
    if enrollment_date is None:
        enrollment_date = date(2024, random.randint(1, 12), random.randint(1, 28))
    training_start = enrollment_date + timedelta(days=random.randint(3, 14))
    training_end = training_start + timedelta(weeks=random.randint(8, 16))
    completion_date = training_end + timedelta(days=random.randint(0, 7))
    cert_date = completion_date + timedelta(days=random.randint(3, 14))
    return enrollment_date, training_start, training_end, completion_date, cert_date


def generate_attendance(quality_factor):
    """quality_factor 0-1 affects attendance probability"""
    days = random.randint(60, 120)
    present = 0
    for _ in range(days):
        p = min(0.98, quality_factor * 0.3 + 0.5)
        if random.random() < p:
            present += 1
    return present, days


def generate_assessment(quality_factor):
    """Generate assessment scores correlated with quality"""
    base = quality_factor * 40 + random.gauss(40, 15)
    return max(20, min(99, round(base, 1)))


def create_data(reset: bool = False):
    db = SessionLocal()
    try:
        if reset:
            print("Dropping existing tables...")
            Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

        # Skip seeding if data already exists (safe for Render re-deploys and restarts)
        existing = db.query(District).first()
        if existing and not reset:
            print("Database already seeded, skipping.")
            return

        print("WARNING: SYNTHETIC DEMO DATA.")

        # ===================== DISTRICTS =====================
        print("📍 Creating districts...")
        districts = {}
        for name, code in MAHARASHTRA_DISTRICTS:
            d = District(name=name, state="Maharashtra", code=code)
            db.add(d)
            db.flush()
            districts[name] = d

        # ===================== ORGANISATIONS =====================
        print("🏢 Creating organisations...")
        providers = {}
        for pname, _, _ in PROGRAMMES:
            org = Organisation(name=f"{pname} Training Institute", org_type="PROVIDER")
            db.add(org)
            db.flush()
            providers[pname] = org

        employers = {}
        for ename in EMPLOYER_NAMES:
            org = Organisation(name=ename, org_type="EMPLOYER")
            db.add(org)
            db.flush()
            employers[ename] = org

        # ===================== SKILLS =====================
        print("🛠️  Creating skills...")
        skills = {}
        for sname, scat in SKILLS_LIST:
            s = Skill(name=sname, category=scat)
            db.add(s)
            db.flush()
            skills[sname] = s

        # Skill aliases
        alias_map = {
            "Python Programming": ["Python", "Python Dev"],
            "JavaScript": ["JS", "ECMAScript"],
            "React": ["ReactJS", "React.js"],
            "SQL": ["MySQL", "PostgreSQL", "Database"],
            "AWS": ["Amazon Web Services", "AWS Cloud"],
            "Azure": ["Microsoft Azure", "Azure Cloud"],
            "Machine Learning": ["ML", "AI/ML"],
            "Customer Service": ["Customer Support", "Client Service"],
            "Communication Skills": ["Communication", "Soft Skills"],
            "Problem Solving": ["Critical Thinking", "Analytical Skills"],
        }
        for skill_name, aliases in alias_map.items():
            if skill_name in skills:
                for alias in aliases:
                    a = SkillAlias(skill_id=skills[skill_name].id, alias=alias)
                    db.add(a)

        # ===================== PROGRAMMES =====================
        print("📚 Creating programmes...")
        programme_objs = {}
        for pname, psector, pdesc in PROGRAMMES:
            p = Programme(
                name=pname, description=pdesc, sector=psector,
                provider_id=providers[pname].id,
                duration_weeks=random.randint(10, 24),
            )
            db.add(p)
            db.flush()
            programme_objs[pname] = p

        # Programme-district links
        for pname, p in programme_objs.items():
            for district_name in random.sample(list(districts.keys()), random.randint(5, 12)):
                pd = ProgrammeDistrict(programme_id=p.id, district_id=districts[district_name].id)
                db.add(pd)

        # Programme skills
        programme_skill_map = {
            "Data Analytics": [("Python", 78), ("SQL", 90), ("Excel", 95), ("Power BI", 62), ("Statistics", 75)],
            "Web Development": [("JavaScript", 92), ("React", 85), ("Node.js", 80), ("SQL", 88), ("Git", 75)],
            "Digital Marketing": [("SEO", 70), ("Google Ads", 65), ("Social Media Marketing", 78), ("Content Writing", 72), ("Data Analysis", 55)],
            "Cloud Computing": [("AWS", 82), ("Azure", 75), ("Docker", 70), ("Linux", 85), ("Kubernetes", 60)],
            "Healthcare Assistant": [("Patient Care", 90), ("First Aid", 88), ("Medical Records", 82), ("Communication Skills", 75)],
            "Electrical Technician": [("Wiring", 90), ("Circuit Design", 72), ("PLC Programming", 18), ("Safety Protocols", 88)],
            "Solar Technician": [("Wiring", 85), ("Safety Protocols", 80), ("Circuit Design", 75)],
            "Automotive Technician": [("CNC Machining", 60), ("EV Systems", 20), ("Safety Protocols", 70)],
            "Retail Operations": [("Customer Service", 85), ("Inventory Management", 78), ("Excel", 80)],
            "Construction Technician": [("AutoCAD", 55), ("Safety Protocols", 80), ("CNC Machining", 40)],
            "Cybersecurity": [("Network Security", 75), ("Linux", 80), ("Python Programming", 65)],
            "Data Science": [("Python Programming", 88), ("Machine Learning", 82), ("SQL", 85), ("Statistics", 90)],
            "Banking & Finance": [("Financial Analysis", 85), ("Excel", 90), ("Communication Skills", 75)],
        }
        for pname, skills_list in programme_skill_map.items():
            if pname in programme_objs:
                for sname, coverage in skills_list:
                    if sname in skills:
                        ps = ProgrammeSkill(
                            programme_id=programme_objs[pname].id,
                            skill_id=skills[sname].id,
                            coverage_score=coverage,
                        )
                        db.add(ps)

        # ===================== JOBS =====================
        print("💼 Creating jobs...")
        jobs = []
        for i in range(100):
            j = Job(
                title=random.choice(["Analyst", "Developer", "Technician", "Manager", "Specialist", "Engineer", "Coordinator", "Officer"]),
                industry=random.choice(INDUSTRIES),
                description=f"Entry-level position requiring technical skills",
                salary_band=random.choice(["2-3 LPA", "3-5 LPA", "5-8 LPA", "8-12 LPA"]),
                location=random.choice(MAHARASHTRA_DISTRICTS)[0],
            )
            db.add(j)
            db.flush()
            jobs.append(j)

        # Job skills
        for j in jobs:
            n_skills = random.randint(3, 6)
            for s in random.sample(list(skills.values()), min(n_skills, len(skills))):
                js = JobSkill(job_id=j.id, skill_id=s.id, importance=random.uniform(40, 100))
                db.add(js)

        # ===================== LABOUR MARKET DEMAND =====================
        print("📊 Creating labour market demand data...")
        for district_name, d in districts.items():
            for s in random.sample(list(skills.values()), random.randint(10, 20)):
                level = random.choices(
                    ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                    weights=[15, 30, 35, 20]
                )[0]
                demand_score = {"LOW": random.uniform(10, 35), "MEDIUM": random.uniform(35, 60),
                               "HIGH": random.uniform(60, 85), "CRITICAL": random.uniform(85, 100)}[level]
                lmd = LabourMarketDemand(
                    district_id=d.id, industry=random.choice(INDUSTRIES),
                    skill_id=s.id, demand_score=round(demand_score, 1),
                    demand_level=level, time_period="Q1-2025",
                )
                db.add(lmd)

        db.commit()

        # ===================== USERS =====================
        print("👤 Creating demo users...")
        demo_users = [
            ("superadmin@kaushalsetu.demo", "Super Admin", UserRole.SUPER_ADMIN, None, None),
            ("state.admin@kaushalsetu.demo", "State Admin", UserRole.STATE_ADMIN, None, None),
            ("district.pune@kaushalsetu.demo", "District Admin Pune", UserRole.DISTRICT_ADMIN, districts["Pune"].id, None),
            ("trainer@kaushalsetu.demo", "Trainer Demo", UserRole.TRAINER, None, providers["Data Analytics"].id),
            ("employer@kaushalsetu.demo", "Employer Demo", UserRole.EMPLOYER, None, employers["TCS"].id),
        ]
        for email, name, role, did, oid in demo_users:
            u = User(
                email=email, full_name=name, role=role,
                hashed_password=get_password_hash("demo123"),
                district_id=did, organisation_id=oid,
            )
            db.add(u)
        db.commit()

        # ===================== TRAINEES =====================
        print("🎓 Creating 10,000 trainees...")
        programme_names = list(programme_objs.keys())
        district_names = list(districts.keys())

        trainees = []
        for i in range(10000):
            pname = random.choice(programme_names)
            dname = random.choice(district_names)
            p = programme_objs[pname]

            # Quality factor (affects all correlated metrics)
            quality = random.betavariate(2.5, 2.0)  # 0-1, skewed toward 0.5

            enrollment_date = date(2024, random.randint(1, 12), random.randint(1, 28))
            enrollment_date, training_start, training_end, completion_date, cert_date = generate_dates(enrollment_date)

            # Determine status based on quality
            if quality > 0.7 and random.random() < 0.85:
                status = "EMPLOYED"
            elif quality > 0.5 and random.random() < 0.7:
                status = "CERTIFIED"
            elif quality > 0.3 and random.random() < 0.5:
                status = "COMPLETED"
            else:
                status = "TRAINING" if quality < 0.4 else "TRAINING"

            # Demo trainee C004821
            if i == 0:
                tcode = DEMO_TRAINEE_CODE
                pname = DEMO_TRAINEE_PROGRAMME
                p = programme_objs[pname]
                dname = DEMO_TRAINEE_DISTRICT
                quality = 0.78
                status = "EMPLOYED"
                enrollment_date = date(2024, 1, 15)
                training_start = date(2024, 1, 22)
                training_end = date(2024, 4, 10)
                completion_date = date(2024, 4, 10)
                cert_date = date(2024, 4, 15)
            else:
                tcode = f"C{i+4822:06d}"

            t = Trainee(
                trainee_code=tcode,
                district_id=districts[dname].id,
                programme_id=p.id,
                provider_id=providers[pname].id,
                education_level=random.choice(["10th", "12th", "Diploma", "Graduate", "Post Graduate"]),
                age_group=random.choice(["18-22", "23-27", "28-32", "33-37", "38+"]),
                gender=random.choice(["Male", "Female", "Other"]),
                cohort=f"Cohort-{enrollment_date.strftime('%Y-Q%m')}",
                status=status,
                enrolled_date=enrollment_date,
                training_start_date=training_start,
                training_end_date=training_end,
                completion_date=completion_date if status in ["COMPLETED", "CERTIFIED", "EMPLOYED"] else None,
                certification_date=cert_date if status in ["CERTIFIED", "EMPLOYED"] else None,
            )
            db.add(t)
            db.flush()
            trainees.append((t, pname, dname, quality))

            # Progress every 1000
            if (i + 1) % 1000 == 0:
                print(f"  ✓ {i+1}/10,000 trainees created")

        db.commit()
        print(f"  ✓ 10,000 trainees created")

        # ===================== ATTENDANCE =====================
        print("📋 Creating attendance records...")
        for i, (t, pname, dname, quality) in enumerate(trainees):
            present, total = generate_attendance(quality)
            # Create a few attendance records per trainee (not all 120 days for performance)
            n_records = random.randint(5, 15)
            for _ in range(n_records):
                a = Attendance(
                    trainee_id=t.id,
                    date=t.training_start_date + timedelta(days=random.randint(0, 60)),
                    status="PRESENT" if random.random() < (present / total) else "ABSENT",
                )
                db.add(a)

            if (i + 1) % 2000 == 0:
                print(f"  ✓ {i+1}/10,000 attendance records")
        db.commit()

        # ===================== ASSESSMENTS =====================
        print("📝 Creating assessment records...")
        for i, (t, pname, dname, quality) in enumerate(trainees):
            n_assessments = random.randint(2, 5)
            for j in range(n_assessments):
                score = generate_assessment(quality)
                a = Assessment(
                    trainee_id=t.id,
                    assessment_name=f"Assessment {j+1}",
                    score=score,
                    max_score=100,
                    assessment_date=t.training_start_date + timedelta(weeks=random.randint(2, 12)),
                )
                db.add(a)

            if (i + 1) % 2000 == 0:
                print(f"  ✓ {i+1}/10,000 assessments")
        db.commit()

        # ===================== CERTIFICATIONS =====================
        print("🏆 Creating certifications...")
        for i, (t, pname, dname, quality) in enumerate(trainees):
            if t.status in ["CERTIFIED", "EMPLOYED"] and t.certification_date:
                c = Certification(
                    trainee_id=t.id,
                    certification_name=f"{pname} Professional Certificate",
                    issued_date=t.certification_date,
                    status="ISSUED",
                )
                db.add(c)

            if (i + 1) % 5000 == 0:
                print(f"  ✓ {i+1}/10,000 certifications")
        db.commit()

        # ===================== EMPLOYMENT =====================
        print("💼 Creating employment records...")
        employer_list = list(employers.values())
        employed_trainees = [(t, pname, dname, q) for t, pname, dname, q in trainees if t.status == "EMPLOYED"]

        for i, (t, pname, dname, quality) in enumerate(employed_trainees):
            joining = t.training_end_date + timedelta(days=random.randint(14, 90))
            employer = random.choice(employer_list)
            j = random.choice(jobs) if jobs else None

            emp = Employment(
                trainee_id=t.id,
                employer_id=employer.id,
                job_id=j.id if j else None,
                job_role=j.title if j else "Junior Analyst",
                joining_date=joining,
                employment_type=random.choice(["FULL_TIME", "FULL_TIME", "FULL_TIME", "CONTRACT"]),
                salary_band=random.choice(["2-3 LPA", "3-5 LPA", "5-8 LPA"]),
                location=t.district.name if t.district else dname,
                employment_status="ACTIVE",
                verification_status="VERIFIED",
            )
            db.add(emp)
            db.flush()

            # Demo trainee employment
            if t.trainee_code == DEMO_TRAINEE_CODE:
                emp.joining_date = date(2024, 5, 12)
                emp.job_role = "Junior Data Analyst"
                emp.salary_band = "3-5 LPA"

            # Time-to-job
            # Create followups
            followup_types = ["30DAY", "90DAY", "180DAY"]
            if quality > 0.6:
                followup_types.append("365DAY")

            for ft in followup_types:
                days = {"30DAY": 30, "90DAY": 90, "180DAY": 180, "365DAY": 365}[ft]
                fu_date = joining + timedelta(days=days)
                # Retention probability decreases with time, increases with quality
                retain_prob = quality * 0.4 + 0.4 - (days / 1000)
                retained = 1 if random.random() < retain_prob else 0
                fu = EmploymentFollowup(
                    trainee_id=t.id,
                    employment_id=emp.id,
                    followup_type=ft,
                    followup_date=fu_date,
                    is_retained=retained,
                    notes=f"Follow-up at {days} days",
                )
                db.add(fu)

            if (i + 1) % 1000 == 0:
                print(f"  ✓ {i+1}/{len(employed_trainees)} employment records")
        db.commit()

        # ===================== EMPLOYER FEEDBACK =====================
        print("💬 Creating employer feedback...")
        for i, (t, pname, dname, quality) in enumerate(employed_trainees):
            emp = db.query(Employment).filter(Employment.trainee_id == t.id).first()
            if emp:
                # Demo trainee feedback
                if t.trainee_code == DEMO_TRAINEE_CODE:
                    tech, comm, problem, work = 4.0, 3.0, 4.0, 4.0
                    skills_used = '["Python", "SQL", "Excel", "Power BI"]'
                    missing = '["Cloud Computing"]'
                    training_rel = 3.8
                else:
                    tech = round(min(5, max(1, quality * 4 + random.gauss(0.5, 0.5))), 1)
                    comm = round(min(5, max(1, quality * 3.5 + random.gauss(1, 0.6))), 1)
                    problem = round(min(5, max(1, quality * 3.8 + random.gauss(0.8, 0.5))), 1)
                    work = round(min(5, max(1, quality * 3.6 + random.gauss(0.9, 0.5))), 1)
                    training_rel = round(min(5, max(1, quality * 4.2 + random.gauss(0.5, 0.4))), 1)

                    p_skills = [ps.skill.name for ps in db.query(ProgrammeSkill).filter(
                        ProgrammeSkill.programme_id == t.programme_id
                    ).all() if ps.skill]
                    used = random.sample(p_skills, min(len(p_skills), random.randint(2, 4)))
                    missing_list = [s.name for s in random.sample(list(skills.values()), random.randint(0, 3))]
                    skills_used = json.dumps(used)
                    missing = json.dumps(missing_list)

                fb = EmployerFeedback(
                    trainee_id=t.id,
                    employer_id=emp.employer_id,
                    employment_id=emp.id,
                    technical_skill_rating=tech,
                    communication_rating=comm,
                    problem_solving_rating=problem,
                    work_readiness_rating=work,
                    training_relevance=training_rel,
                    skills_used=skills_used,
                    missing_skills=missing,
                    comments=f"Employee performance feedback for {t.trainee_code}",
                )
                db.add(fb)

            if (i + 1) % 1000 == 0:
                print(f"  ✓ {i+1}/{len(employed_trainees)} feedback records")
        db.commit()

        # ===================== SKILL GAP ANALYSIS =====================
        print("🔍 Running skill gap analysis...")
        for pname, p in programme_objs.items():
            p_skills = db.query(ProgrammeSkill).filter(ProgrammeSkill.programme_id == p.id).all()
            for ps in p_skills:
                # Find labour market demand for this skill
                demands = db.query(LabourMarketDemand).filter(LabourMarketDemand.skill_id == ps.skill_id).all()
                avg_market_demand = sum(d.demand_score for d in demands) / len(demands) if demands else 50

                # Employer demand (from feedback)
                gap_score = max(0, avg_market_demand - (ps.coverage_score or 50))
                gap_level = "HIGH" if gap_score > 30 else "MEDIUM" if gap_score > 15 else "LOW"

                sga = SkillGapAnalysis(
                    skill_id=ps.skill_id,
                    programme_id=p.id,
                    training_coverage=ps.coverage_score,
                    job_demand=avg_market_demand * 0.9,
                    employer_demand=avg_market_demand * 0.85,
                    market_demand=avg_market_demand,
                    gap_score=round(gap_score, 1),
                    gap_level=gap_level,
                )
                db.add(sga)

        db.commit()
        print("  ✓ Skill gap analysis complete")

        # ===================== ALERTS =====================
        print("🔔 Generating alerts...")
        alert_data = [
            ("CRITICAL", "HIGH_SKILL_GAP", "Cloud Computing coverage critically low",
             "Training coverage of 42% against 87% market demand", "45%", "Skill Gap", "Cloud Computing"),
            ("CRITICAL", "LOW_RETENTION", "Construction Technician retention below benchmark",
             "6-month retention dropped to 50%", "50%", "6-Month Retention", "Construction Technician"),
            ("ATTENTION", "SHIFTING_DEMAND", "Digital Marketing industry demand shifting",
             "Google Ads demand increased 23% while coverage static", "+23%", "Demand Shift", "Digital Marketing"),
            ("ATTENTION", "HIGH_SKILL_GAP", "Automotive EV skills gap widening",
             "EV system training covers only 20% of requirements", "20%", "EV Coverage", "Automotive Technician"),
            ("MONITOR", "DECLINING_PERFORMANCE", "Web Development demand changing",
             "AI-assisted tools creating new requirements", "N/A", "Emerging Trend", "Web Development"),
            ("POSITIVE", "HIGH_PLACEMENT", "Cloud Computing exceeding targets",
             "Placement rate of 75% — best performing programme", "75%", "Placement Rate", "Cloud Computing"),
            ("MONITOR", "LOW_PLACEMENT", "Uttar Pradesh placement below national average",
             "Regional rate of 58% vs national 68.4%", "58%", "Placement Rate", None),
            ("CRITICAL", "HIGH_SKILL_GAP", "PLC Programming critical shortage",
             "Only 18% training coverage vs 76% industry demand", "58%", "Skill Gap", "Electrical Technician"),
            ("ATTENTION", "LOW_JOB_RELEVANCE", "Construction programme low relevance",
             "Job relevance score of 46% — lowest across all programmes", "46%", "Job Relevance", "Construction Technician"),
        ]

        for severity, atype, title, desc, metric, mlabel, pname in alert_data:
            pid = programme_objs[pname].id if pname and pname in programme_objs else None
            a = Alert(
                severity=severity, alert_type=atype, title=title,
                description=desc, programme_id=pid,
                metric_value=metric, metric_label=mlabel,
            )
            db.add(a)

        db.commit()
        print("  ✓ Alerts generated")

        # ===================== RECOMMENDATIONS =====================
        print("💡 Generating recommendations...")
        rec_data = [
            ("HIGH", "Increase Cloud Computing curriculum coverage",
             "Cloud Computing training coverage is 42% while market demand is 87%",
             "Current programme teaches AWS basics but lacks Docker, Kubernetes, and cloud architecture modules",
             "Consider adding dedicated cloud infrastructure modules covering Docker, Kubernetes, and multi-cloud architecture",
             "Could improve placement rates by 15-20%", "Cloud Computing"),
            ("HIGH", "Introduce PLC Programming for Electrical Technicians",
             "PLC and industrial automation skills have 42% mismatch",
             "Only 18% of Electrical Technician curriculum addresses PLC programming",
             "Add hands-on PLC programming and industrial automation labs to the curriculum",
             "Critical for meeting manufacturing sector demand", "Electrical Technician"),
            ("MEDIUM", "Investigate retention in Construction Technician programme",
             "6-month employment retention at 50%, below 65% benchmark",
             "Trainees leaving within 6 months suggests job relevance or skill mismatch",
             "Conduct employer feedback review and consider enhancing practical skills modules",
             "Could improve retention by 10-15%", "Construction Technician"),
            ("MEDIUM", "Expand Data Analytics programme capacity",
             "Strong placement rates (71%) with growing market demand",
             "Data Analytics shows consistent demand growth across Maharashtra",
             "Increase batch sizes by 30% and add advanced analytics modules",
             "Could place additional 500+ trainees per quarter", "Data Analytics"),
            ("LOW", "Add Cloud Computing coverage to Data Analytics",
             "Data Analytics graduates need cloud skills for modern roles",
             "Employer feedback indicates cloud data warehouse skills increasingly required",
             "Include AWS Redshift or Google BigQuery modules",
             "Improves job relevance for Data Analytics graduates", "Data Analytics"),
        ]

        for priority, title, problem, evidence, rec, impact, pname in rec_data:
            pid = programme_objs[pname].id if pname in programme_objs else None
            r = Recommendation(
                priority=priority, title=title, problem=problem,
                evidence=evidence, recommendation=rec, impact=impact,
                programme_id=pid,
            )
            db.add(r)

        db.commit()
        print("  ✓ Recommendations generated")


        # ===================== V2 FEEDBACK + FEEDBACK REQUESTS =====================
        print("Creating V2 feedback + feedback requests...")
        from datetime import datetime, timezone
        from app.models.feedback_request import FeedbackRequest as FR, EmployerFeedbackV2 as V2, EmployerFeedbackSkill as EFS, CourseRating as CR, Notification as Notif
        
        trainer_user = db.query(User).filter(User.role == "TRAINER").first()
        employer_user = db.query(User).filter(User.role == "EMPLOYER").first()
        
        if trainer_user and employer_user:
            emp_org_id = employer_user.organisation_id
            emp_trainees_q = db.query(Trainee, Employment).join(
                Employment, Employment.trainee_id == Trainee.id
            ).filter(Employment.employer_id == emp_org_id).limit(15).all()
            
            fb_count = 0
            for i_fb, (t_fb, emp_fb) in enumerate(emp_trainees_q):
                fb_type = ["INITIAL", "30_DAY", "90_DAY", "180_DAY"][i_fb % 4]
                st = "COMPLETED" if i_fb < 8 else "PENDING"
                fr_obj = FR(
                    trainee_id=t_fb.id, employer_id=emp_org_id,
                    trainer_id=trainer_user.id, feedback_type=fb_type,
                    status=st, due_date=date(2026, 9, 30),
                    completed_at=datetime.now(timezone.utc) if st == "COMPLETED" else None,
                )
                db.add(fr_obj)
                db.flush()
                
                if st == "COMPLETED":
                    fb_v2_obj = V2(
                        feedback_request_id=fr_obj.id, trainee_id=t_fb.id,
                        employer_id=emp_org_id, employment_id=emp_fb.id,
                        technical_rating=random.randint(3, 5),
                        communication_rating=random.randint(2, 5),
                        problem_solving_rating=random.randint(3, 5),
                        work_readiness_rating=random.randint(3, 5),
                        professionalism_rating=random.randint(3, 5),
                        adaptability_rating=random.randint(2, 5),
                        training_relevance_rating=random.randint(3, 5),
                        job_preparation_rating=random.randint(2, 5),
                        technical_relevance_rating=random.randint(3, 5),
                        industry_alignment_rating=random.randint(2, 5),
                        comments=f"Feedback for {t_fb.trainee_code}",
                    )
                    db.add(fb_v2_obj)
                    db.flush()
                    
                    p_skills_q = db.query(ProgrammeSkill).filter(ProgrammeSkill.programme_id == t_fb.programme_id).all()
                    for ps in (p_skills_q[:3] if p_skills_q else []):
                        if random.random() < 0.7:
                            db.add(EFS(feedback_id=fb_v2_obj.id, skill_id=ps.skill_id, skill_type="USED"))
                    for ps in (p_skills_q[2:5] if len(p_skills_q) > 2 else []):
                        if random.random() < 0.4:
                            db.add(EFS(feedback_id=fb_v2_obj.id, skill_id=ps.skill_id, skill_type="MISSING"))
                    
                    db.add(CR(
                        programme_id=t_fb.programme_id, employer_id=emp_org_id,
                        trainee_id=t_fb.id, feedback_request_id=fr_obj.id,
                        course_relevance=random.randint(3, 5),
                        job_preparation=random.randint(2, 5),
                        technical_relevance=random.randint(3, 5),
                        industry_alignment=random.randint(2, 5),
                        recommendation_score=random.randint(3, 5),
                    ))
                    
                    db.add(Notif(
                        user_id=trainer_user.id, type="FEEDBACK_COMPLETED",
                        title=f"Feedback Received - {fb_type}",
                        message=f"Employer feedback received for {t_fb.trainee_code}",
                        reference_id=fr_obj.id, reference_type="feedback_request",
                    ))
                    fb_count += 1
            
            pending_ct = db.query(FR).filter(FR.employer_id == emp_org_id, FR.status == "PENDING").count()
            if pending_ct:
                db.add(Notif(
                    user_id=employer_user.id, type="FEEDBACK_REQUEST",
                    title="New Feedback Requests",
                    message=f"You have {pending_ct} pending feedback request(s)",
                    reference_type="feedback_request",
                ))
            
            db.commit()
            print(f"  V2 feedback: {fb_count} records + requests created")

        print("\n✅ Seed data generation complete!")
        print(f"   📊 {db.query(Trainee).count()} trainees")
        print(f"   📚 {db.query(Programme).count()} programmes")
        print(f"   🛠️  {db.query(Skill).count()} skills")
        print(f"   💼 {db.query(Employment).count()} employment records")
        print(f"   💬 {db.query(EmployerFeedback).count()} feedback records")
        print(f"   🔔 {db.query(Alert).count()} alerts")
        print(f"   💡 {db.query(Recommendation).count()} recommendations")
        print(f"\n   Demo trainee: {DEMO_TRAINEE_CODE} (Pune, Data Analytics)")
        print(f"   Demo users: superadmin, state.admin, district.pune, trainer, employer")
        print(f"   Demo password: demo123")

    except Exception as e:
        print(f"\n[ERROR] Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Seed KaushalSetu demo data")
    parser.add_argument("--reset", action="store_true", help="Drop existing tables before seeding")
    args = parser.parse_args()
    create_data(reset=args.reset)
