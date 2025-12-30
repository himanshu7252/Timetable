from flask import Flask, render_template, request, jsonify, send_file
import csv
import io
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

app = Flask(__name__)

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
TIME_SLOTS = [
    ("10:00", "10:50", "I"),
    ("10:50", "11:40", "II"),
    ("11:40", "12:30", "III"),
    ("12:30", "13:20", "IV"),
    ("01:20", "02:20", "LUNCH"),
    ("02:20", "03:10", "V"),
    ("03:10", "04:00", "VI"),
    ("04:00", "04:50", "VII"),
    ("04:00", "04:50", "VIII"),
]
LAB_SLOTS = [
    ("10:00", "11:40", "LAB1"),  # 100 min lab slot
    ("11:40", "13:20", "LAB2"),  # 100 min lab slot
    ("02:20", "04:00", "LAB3"),  # 100 min lab slot
]

def time_to_minutes(t):
    if ":" in t:
        h, m = map(int, t.split(":"))
        return h * 60 + m
    return 0

def overlap(a_start, a_end, b_start, b_end):
    a_start_min = time_to_minutes(a_start)
    a_end_min = time_to_minutes(a_end)
    b_start_min = time_to_minutes(b_start)
    b_end_min = time_to_minutes(b_end)
    return not (a_end_min <= b_start_min or b_end_min <= a_start_min)

def get_period_index(slot_id):
    """Get numeric index of period for rest time calculation"""
    period_map = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}
    return period_map.get(slot_id, 0)

def has_adjacent_class(schedule, year, day, slot_id, teacher):
    """Check if teacher has class immediately before or after this slot"""
    current_idx = get_period_index(slot_id)
    if current_idx == 0:
        return False
    
    # Check previous and next periods
    period_ids = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
    
    for pid in period_ids:
        pid_idx = get_period_index(pid)
        # If adjacent period (difference of 1)
        if abs(pid_idx - current_idx) == 1:
            cls = schedule[year][day].get(pid)
            if cls and cls.get("teacher") == teacher:
                return True
    return False

def teacher_has_class_on_day(schedule, day, teacher):
    """Check if teacher already has any class on the given day across all years"""
    for year_data in schedule.values():
        if day in year_data:
            for slot_id, class_info in year_data[day].items():
                if class_info and class_info.get("teacher") == teacher:
                    return True
    return False

def count_classes_per_day(schedule, year, day):
    """Count theory and lab classes for a specific year on a specific day"""
    theory_count = 0
    lab_count = 0
    
    if year in schedule and day in schedule[year]:
        for slot_id, class_info in schedule[year][day].items():
            if class_info and class_info.get("type") == "theory":
                theory_count += 1
            elif class_info and class_info.get("type") == "lab":
                lab_count += 1
    
    return theory_count, lab_count

def get_daily_limits(year):
    """Get daily class limits for each year"""
    limits = {
        "1": {"theory": 3, "lab": 1},
        "2": {"theory": 3, "lab": 1},
        "3": {"theory": 3, "lab": 1},
        "4": {"theory": 1, "lab": 1}
    }
    return limits.get(str(year), {"theory": 3, "lab": 1})

def generate_schedule(year_courses):
    schedule = {}  # Structure: schedule[year][day][slot_id] - each year is isolated
    teacher_busy = {day: [] for day in DAYS}

    # Process each year independently - labs for year 1 go only to schedule[1], etc.
    for year, courses in year_courses.items():
        schedule[year] = {day: {} for day in DAYS}
        
        # Separate theory and lab courses FOR THIS YEAR ONLY
        theory_courses = [c for c in courses if c["type"] == "theory"]
        lab_courses = [c for c in courses if c["type"] == "lab"]
        
        # Sort by credits (higher first for better slot allocation)
        theory_courses = sorted(theory_courses, key=lambda c: c["credits"], reverse=True)
        lab_courses = sorted(lab_courses, key=lambda c: c["credits"], reverse=True)
        
        # Schedule theory courses first with alternating days and time slots
        theory_slots = [(s, e, id) for s, e, id in TIME_SLOTS if id != "LUNCH"]
        
        for course_idx, course in enumerate(theory_courses):
            required = int(course["credits"])
            placed = 0
            
            # Alternate between odd days (Mon, Wed, Fri) and even days (Tue, Thu, Sat)
            if course_idx % 2 == 0:
                days_to_use = [DAYS[0], DAYS[2], DAYS[4], DAYS[1], DAYS[3], DAYS[5]]  # Mon, Wed, Fri, Tue, Thu, Sat
            else:
                days_to_use = [DAYS[1], DAYS[3], DAYS[5], DAYS[0], DAYS[2], DAYS[4]]  # Tue, Thu, Sat, Mon, Wed, Fri
            
            # Rotate starting time slot for variety
            slot_start_idx = (course_idx * 2) % len(theory_slots)
            rotated_slots = theory_slots[slot_start_idx:] + theory_slots[:slot_start_idx]
            
            for day in days_to_use:
                if placed >= required:
                    break
                
                # Check daily limits for this year
                theory_count, lab_count = count_classes_per_day(schedule, year, day)
                daily_limits = get_daily_limits(year)
                
                if theory_count >= daily_limits["theory"]:
                    continue  # Skip this day, theory limit reached
                    
                for start, end, slot_id in rotated_slots:
                    if placed >= required:
                        break
                    if slot_id in schedule[year][day]:
                        continue
                    
                    # Re-check daily limits before placing
                    theory_count, lab_count = count_classes_per_day(schedule, year, day)
                    if theory_count >= daily_limits["theory"]:
                        break  # Move to next day
                    
                    # Check if teacher already has a class on this day
                    if teacher_has_class_on_day(schedule, day, course["teacher"]):
                        continue
                    
                    # Check teacher conflict (time overlap)
                    conflict = False
                    for (t_start, t_end, teacher) in teacher_busy[day]:
                        if teacher == course["teacher"] and overlap(start, end, t_start, t_end):
                            conflict = True
                            break
                    if conflict:
                        continue
                    
                    # Check for continuous classes - ensure rest time
                    if has_adjacent_class(schedule, year, day, slot_id, course["teacher"]):
                        continue  # Skip to give teacher rest time

                    schedule[year][day][slot_id] = {
                        "code": course["code"],
                        "name": course["name"],
                        "teacher": course["teacher"],
                        "type": course["type"],
                        "time": f"{start}-{end}",
                        "credits": course["credits"]
                    }
                    teacher_busy[day].append((start, end, course["teacher"]))
                    placed += 1
        
        # Schedule lab courses (100 minutes) with alternating days
        for course_idx, course in enumerate(lab_courses):
            required = int(course["credits"])
            placed = 0
            
            # Alternate between odd days (Mon, Wed, Fri) and even days (Tue, Thu, Sat)
            if course_idx % 2 == 0:
                days_to_use = [DAYS[0], DAYS[2], DAYS[4], DAYS[1], DAYS[3], DAYS[5]]  # Mon, Wed, Fri, Tue, Thu, Sat
            else:
                days_to_use = [DAYS[1], DAYS[3], DAYS[5], DAYS[0], DAYS[2], DAYS[4]]  # Tue, Thu, Sat, Mon, Wed, Fri
            
            # Rotate lab slots for variety
            slot_start_idx = course_idx % len(LAB_SLOTS)
            rotated_lab_slots = LAB_SLOTS[slot_start_idx:] + LAB_SLOTS[:slot_start_idx]
            
            for day in days_to_use:
                if placed >= required:
                    break
                
                # Check daily limits for this year
                theory_count, lab_count = count_classes_per_day(schedule, year, day)
                daily_limits = get_daily_limits(year)
                
                if lab_count >= daily_limits["lab"]:
                    continue  # Skip this day, lab limit reached
                    
                for start, end, slot_id in rotated_lab_slots:
                    if placed >= required:
                        break
                    if slot_id in schedule[year][day]:
                        continue
                    
                    # Re-check daily limits before placing
                    theory_count, lab_count = count_classes_per_day(schedule, year, day)
                    if lab_count >= daily_limits["lab"]:
                        break  # Move to next day
                    
                    # Check if teacher already has a class on this day
                    if teacher_has_class_on_day(schedule, day, course["teacher"]):
                        continue
                    
                    # Check teacher conflict (time overlap)
                    conflict = False
                    for (t_start, t_end, teacher) in teacher_busy[day]:
                        if teacher == course["teacher"] and overlap(start, end, t_start, t_end):
                            conflict = True
                            break
                    if conflict:
                        continue

                    # Get year name for lab display
                    year_names = {
                        "1": "1st Year",
                        "2": "2nd Year", 
                        "3": "3rd Year",
                        "4": "4th Year"
                    }
                    
                    schedule[year][day][slot_id] = {
                        "code": course["code"],
                        "name": f"{course['name']} ({year_names.get(str(year), '')} Lab)",
                        "teacher": course["teacher"],
                        "type": course["type"],
                        "time": f"{start}-{end}",
                        "credits": course["credits"]
                    }
                    teacher_busy[day].append((start, end, course["teacher"]))
                    placed += 1
        
        # Add Sports & Yoga to VIII slot for all days
        for day in DAYS[:6]:
            if "VIII" not in schedule[year][day]:
                schedule[year][day]["VIII"] = {
                    "code": "SPORTS",
                    "name": "Sports & Yoga",
                    "teacher": "",
                    "type": "activity",
                    "time": "04:00-04:50",
                    "credits": 0
                }
    
    return schedule


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/result")
def result():
    return render_template("result.html")


@app.route("/generate", methods=["POST"])
def generate():
    data = request.json
    schedule = generate_schedule(data["courses"])
    return jsonify({"schedule": schedule})


@app.route("/export/csv", methods=["POST"])
def export_csv():
    data = request.json
    schedule = data["schedule"]
    year_names = data.get("year_names", {})

    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header for each year
    for year, year_data in schedule.items():
        writer.writerow([])
        writer.writerow([f"Year: {year_names.get(year, f'Year {year}')}"])
        writer.writerow([])
        
        # Column headers
        header = ["Time/Day"] + DAYS
        writer.writerow(header)
        
        # Collect all time slots
        for slot_start, slot_end, slot_id in TIME_SLOTS:
            row = [f"{slot_id} ({slot_start}-{slot_end})"]
            for day in DAYS:
                if slot_id == "LUNCH":
                    row.append("LUNCH")
                elif slot_id in year_data.get(day, {}):
                    cls = year_data[day][slot_id]
                    cell_content = f"{cls['code']} - {cls['name']} ({cls['teacher']})"
                    row.append(cell_content)
                else:
                    row.append("")
            writer.writerow(row)
        writer.writerow([])

    mem = io.BytesIO()
    mem.write(output.getvalue().encode("utf-8"))
    mem.seek(0)
    return send_file(
        mem,
        mimetype="text/csv",
        as_attachment=True,
        download_name="timetable.csv",
    )


@app.route("/export/pdf", methods=["POST"])
def export_pdf():
    data = request.json
    schedule = data["schedule"]
    year_names = data.get("year_names", {})
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), 
                          rightMargin=20, leftMargin=20,
                          topMargin=30, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        textColor=colors.black,
        spaceAfter=5,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.black,
        spaceAfter=3,
        alignment=TA_CENTER
    )
    
    # Process each year separately for individual outputs
    for idx, (year, year_data) in enumerate(schedule.items()):
        # Add page break before each year except first
        if idx > 0:
            elements.append(PageBreak())
        
        # College Header
        elements.append(Paragraph("RAJKIYA ENGINEERING COLLEGE, MAINPURI", title_style))
        elements.append(Paragraph("Department of Computer Science and Engineering", subtitle_style))
        elements.append(Paragraph(f"Tentative Time Table - {year_names.get(year, f'Year {year}')}", subtitle_style))
        elements.append(Spacer(1, 0.1*inch))
        
        # Extract and add lab information for this year
        labs_for_year = []
        labs_seen = set()
        for day in DAYS:
            for slot_id, cls in year_data.get(day, {}).items():
                if cls and cls.get('type') == 'lab' and cls.get('code') not in labs_seen:
                    labs_seen.add(cls.get('code'))
                    labs_for_year.append(f"{cls.get('code')} - {cls.get('name')} ({cls.get('teacher')})")
        
        if labs_for_year:
            lab_info_style = ParagraphStyle(
                'LabInfo',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.HexColor('#27ae60'),
                spaceAfter=5,
                leftIndent=20
            )
            year_label = year_names.get(year, f'Year {year}')
            elements.append(Paragraph(f"<b>Laboratory Courses for {year_label}:</b>", lab_info_style))
            for lab in labs_for_year:
                elements.append(Paragraph(f"• {lab}", lab_info_style))
            elements.append(Spacer(1, 0.15*inch))
        
        # Build table data
        table_data = []
        header = ["DAYS/TIME"] + DAYS
        table_data.append(header)
        
        # All time slots including labs
        all_display_slots = [
            ("10:00", "10:50", "I"),
            ("10:50", "11:40", "II"),
            ("11:40", "12:30", "III"),
            ("12:30", "13:20", "IV"),
            ("01:20", "02:20", "LUNCH"),
            ("02:20", "03:10", "V"),
            ("03:10", "04:00", "VI"),
            ("04:00", "04:50", "VII"),
            ("04:00", "04:50", "VIII"),
        ]
        
        # Track which slots are part of labs for merging
        lab_tracking = {day: {} for day in DAYS}
        for day in DAYS:
            for lab_start, lab_end, lab_id in LAB_SLOTS:
                if lab_id in year_data.get(day, {}):
                    lab_tracking[day][lab_id] = (lab_start, lab_end)
        
        row_idx = 1  # Start after header
        for slot_start, slot_end, slot_id in all_display_slots:
            row = [f"{slot_id}\n{slot_start}-{slot_end}"]
            
            for day_idx, day in enumerate(DAYS):
                if slot_id == "LUNCH":
                    row.append("LUNCH\n01:20-02:20")
                else:
                    cell_content = ""
                    cls = year_data.get(day, {}).get(slot_id)
                    
                    # Check if this slot is part of a lab
                    is_lab_slot = False
                    for lab_id, (lab_start, lab_end) in lab_tracking.get(day, {}).items():
                        if slot_start >= lab_start and slot_end <= lab_end:
                            lab_cls = year_data.get(day, {}).get(lab_id)
                            if lab_cls:
                                # Only show content in first slot of lab
                                if slot_start == lab_start:
                                    cell_content = f"{lab_cls['code']}\n{lab_cls['name']}\n({lab_cls['teacher']})"
                                is_lab_slot = True
                                break
                    
                    if not is_lab_slot and cls:
                        if cls['type'] == 'activity':
                            cell_content = f"{cls['name']}"
                        else:
                            cell_content = f"{cls['code']}\n({cls['teacher']})"
                    
                    row.append(cell_content)
            
            table_data.append(row)
            row_idx += 1
        
        # Create table with appropriate column widths
        table = Table(table_data, colWidths=[0.9*inch] + [1.05*inch]*6)
        
        # Build table style with cell spanning for labs
        table_style_commands = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 1), (0, -1), colors.HexColor('#E7E6E6')),
        ]
        
        # Add cell spanning for lab slots
        row_map = {"I": 1, "II": 2, "III": 3, "IV": 4, "LUNCH": 5, "V": 6, "VI": 7, "VII": 8, "VIII": 9}
        for day_idx, day in enumerate(DAYS):
            col = day_idx + 1
            for lab_id, (lab_start, lab_end) in lab_tracking.get(day, {}).items():
                # LAB1: 10:00-11:40 spans I and II
                # LAB2: 11:40-13:20 spans III and IV  
                # LAB3: 14:20-16:00 spans V and VI
                if lab_start == "10:00":
                    table_style_commands.append(('SPAN', (col, row_map["I"]), (col, row_map["II"])))
                    table_style_commands.append(('BACKGROUND', (col, row_map["I"]), (col, row_map["II"]), colors.HexColor('#E3FFE6')))
                elif lab_start == "11:40":
                    table_style_commands.append(('SPAN', (col, row_map["III"]), (col, row_map["IV"])))
                    table_style_commands.append(('BACKGROUND', (col, row_map["III"]), (col, row_map["IV"]), colors.HexColor('#E3FFE6')))
                elif lab_start == "02:20":
                    table_style_commands.append(('SPAN', (col, row_map["V"]), (col, row_map["VI"])))
                    table_style_commands.append(('BACKGROUND', (col, row_map["V"]), (col, row_map["VI"]), colors.HexColor('#E3FFE6')))
        
        table.setStyle(TableStyle(table_style_commands))
        
        elements.append(table)
        elements.append(Spacer(1, 0.6*inch))
    
    doc.build(elements)
    buffer.seek(0)
    
    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="timetable.pdf",
    )


if __name__ == "__main__":
    app.run(debug=True)
