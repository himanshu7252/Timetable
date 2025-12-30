# 🎓 AI Timetable Generator - Complete User Guide

## System Overview

This AI-powered timetable generator creates intelligent, conflict-free schedules for college departments with the following capabilities:

### ✨ Core Features

1. **Credit-Based Auto-Scheduling**
   - **4 Credits** = 4 classes/week (Mon-Fri only)
   - **3 Credits** = 3 classes/week
   - **2 Credits** = 2 classes/week
   
2. **Zero Teacher Conflicts**
   - System automatically ensures no teacher has overlapping classes
   - Real-time conflict detection and resolution

3. **Professional Format**
   - Matches RAJKIYA ENGINEERING COLLEGE format
   - Clear period labels (I, II, III, IV, V, VI, VII, VIII)
   - College header and department information

4. **Export Options**
   - **PDF**: Professional printable format
   - **CSV**: Excel-compatible for further processing

---

## 📋 Quick Start Guide

### Step 1: Launch Application
```bash
python app.py
```
Open browser: http://127.0.0.1:5000

### Step 2: Input Subject Data

For each year, fill in the subject details:

| Field | Description | Example |
|-------|-------------|---------|
| Subject Name | Full name of the subject | Data Structures |
| Subject Code | Course code | BCS-070 |
| Teacher | Teacher name or initials | KS or Dr. Smith |
| Credits | Number of credits (2-5) | 4 |

**Important:** 
- Leave empty rows blank if you have fewer subjects
- All fields are required for each subject you want to schedule

### Step 3: Generate Timetable
Click the **"🚀 Generate Timetables for All Years"** button

### Step 4: Review Results
The system will display timetables for all years with:
- College header
- Department name
- Period-wise schedule
- Subject codes and teacher names
- Lunch break and activities

### Step 5: Export
- Click **"📄 Download PDF"** for printable version
- Click **"📊 Download CSV"** for Excel processing

---

## 📊 Understanding the Output

### Timetable Structure

```
╔════════════╦═══════════╦═══════════╦═══════════╦═══════════╦═══════════╦═══════════╗
║ DAYS/TIME  ║  MONDAY   ║  TUESDAY  ║ WEDNESDAY ║ THURSDAY  ║  FRIDAY   ║ SATURDAY  ║
╠════════════╬═══════════╬═══════════╬═══════════╬═══════════╬═══════════╬═══════════╣
║ I          ║ BCS-070   ║ HTCS-701  ║ BCS-070   ║ HTCS-701  ║ BCS-070   ║ BCS-072   ║
║ 10:00-10:50║   (KS)    ║   (SY)    ║   (KS)    ║   (SY)    ║   (KS)    ║   (VT)    ║
╠════════════╬═══════════╬═══════════╬═══════════╬═══════════╬═══════════╬═══════════╣
║ II         ║ HTCS-701  ║ BCS-070   ║ HTCS-701  ║ BCS-072   ║ BCS-701   ║ BCS-751   ║
║ 10:50-11:40║   (SY)    ║   (KS)    ║   (SY)    ║   (VT)    ║   (SY)    ║   (AG)    ║
╠════════════╬═══════════╬═══════════╬═══════════╬═══════════╬═══════════╬═══════════╣
║   LUNCH    ║                     01:20-02:20                                         ║
╠════════════╬═══════════╬═══════════╬═══════════╬═══════════╬═══════════╬═══════════╣
║ VIII       ║           Sports & Yoga                                                 ║
║ 04:00-04:50║                                                                         ║
╚════════════╩═══════════╩═══════════╩═══════════╩═══════════╩═══════════╩═══════════╝
```

### Time Slots

| Period | Time | Duration |
|--------|------|----------|
| I | 10:00-10:50 | 50 min |
| II | 10:50-11:40 | 50 min |
| III | 11:40-12:30 | 50 min |
| IV | 12:30-13:20 | 50 min |
| **LUNCH** | **13:20-14:20** | **60 min** |
| V | 14:20-15:10 | 50 min |
| VI | 15:10-16:00 | 50 min |
| VII | 16:00-16:50 | 50 min |
| VIII | 16:00-16:50 | 50 min (Sports & Yoga) |

---

## 🎯 Algorithm Logic

### How 4-Credit Subjects are Scheduled

The system uses intelligent placement:

1. **Priority**: 4-credit subjects are scheduled first
2. **Distribution**: Spread across Monday-Friday (avoiding Saturday)
3. **Balance**: Distributed evenly across different periods
4. **Conflicts**: Automatically avoided by tracking teacher availability

**Example**: If you have a 4-credit subject "BCS-070" with teacher "KS":
- Monday Period I: BCS-070 (KS)
- Tuesday Period II: BCS-070 (KS)  
- Wednesday Period I: BCS-070 (KS)
- Friday Period III: BCS-070 (KS)

### Teacher Conflict Resolution

The system maintains a real-time map of teacher availability:

```
Teacher "KS" schedule for Monday:
✅ Period I: Available → Assign BCS-070
❌ Period II: Teaching BCS-070 → Skip
✅ Period III: Available → Could assign another subject
```

This ensures NO teacher has overlapping classes at any time.

---

## 📝 Sample Input/Output

### Input Example (4th Year - 7th Semester)

```
Subject 1: Data Structures | BCS-070 | KS | 4 Credits
Subject 2: Theory of Computation | HTCS-701 | SY | 4 Credits
Subject 3: Computer Graphics | BCS-751 | AG | 4 Credits
Subject 4: Compiler Design | BCS-701 | SY | 4 Credits
Subject 5: Algorithm Analysis | BCS-072 | VT | 4 Credits
Subject 6: Project Work-I | BCS-753 | PROJECT-I | 3 Credits
```

### Output Features

✅ Each 4-credit subject appears exactly 4 times (Mon-Fri)
✅ Each 3-credit subject appears exactly 3 times
✅ No teacher conflict (KS never teaches two classes simultaneously)
✅ Professional format with college header
✅ Lunch break clearly marked
✅ Sports & Yoga in Period VIII
✅ Export to PDF and CSV

---

## 💡 Tips & Best Practices

### For Best Results

1. **Use Consistent Teacher Names**
   - Use same format: "KS" or "Dr. K. Smith" (not mixed)
   - Same teacher name = same person for conflict checking

2. **Credit Selection**
   - Core subjects: 4 credits
   - Electives: 3 credits
   - Minor subjects: 2 credits

3. **Teacher Initials**
   - Use 2-3 letter codes for better display: "KS", "VT", "RK"
   - Or use full names: "Dr. Smith"

4. **Subject Codes**
   - Follow college format: "BCS-070", "HTCS-701"
   - Keeps timetable professional

### Common Scenarios

**Scenario 1: Multiple Sections**
- Run generator separately for each section
- Use different teacher names to avoid conflicts

**Scenario 2: Lab Sessions**
- Enter as regular subjects with appropriate credits
- System will schedule accordingly

**Scenario 3: Special Activities**
- Sports & Yoga are auto-added to Period VIII
- Can be customized in the code if needed

---

## 🔧 Customization Options

### Modifying Time Slots

Edit `app.py`:
```python
TIME_SLOTS = [
    ("10:00", "10:50", "I"),
    ("10:50", "11:40", "II"),
    # Add more slots as needed
]
```

### Changing College Header

Edit `app.py` PDF export section:
```python
title_text = f"YOUR COLLEGE NAME - {year_names.get(year, f'Year {year}')}"
```

Or edit `static/main.js` for web display:
```javascript
<h2>YOUR COLLEGE NAME</h2>
<h3>YOUR DEPARTMENT NAME</h3>
```

### Adjusting Days

Edit `app.py` to include Sunday or exclude Saturday:
```python
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]  # 5-day week
```

---

## ⚠️ Troubleshooting

### Problem: "No classes scheduled"
**Solution**: Ensure all fields (Name, Code, Teacher) are filled for each subject

### Problem: "Teacher has conflicts"
**Solution**: System auto-resolves. If still occurs, reduce number of subjects or add more time slots

### Problem: "PDF not downloading"
**Solution**: Check if reportlab is installed: `pip install reportlab`

### Problem: "Only 3 classes for 4-credit subject"
**Solution**: Add more time slots or reduce total subjects to fit in available slots

---

## 📈 Advanced Features

### Multi-Year Generation
- System generates timetables for all years simultaneously
- Each year displayed separately with its own header
- Independent scheduling prevents cross-year conflicts

### Automatic Activity Addition
- Sports & Yoga automatically added to Period VIII
- Can be modified for other activities

### Export Formats

**PDF Features:**
- Landscape A4 format
- Professional table layout
- Color-coded cells
- College branding

**CSV Features:**
- Excel-compatible
- Separate sections for each year
- Period-wise layout
- Easy to import/process

---

## 📞 Support & Contact

### Need Help?
1. Check this guide thoroughly
2. Review sample data in `SAMPLE_DATA.md`
3. Ensure all dependencies are installed

### Technical Requirements
- Python 3.7+
- Flask
- ReportLab
- Modern web browser

---

## 🎓 Educational Use

This system is designed for:
- Engineering colleges
- Multi-year programs
- Multiple departments
- Credit-based courses
- Professional timetable formats

**Developed for**: RAJKIYA ENGINEERING COLLEGE, MAINPURI  
**Department**: Computer Science and Engineering  
**Purpose**: Automated timetable generation with intelligent scheduling

---

**Version**: 2.0  
**Last Updated**: December 2025  
**License**: Educational Use

---

## 📚 Additional Resources

- `README.md` - Project overview and setup
- `SAMPLE_DATA.md` - Sample test data
- `app.py` - Backend logic and algorithm
- `static/main.js` - Frontend functionality
- `static/style.css` - Professional styling

---

**Happy Scheduling! 🎉**
