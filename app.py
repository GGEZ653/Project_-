"""
Back-End ค้นหาและเพิ่มข้อมูลสัตว์เลี้ยง (Flask + MySQL)
รัน:  python app.py   แล้วเปิด http://127.0.0.1:5000 
"""
import json
import logging
import math
import os
import uuid

import urllib.request

import pymysql
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, g
from werkzeug.security import generate_password_hash, check_password_hash

# ==================================================================
# หมวดที่ 1: ตั้งค่าระบบและไลบรารี (Setup & Config)
# ==================================================================
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
BOUNDARY_FILE = os.path.join(BASE_DIR, "static", "phitsanulok.geojson")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

EARTH_RADIUS_KM = 6371.0
MAX_RADIUS_KM = 50.0
PLK_BOUNDS = {"min_lat": 16.25, "max_lat": 17.80, "min_lon": 99.85, "max_lon": 101.15}
TYPES = ("dog", "cat")
GENDERS = ("male", "female", "unknown")
AGES = ("baby", "adult")
STATUSES = ("open", "closed", "suspended")
ALLOWED_IMAGE_EXT = {"jpg", "jpeg", "png", "webp", "gif"}
MAX_IMAGES_PER_PET = 5

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", 'my_super_secret_pet_key_2026') # คีย์สำหรับระบบ Login (Session)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024 * 1024  # จำกัดขนาดคำขอรวมไม่เกิน 64 MB
app.json.ensure_ascii = False

@app.after_request
def set_default_headers(response):
    """กำหนด Referrer-Policy มาตรฐานเพื่อให้แผนที่ OpenStreetMap ตรวจสอบ Origin ได้ถูกต้อง"""
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response

log = logging.getLogger("pet-system")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


# ==================================================================
# หมวดที่ 2: ฟังก์ชันเชื่อมต่อฐานข้อมูลและดึงข้อมูลพื้นฐาน (Database)
# ==================================================================
_sample_images_seeded = False

def _choose_sample_images(pet_type, pet_age, name_text, desc_text):
    """เลือกรูปภาพตัวอย่างให้สอดคล้องกับชนิด ช่วงวัย และสีขนในคำอธิบายของข้อมูลตัวอย่าง"""
    text = f"{name_text or ''} {desc_text or ''}"
    if pet_type == "cat":
        if any(k in text for k in ("ส้ม", "ทอง", "เหลือง", "ขมิ้น", "น้ำผึ้ง")):
            return "/static/uploads/sample_cat_orange_1.jpg,/static/uploads/sample_cat_orange_2.jpg"
        if any(k in text for k in ("ขาว", "กะทิ", "นมสด", "สำลี", "มะลิ", "มุก", "ดอกแก้ว")):
            return "/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg"
        if any(k in text for k in ("ดำ", "นิล", "เฉาก๊วย")):
            return "/static/uploads/sample_cat_black_1.jpg"
        return "/static/uploads/sample_cat_calico_1.jpg"
    if pet_age == "baby":
        return "/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg"
    return "/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg"

def _seed_missing_demo_images(conn):
    """ผูกไฟล์รูปภาพตัวอย่างใน static/uploads กับข้อมูลตัวอย่างเดิมที่ยังไม่มีรูป (ทำครั้งเดียวอัตโนมัติ ไม่กระทบประกาศของผู้ใช้จริง)"""
    global _sample_images_seeded
    if _sample_images_seeded:
        return
    _sample_images_seeded = True
    sample_check = os.path.join(UPLOAD_FOLDER, "sample_cat_orange_1.jpg")
    if not os.path.isfile(sample_check):
        return
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT pet_code, name, type, age, description FROM pets "
                "WHERE (image_url IS NULL OR TRIM(image_url) = '') "
                "AND (pet_code LIKE 'PET-S%%' OR pet_code LIKE 'PET-0%%')"
            )
            empty_rows = cursor.fetchall() or []
            if not empty_rows:
                return
            for row in empty_rows:
                urls = _choose_sample_images(
                    row.get("type"), row.get("age"), row.get("name"), row.get("description")
                )
                cursor.execute(
                    "UPDATE pets SET image_url = %s WHERE pet_code = %s AND (image_url IS NULL OR TRIM(image_url) = '')",
                    (urls, row["pet_code"]),
                )
        conn.commit()
        log.info("อัปเดตรูปภาพตัวอย่างให้ข้อมูลสาธิตจำนวน %d รายการเรียบร้อย", len(empty_rows))
    except Exception as err:
        try:
            conn.rollback()
        except Exception:
            pass
        log.warning("ข้ามการซิงก์รูปภาพตัวอย่างอัตโนมัติ: %s", err)

def get_db_connection():
    """เชื่อมต่อกับฐานข้อมูล MySQL (ค่าเริ่มต้นคือ XAMPP Localhost)"""
    conn = pymysql.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "pet_adoption"),
        charset="utf8mb4",
        connect_timeout=5,
        cursorclass=pymysql.cursors.DictCursor,
    )
    if not _sample_images_seeded:
        _seed_missing_demo_images(conn)
    return conn

def fetch_open_pets():
    """ดึงข้อมูลสัตว์เลี้ยงทั้งหมดที่สถานะเปิดอยู่ (status = 'open') จากฐานข้อมูล"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT pet_code, name, type, gender, age, latitude, longitude, location_name, "
                "description, conditions, contact_info, image_url, status, created_at "
                "FROM pets WHERE status = 'open'"
            )
            return cursor.fetchall()
    finally:
        conn.close()

def delete_image_files(image_url):
    """ลบไฟล์รูปภาพของประกาศออกจากโฟลเดอร์ uploads (ยกเว้นไฟล์รูปตัวอย่างกลาง sample_*)"""
    for url in (image_url or "").split(","):
        url = url.strip()
        if not url.startswith("/static/uploads/"):
            continue
        fname = os.path.basename(url)
        if fname.startswith("sample_"):
            continue
        path = os.path.join(UPLOAD_FOLDER, fname)
        try:
            if os.path.isfile(path):
                os.remove(path)
        except OSError:
            log.warning("ลบไฟล์รูปไม่ได้: %s", path)

def parse_contact(contact_info):
    """แยกข้อความช่องทางติดต่อเป็น (เบอร์โทร, Line, ช่องทางอื่นๆ)"""
    phone, line_id, others = "", "", []
    for part in (contact_info or "").split(" | "):
        part = part.strip()
        if not part:
            continue
        if part.startswith("โทร:"):
            phone = part[len("โทร:"):].strip()
        elif part.startswith("Line:"):
            line_id = part[len("Line:"):].strip()
        else:
            others.append(part)
    return phone, line_id, others

def build_contact(phone, line_id, others=()):
    """รวมช่องทางติดต่อเป็นข้อความเดียว โดยไม่ใส่ช่องที่ว่าง"""
    parts = []
    if phone: parts.append(f"โทร: {phone}")
    if line_id: parts.append(f"Line: {line_id}")
    parts.extend(others)
    return " | ".join(parts)

def is_admin():
    """ตรวจสิทธิผู้ดูแลจากฐานข้อมูลจริง (ไม่เชื่อค่าใน session อย่างเดียว เผื่อถูกถอดสิทธิระหว่างใช้งาน)"""
    if not session.get("username"):
        return False
    if "is_admin" not in g:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT role FROM users WHERE username = %s", (session["username"],))
                row = cursor.fetchone()
        finally:
            conn.close()
        g.is_admin = bool(row and row["role"] == "admin")
    return g.is_admin


# ==================================================================
# หมวดที่ 3: ระบบคำนวณแผนที่และขอบเขต (Map & Geo-Math)
# ==================================================================
def calculate_haversine(lat1, lon1, lat2, lon2):
    """คำนวณระยะทางระหว่างพิกัด 2 จุดบนโลก (เป็นกิโลเมตร)"""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    a = min(1.0, max(0.0, a))
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_KM * c

_boundary = {"loaded": False, "geometry": None, "polygons": None}

def _polygons_from_geom(geom):
    if not isinstance(geom, dict):
        return None
    if geom.get("type") == "Polygon":
        return [geom["coordinates"]]
    if geom.get("type") == "MultiPolygon":
        return geom["coordinates"]
    return None

def _max_lat_of_polygons(polygons):
    max_lat = -90.0
    for poly in (polygons or ()):
        if poly and poly[0]:
            for pt in poly[0]:
                if len(pt) >= 2 and pt[1] > max_lat:
                    max_lat = pt[1]
    return max_lat

def load_boundary():
    """โหลดข้อมูลเส้นขอบเขตจังหวัดพิษณุโลกจากไฟล์ GeoJSON (พร้อมซิงก์ขอบเขตจังหวัดจริงอัตโนมัติหากไฟล์เดิมเป็นข้อมูลจำลอง)"""
    if _boundary["loaded"]: return _boundary["geometry"]
    _boundary["loaded"] = True
    geom, polygons = None, None
    if os.path.exists(BOUNDARY_FILE):
        try:
            with open(BOUNDARY_FILE, encoding="utf-8") as f:
                data = json.load(f)
            geom = data.get("geometry", data) if data.get("type") == "Feature" else data
            polygons = _polygons_from_geom(geom)
        except (OSError, ValueError, KeyError):
            log.warning("อ่านไฟล์ขอบเขตไม่ได้ ใช้กรอบพิกัดสี่เหลี่ยมแทน")

    # หากยังไม่มีไฟล์ หรือไฟล์เดิมเป็นรูปหลายเหลี่ยมจำลอง (ละติจูดสูงสุดไม่ถึง อ.ชาติตระการ 17.50) ให้ดึงขอบเขตจังหวัดจริงมาบันทึกเก็บไว้ครั้งเดียว
    if not polygons or _max_lat_of_polygons(polygons) < 17.50:
        try:
            url = "https://nominatim.openstreetmap.org/search?state=Phitsanulok&country=Thailand&polygon_geojson=1&polygon_threshold=0.0006&format=json"
            req = urllib.request.Request(url, headers={"User-Agent": "PhitsanulokPetAdoptionAcademicApp/1.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                items = json.loads(resp.read().decode("utf-8"))
            if items and isinstance(items, list) and items[0].get("geojson"):
                fetched_geom = items[0]["geojson"]
                fetched_polys = _polygons_from_geom(fetched_geom)
                if fetched_polys and _max_lat_of_polygons(fetched_polys) >= 17.50:
                    geom, polygons = fetched_geom, fetched_polys
                    feature_obj = {
                        "type": "Feature",
                        "properties": {"name": "จังหวัดพิษณุโลก", "name_en": "Phitsanulok"},
                        "geometry": fetched_geom,
                    }
                    with open(BOUNDARY_FILE, "w", encoding="utf-8") as wf:
                        json.dump(feature_obj, wf, ensure_ascii=False)
                    log.info("อัปเดตไฟล์ขอบเขตจังหวัดพิษณุโลกจริงลง static/phitsanulok.geojson เรียบร้อย")
        except Exception as sync_err:
            log.warning("ซิงก์ขอบเขตจังหวัดจริงออนไลน์ไม่สำเร็จ ใช้ข้อมูลในเครื่องแทน: %s", sync_err)

    if geom and polygons:
        _boundary.update(geometry=geom, polygons=polygons)
    return _boundary["geometry"]

def _in_ring(lat, lon, ring):
    """อัลกอริทึมตรวจสอบว่าจุด (Point) อยู่ในรูปหลายเหลี่ยม (Polygon) หรือไม่"""
    inside, j = False, len(ring) - 1
    for i in range(len(ring)):
        xi, yi, xj, yj = ring[i][0], ring[i][1], ring[j][0], ring[j][1]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside

def is_in_phitsanulok(lat, lon):
    """ตรวจสอบว่าพิกัดที่ส่งมาอยู่ในจังหวัดพิษณุโลกหรือไม่"""
    load_boundary()
    polygons = _boundary["polygons"]
    if polygons:
        return any(
            _in_ring(lat, lon, poly[0]) and not any(_in_ring(lat, lon, hole) for hole in poly[1:])
            for poly in polygons
        )
    return (PLK_BOUNDS["min_lat"] <= lat <= PLK_BOUNDS["max_lat"]
            and PLK_BOUNDS["min_lon"] <= lon <= PLK_BOUNDS["max_lon"])


# ==================================================================
# หมวดที่ 4: หน้าเว็บทั่วไปและการค้นหาสัตว์เลี้ยง (Public & Search API)
# ==================================================================
@app.route("/")
@app.route('/index.html')
def home():
    """แสดงหน้าหลัก (แผนที่ค้นหา)"""
    return render_template("index.html")

@app.route("/api/boundary")
def boundary():
    """API ส่งพิกัดขอบเขตจังหวัดไปให้แผนที่หน้าบ้าน"""
    geometry = load_boundary()
    if geometry is None: return jsonify({"status": "not_available"})
    return jsonify({"status": "success", "geometry": geometry})

@app.route("/api/search-pets", methods=["POST"])
def search_pets():
    """API รับพิกัดและเงื่อนไขจากหน้าบ้าน เพื่อคำนวณหาและส่งสัตว์เลี้ยงในรัศมีกลับไป"""
    data = request.get_json(silent=True) or {}
    try:
        lat, lon = float(data.get("latitude")), float(data.get("longitude"))
        radius = float(data.get("radius", 10))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "ข้อมูลพิกัดไม่ถูกต้อง"}), 400

    if not all(math.isfinite(v) for v in (lat, lon, radius)):
        return jsonify({"status": "error", "message": "ข้อมูลพิกัดไม่ถูกต้อง"}), 400
    if radius <= 0 or radius > MAX_RADIUS_KM:
        return jsonify({"status": "error", "message": f"รัศมีต้องมากกว่า 0 และไม่เกิน {MAX_RADIUS_KM:g} กิโลเมตร"}), 400

    if not is_in_phitsanulok(lat, lon):
        return jsonify({"status": "out_of_bounds", "message": "ตำแหน่งนี้อยู่นอกจังหวัดพิษณุโลก"}), 400

    pet_type, gender, age = data.get("type", "all"), data.get("gender", "all"), data.get("age", "all")
    if pet_type not in TYPES + ("all",) or gender not in GENDERS + ("all",) or age not in AGES + ("all",):
        return jsonify({"status": "error", "message": "ตัวเลือกการค้นหาไม่ถูกต้อง"}), 400
    results = []

    try:
        pets = fetch_open_pets()
        
        for pet in pets:
            raw_lat = pet.get("latitude")
            raw_lng = pet.get("longitude")
            if raw_lat is None or raw_lng is None: 
                continue
            
            pet_lat, pet_lng = float(raw_lat), float(raw_lng)
            
            if not is_in_phitsanulok(pet_lat, pet_lng): 
                continue
            
            dist = calculate_haversine(lat, lon, pet_lat, pet_lng)
            if dist <= radius:
                if pet_type != "all" and pet["type"] != pet_type: continue
                if gender != "all" and pet["gender"] != gender: continue
                if age != "all" and pet["age"] != age: continue
                
                item = dict(pet)
                item["distance"] = round(dist, 2)
                item["lat"], item["lng"] = pet_lat, pet_lng 
                
                # แปลง datetime เป็น string เพื่อให้ jsonify ทำงานได้
                if "created_at" in item and item["created_at"]:
                    item["created_at"] = item["created_at"].strftime("%Y-%m-%d %H:%M:%S")
                    
                results.append(item)
    except Exception as e:
        log.exception("เกิดข้อผิดพลาดในการค้นหาสัตว์เลี้ยง")
        return jsonify({"status": "error", "message": "ระบบขัดข้อง กรุณาลองใหม่อีกครั้ง"}), 500

    results.sort(key=lambda p: p["distance"]) # เรียงจากใกล้ไปไกล
    return jsonify({"status": "success", "count": len(results), "results": results})


# ==================================================================
# หมวดที่ 5: การลงประกาศสัตว์เลี้ยง (Add Pet)
# ==================================================================
@app.route('/add-pet.html')
def add_pet_page():
    """แสดงหน้าฟอร์มลงประกาศ"""
    return render_template('add-pet.html')

@app.route("/api/add-pet", methods=["POST"])
def add_pet():
    """API รับข้อมูลจากฟอร์มลงประกาศ (รองรับหลายตัวและหลายรูป) แล้วบันทึกลง SQL"""
    if not session.get('username'):
        return jsonify({"status": "error", "message": "กรุณาเข้าสู่ระบบก่อนลงประกาศ"}), 401

    saved_files = []
    try:
        owner = session['username']
        location_name = request.form.get('location_name', '').strip()[:150]
        description = request.form.get('description', '').strip()
        phone = request.form.get('phone', '').strip()[:20]
        line_id = request.form.get('line_id', '').strip()[:50]

        try:
            lat = float(request.form.get('latitude'))
            lon = float(request.form.get('longitude'))
            if not (math.isfinite(lat) and math.isfinite(lon)):
                raise ValueError
        except (TypeError, ValueError):
            return jsonify({"status": "error", "message": "พิกัดแผนที่ไม่ถูกต้อง"}), 400
        if not is_in_phitsanulok(lat, lon):
            return jsonify({"status": "error", "message": "พิกัดอยู่นอกจังหวัดพิษณุโลก"}), 400

        if not phone and not line_id:
            return jsonify({"status": "error", "message": "กรุณากรอกเบอร์โทรหรือ Line ID อย่างน้อย 1 ช่องทาง"}), 400
        contact_info = build_contact(phone, line_id)

        try:
            pets_data = json.loads(request.form.get('pets_data', '[]'))
        except ValueError:
            pets_data = None
        if not isinstance(pets_data, list) or not pets_data:
            return jsonify({"status": "error", "message": "กรุณากรอกข้อมูลสัตว์เลี้ยงอย่างน้อย 1 ตัว"}), 400

        # ตรวจข้อมูลทุกตัวให้ครบก่อน แล้วค่อยบันทึกไฟล์ (กันไฟล์ค้างเมื่อข้อมูลผิด)
        rows = []
        for index, pet in enumerate(pets_data):
            if not isinstance(pet, dict):
                return jsonify({"status": "error", "message": "ข้อมูลสัตว์เลี้ยงไม่ถูกต้อง"}), 400
            no = index + 1
            if pet.get('type') not in TYPES:
                return jsonify({"status": "error", "message": f"ตัวที่ {no}: กรุณาเลือกชนิดสัตว์"}), 400
            if pet.get('gender') not in GENDERS:
                return jsonify({"status": "error", "message": f"ตัวที่ {no}: กรุณาเลือกเพศ"}), 400
            if pet.get('age') not in AGES:
                return jsonify({"status": "error", "message": f"ตัวที่ {no}: กรุณาเลือกช่วงวัย"}), 400

            files = []
            for j in range(MAX_IMAGES_PER_PET):
                f = request.files.get(f'image_pet_{index}_{j}')
                if f and f.filename:
                    ext = f.filename.rsplit('.', 1)[-1].lower() if '.' in f.filename else ''
                    if ext not in ALLOWED_IMAGE_EXT:
                        return jsonify({"status": "error", "message": f"ตัวที่ {no}: รองรับเฉพาะไฟล์ JPG, PNG, WEBP, GIF"}), 400
                    files.append((f, ext))
            if not files:
                return jsonify({"status": "error", "message": f"ตัวที่ {no}: กรุณาอัปโหลดรูปอย่างน้อย 1 รูป"}), 400
            rows.append((str(pet.get('name', '')).strip()[:100], pet['type'], pet['gender'], pet['age'], files))

        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                for name, p_type, p_gender, p_age, files in rows:
                    image_urls = []
                    for f, ext in files:
                        filename = f"{uuid.uuid4().hex}.{ext}"
                        f.save(os.path.join(UPLOAD_FOLDER, filename))
                        saved_files.append(f"/static/uploads/{filename}")
                        image_urls.append(f"/static/uploads/{filename}")

                    pet_code = f"PET-{uuid.uuid4().hex[:6].upper()}"
                    sql = """
                        INSERT INTO pets 
                        (pet_code, owner_username, name, type, gender, age, latitude, longitude, location_name, description, contact_info, image_url, status)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'open')
                    """
                    cursor.execute(sql, (
                        pet_code, owner, name, p_type, p_gender, p_age,
                        lat, lon, location_name or None, description, contact_info, ",".join(image_urls)
                    ))
            conn.commit()
        except Exception as db_err:
            conn.rollback()
            raise db_err
        finally:
            conn.close()

        return jsonify({"status": "success", "message": "บันทึกประกาศสำเร็จ!"})
    except Exception as e:
        delete_image_files(",".join(saved_files))
        log.exception("เกิดข้อผิดพลาดในการบันทึกข้อมูล")
        return jsonify({"status": "error", "message": "ระบบขัดข้อง ไม่สามารถบันทึกได้"}), 500


# ==================================================================
# หมวดที่ 6: ระบบสมาชิก (Authentication)
# ==================================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    """ระบบเข้าสู่ระบบ เช็คสิทธิ และแยกทางไปยังหน้า User หรือ Admin"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                user = cursor.fetchone()
                stored = (user or {}).get('password') or ''
                if stored.startswith(('pbkdf2:', 'scrypt:')):
                    ok = check_password_hash(stored, password)
                else:
                    # รองรับบัญชีเก่าที่เก็บรหัสแบบข้อความธรรมดา แล้วแปลงเป็น hash ทันทีเมื่อเข้าสู่ระบบสำเร็จ
                    ok = bool(user) and stored == password
                    if ok:
                        cursor.execute("UPDATE users SET password = %s WHERE id = %s",
                                       (generate_password_hash(password), user['id']))
                        conn.commit()
                if not ok:
                    user = None
        finally:
            conn.close()
        
        if user:
            session['username'] = user['username']
            session['name'] = user['name']
            session['role'] = user['role']
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('home'))
        else:
            return render_template('login.html', error="ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง!")
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """ระบบสมัครสมาชิกใหม่"""
    if request.method == 'POST':
        name, username = request.form.get('name', '').strip(), request.form.get('username', '').strip()
        password, confirm_password = request.form.get('password', ''), request.form.get('confirm_password', '')
        
        if not name or not username or not password:
            return render_template('register.html', error="กรุณากรอกข้อมูลให้ครบถ้วน!")
        if len(username) > 50 or len(name) > 100:
            return render_template('register.html', error="ชื่อผู้ใช้ต้องไม่เกิน 50 ตัวอักษร และชื่อ-นามสกุลไม่เกิน 100 ตัวอักษร")
        if len(password) < 6:
            return render_template('register.html', error="รหัสผ่านต้องมีอย่างน้อย 6 ตัวอักษร")
        if password != confirm_password:
            return render_template('register.html', error="รหัสผ่านและยืนยันรหัสผ่านไม่ตรงกัน!")
            
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                if cursor.fetchone():
                    return render_template('register.html', error="ชื่อผู้ใช้หรืออีเมลนี้ถูกใช้งานแล้ว!")
                
                cursor.execute("INSERT INTO users (username, password, name, role) VALUES (%s, %s, %s, 'user')", 
                               (username, generate_password_hash(password), name))
            conn.commit()
            
            session['username'] = username
            session['name'] = name
            session['role'] = 'user'
            return redirect(url_for('my_posts'))
        except Exception:
            conn.rollback()
            return render_template('register.html', error="เกิดข้อผิดพลาด กรุณาลองใหม่อีกครั้ง")
        finally:
            conn.close()
            
    return render_template('register.html')

@app.route('/logout')
def logout():
    """ลบเซสชัน (ออกจากระบบ)"""
    session.clear() 
    return redirect(url_for('home'))


# ==================================================================
# หมวดที่ 7: ระบบจัดการประกาศส่วนตัว (User Dashboard & Edit)
# ==================================================================
@app.route('/my-posts.html')
def my_posts():
    """แสดงหน้ารายการประกาศของตัวเอง"""
    if 'username' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM pets WHERE owner_username = %s ORDER BY created_at DESC", (session['username'],))
            user_pets = cursor.fetchall()
    finally:
        conn.close()
        
    return render_template('my-posts.html', user_name=session['name'], pets=user_pets)

@app.route('/close-post/<pet_code>', methods=['POST'])
def close_post(pet_code):
    """ปิดประกาศ (เปลี่ยนสถานะเป็น closed เปลี่ยนใจไม่ได้)"""
    if 'username' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE pets SET status = 'closed' WHERE pet_code = %s AND owner_username = %s AND status = 'open'", 
                           (pet_code, session['username']))
        conn.commit()
    except Exception:
        conn.rollback()
    finally:
        conn.close()
    return redirect(url_for('my_posts'))

def _load_editable_pet(cursor, pet_code):
    """ดึงประกาศที่ผู้ใช้ปัจจุบันมีสิทธิแก้ไข: admin แก้ได้ทุกประกาศ, เจ้าของแก้ได้เฉพาะประกาศที่ยังเปิดอยู่"""
    if is_admin():
        cursor.execute("SELECT * FROM pets WHERE pet_code = %s", (pet_code,))
    else:
        cursor.execute("SELECT * FROM pets WHERE pet_code = %s AND owner_username = %s AND status = 'open'",
                       (pet_code, session['username']))
    return cursor.fetchone()

def _render_edit(pet, error=None):
    phone, line_id, _ = parse_contact(pet.get('contact_info'))
    back_url = url_for('admin_dashboard') if is_admin() else url_for('my_posts')
    return render_template('edit-pet.html', pet=pet, phone=phone, line_id=line_id,
                           back_url=back_url, error=error)

@app.route('/edit-post/<pet_code>', methods=['GET', 'POST'])
def edit_post(pet_code):
    """ระบบแสดงหน้าแก้ไข (GET) และบันทึกข้อมูลประกาศรวมถึงการจัดการรูปภาพ (POST)"""
    if not session.get('username'): return redirect(url_for('login'))

    saved_new_files = []
    removed_old_files = []
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            pet = _load_editable_pet(cursor, pet_code)
            if not pet:
                return "ไม่พบประกาศ หรือคุณไม่มีสิทธิแก้ไขประกาศนี้", 404

            if request.method == 'GET':
                return _render_edit(pet)

            # ---------- POST: ตรวจข้อมูลก่อนบันทึก ----------
            orig_images = [u.strip() for u in (pet.get('image_url') or '').split(',') if u.strip()]
            if 'kept_images' in request.form:
                req_kept = [u.strip() for u in request.form.get('kept_images', '').split(',') if u.strip()]
                kept_images = [u for u in req_kept if u in orig_images]
            else:
                kept_images = list(orig_images)

            form = {
                'name': request.form.get('pet_name', '').strip()[:100],
                'type': request.form.get('pet_type', ''),
                'gender': request.form.get('pet_gender', ''),
                'age': request.form.get('pet_age', ''),
                'location_name': request.form.get('location_name', '').strip()[:150],
                'description': request.form.get('description', '').strip(),
                'latitude': request.form.get('latitude', ''),
                'longitude': request.form.get('longitude', ''),
            }
            phone = request.form.get('phone', '').strip()[:20]
            line_id = request.form.get('line_id', '').strip()[:50]
            _, _, other_contacts = parse_contact(pet.get('contact_info'))
            contact_info = build_contact(phone, line_id, other_contacts)
            draft = dict(pet, **form, contact_info=contact_info, image_url=",".join(kept_images))

            if form['type'] not in TYPES or form['gender'] not in GENDERS or form['age'] not in AGES:
                return _render_edit(draft, "กรุณาเลือกชนิด เพศ และช่วงวัยให้ถูกต้อง")
            try:
                lat, lng = float(form['latitude']), float(form['longitude'])
                if not (math.isfinite(lat) and math.isfinite(lng)):
                    raise ValueError
            except (TypeError, ValueError):
                return _render_edit(draft, "พิกัดไม่ถูกต้อง")
            if not is_in_phitsanulok(lat, lng):
                return _render_edit(draft, "พิกัดอยู่นอกจังหวัดพิษณุโลก")
            if not contact_info:
                return _render_edit(draft, "กรุณากรอกเบอร์โทรหรือ Line ID อย่างน้อย 1 ช่องทาง")

            incoming_files = []
            for f in request.files.getlist('new_images'):
                if f and f.filename:
                    ext = f.filename.rsplit('.', 1)[-1].lower() if '.' in f.filename else ''
                    if ext not in ALLOWED_IMAGE_EXT:
                        return _render_edit(draft, "รองรับเฉพาะไฟล์รูปภาพ JPG, PNG, WEBP และ GIF เท่านั้น")
                    incoming_files.append((f, ext))

            total_images = len(kept_images) + len(incoming_files)
            if total_images > MAX_IMAGES_PER_PET:
                return _render_edit(draft, f"รูปภาพรวมทั้งหมดต้องไม่เกิน {MAX_IMAGES_PER_PET} รูป")
            if orig_images and total_images == 0:
                return _render_edit(draft, "กรุณาคงรูปภาพเดิมไว้หรืออัปโหลดรูปภาพใหม่อย่างน้อย 1 รูป")

            for f, ext in incoming_files:
                filename = f"{uuid.uuid4().hex}.{ext}"
                f.save(os.path.join(UPLOAD_FOLDER, filename))
                saved_new_files.append(f"/static/uploads/{filename}")

            final_image_url = ",".join(kept_images + saved_new_files)
            removed_old_files = [u for u in orig_images if u not in kept_images]

            cursor.execute("""
                UPDATE pets
                SET name=%s, type=%s, gender=%s, age=%s, location_name=%s, description=%s,
                    latitude=%s, longitude=%s, contact_info=%s, image_url=%s
                WHERE pet_code=%s
            """, (form['name'], form['type'], form['gender'], form['age'], form['location_name'] or None,
                  form['description'], lat, lng, contact_info, final_image_url, pet_code))
        conn.commit()
        if removed_old_files:
            delete_image_files(",".join(removed_old_files))
    except Exception:
        conn.rollback()
        if saved_new_files:
            delete_image_files(",".join(saved_new_files))
        log.exception("แก้ไขประกาศไม่สำเร็จ")
        return "ระบบขัดข้อง ไม่สามารถบันทึกข้อมูลได้ กรุณาลองใหม่อีกครั้ง", 500
    finally:
        conn.close()

    return redirect(url_for('admin_dashboard') if is_admin() else url_for('my_posts'))


# ==================================================================
# หมวดที่ 8: ระบบผู้ดูแลระบบ (Admin)
# ==================================================================
@app.route('/admin.html')
def admin_dashboard():
    """หน้าต่างสำหรับผู้ดูแลระบบ แสดงสถิติและลบประกาศได้ทั้งหมด"""
    if 'username' not in session: return redirect(url_for('login'))
        
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT role FROM users WHERE username = %s", (session['username'],))
            user = cursor.fetchone()
            if not user or user['role'] != 'admin':
                return "คุณไม่มีสิทธิเข้าถึงหน้านี้ (Admin Only)", 403
                
            cursor.execute("SELECT * FROM pets ORDER BY created_at DESC")
            all_pets = cursor.fetchall()
            
            # ใช้ LEFT JOIN เพื่อนับจำนวนประกาศจาก pets 
            cursor.execute("""
                SELECT u.id, u.username, u.name, u.role, u.created_at, 
                       COUNT(p.pet_code) as pet_count 
                FROM users u 
                LEFT JOIN pets p ON u.username = p.owner_username 
                GROUP BY u.id 
                ORDER BY u.created_at DESC
            """)
            all_users = cursor.fetchall()
    finally:
        conn.close()
        
    return render_template('admin.html', admin_name=session['name'], all_pets=all_pets, all_users=all_users)

@app.route('/admin/update-status/<pet_code>', methods=['POST'])
def admin_update_status(pet_code):
    """ฟังก์ชันสำหรับแอดมินใช้ระงับหรือเปิดประกาศ"""
    if not is_admin():
        return "คุณไม่มีสิทธิใช้งานส่วนนี้", 403
        
    status = request.form.get('status')
    if status not in STATUSES:
        return "สถานะไม่ถูกต้อง", 400
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE pets SET status = %s WHERE pet_code = %s", (status, pet_code))
        conn.commit()
    except Exception:
        conn.rollback()
    finally:
        conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete-pet/<pet_code>', methods=['POST'])
def admin_delete_pet(pet_code):
    """ฟังก์ชันสำหรับแอดมินใช้ลบประกาศทิ้งถาวร (รวมถึงไฟล์รูปภาพ)"""
    if not is_admin():
        return "คุณไม่มีสิทธิใช้งานส่วนนี้", 403
        
    conn = get_db_connection()
    image_url = None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT image_url FROM pets WHERE pet_code = %s", (pet_code,))
            row = cursor.fetchone()
            if row:
                image_url = row['image_url']
                cursor.execute("DELETE FROM pets WHERE pet_code = %s", (pet_code,))
        conn.commit()
    except Exception:
        conn.rollback()
        image_url = None
    finally:
        conn.close()
    delete_image_files(image_url)  # ลบไฟล์หลังจากลบในฐานข้อมูลสำเร็จแล้วเท่านั้น
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/toggle-role/<int:user_id>', methods=['POST'])
def admin_toggle_role(user_id):
    """ฟังก์ชันสำหรับแอดมินใช้สลับสิทธิ (Admin <-> User)"""
    if not is_admin():
        return "คุณไม่มีสิทธิใช้งานส่วนนี้", 403
        
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT username, role FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()
            if user and user['username'] != session['username']:  # ห้ามเปลี่ยนสิทธิของตัวเอง
                new_role = 'user' if user['role'] == 'admin' else 'admin'
                cursor.execute("UPDATE users SET role = %s WHERE id = %s", (new_role, user_id))
        conn.commit()
    except Exception:
        conn.rollback()
    finally:
        conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete-user/<int:user_id>', methods=['POST'])
def admin_delete_user(user_id):
    """ฟังก์ชันสำหรับแอดมินใช้ลบบัญชีผู้ใช้ (พร้อมลบประกาศและรูปภาพที่เกี่ยวข้อง)"""
    if not is_admin():
        return "คุณไม่มีสิทธิใช้งานส่วนนี้", 403
        
    conn = get_db_connection()
    images = []
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT username FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()
            if user and user['username'] != session['username']:  # ห้ามลบบัญชีตัวเอง
                cursor.execute("SELECT image_url FROM pets WHERE owner_username = %s", (user['username'],))
                images = [r['image_url'] for r in cursor.fetchall()]
                cursor.execute("DELETE FROM pets WHERE owner_username = %s", (user['username'],))
                cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        images = []
    finally:
        conn.close()
    for image_url in images:
        delete_image_files(image_url)
    return redirect(url_for('admin_dashboard'))


# ==================================================================
# หมวดที่ 9: จัดการ Error ทั่วไป
# ==================================================================
@app.errorhandler(404)
def not_found(_err):
    return "ไม่พบหน้าที่ต้องการ (404 Not Found)", 404

@app.errorhandler(405)
def method_not_allowed(_err):
    return "วิธีเรียกใช้ไม่ถูกต้อง (405 Method Not Allowed)", 405

@app.errorhandler(413)
def too_large(_err):
    return jsonify({"status": "error", "message": "ไฟล์รูปภาพรวมกันมีขนาดใหญ่เกินไป (เกิน 64 MB)"}), 413


# ==================================================================
# รันเซิร์ฟเวอร์
# ==================================================================
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=os.environ.get("FLASK_DEBUG") == "1")