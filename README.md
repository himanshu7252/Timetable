# AI Timetable Generator - College Timetable Management System

## 🎓 Overview
An intelligent timetable generation system for colleges that automatically creates conflict-free schedules with the following features:

### ✨ Key Features
1. **Year-wise Class Configuration**
   - 1st Year: 5 Theory + 4 Lab subjects
   - 2nd Year: 6 Theory + 3 Lab subjects
   - 3rd Year: 6 Theory + 3 Lab subjects
   - 4th Year: 3 Theory + 2 Lab subjects
   
2. **Smart Credit-Based Scheduling**
   - Theory classes: 50 minutes per session
   - Lab classes: 100 minutes per session
   - Classes scheduled according to subject credits (1-5 credits)
   - Higher credit subjects prioritized for better time slots
   
3. **Teacher Conflict Resolution & Rest Time Optimization**
   - No teacher will have overlapping classes
   - Automatic conflict detection and resolution
   - Optimal spacing between classes for teacher rest periods

4. **Comprehensive Time Slots (10 AM - 5 PM)**
   - Period I: 10:00-10:50 (50 min)
   - Period II: 10:50-11:40 (50 min)
   - Period III: 11:40-12:30 (50 min)
   - Period IV: 12:30-13:20 (50 min)
   - LUNCH: 13:20-14:20 (60 min)
   - Period V: 14:20-15:10 (50 min)
   - Period VI: 15:10-16:00 (50 min)
   - Period VII: 16:00-16:50 (50 min)
   - Period VIII: 16:00-16:50 (Sports & Yoga)
   
   **Lab Slots:**
   - LAB1: 10:00-11:40 (100 min)
   - LAB2: 11:40-13:20 (100 min)
   - LAB3: 14:20-16:00 (100 min)

5. **Export Capabilities**
   - PDF Export (Professional format matching college standards)
   - CSV Export (For further processing in Excel)
   - Separate output for each year
## 🚀 Getting Started

### Prerequisites
```bash
pip install flask reportlab
```

### Running the Application
```bash
python app.py
```

Then open your browser and navigate to: `http://127.0.0.1:5000`

## 📝 How to Use

### Step 1: Enter Subject Details
For each year (1st, 2nd, 3rd, 4th), enter:
- **Subject Name**: e.g., "Data Structures"
- **Subject Code**: e.g., "BCS-070"
- **Teacher Name**: e.g., "Dr. Smith" or initials like "KS"
- **Credits**: Select 2, 3, 4, or 5 credits

### Step 2: Generate Timetable
Click "🚀 Generate Timetables for All Years" button

### Step 3: Export Results
- **Download PDF**: Get a professional PDF document
- **Download CSV**: Get a CSV file for Excel

## 📊 Sample Data for Testing

### 4th Year 7th Semester (Sample from RAJKIYA ENGINEERING COLLEGE)

| Subject Name | Code | Teacher | Credits |
|--------------|------|---------|---------|
| Subject 1 | BCS-070 | KS | 4 |
| Subject 2 | HTCS-701 | SY | 4 |
| Subject 3 | BCS-751 | SY/AG | 4 |
| Subject 4 | BCS-701 | SY | 4 |
| Subject 5 | BCS-072 | VT | 4 |
| Project-I | BCS-753 PROJECT-I | - | 3 |

### 3rd Year Sample

| Subject Name | Code | Teacher | Credits |
|--------------|------|---------|---------|
| Operating Systems | BCS-501 | RK | 4 |
| Database Management | BCS-502 | AS | 4 |
| Computer Networks | BCS-503 | MP | 4 |
| Software Engineering | BCS-504 | VT | 4 |
| Web Technology | BCS-505 | KS | 3 |

## 🎯 Algorithm Features

### Intelligent Scheduling
1. **Priority-based placement**: 4-credit subjects get scheduled first
2. **Day distribution**: 4-credit subjects spread across Monday-Friday
3. **Conflict avoidance**: Real-time teacher availability checking
4. **Automatic activities**: Sports & Yoga automatically added to Period VIII

### Timetable Format
Matches professional college timetable standards:
- Header with college name and department
- Clear time slot labels (I, II, III, IV, V, VI, VII, VIII)
- Subject code and teacher name in each cell
- Lunch break clearly marked
- Sports & Yoga activity slot

## 📁 Project Structure
```
AI-TIME TABLE/
├── app.py              # Flask backend with scheduling algorithm
├── templates/
│   └── index.html      # Frontend HTML
├── static/
│   ├── main.js         # JavaScript for UI and API calls
│   └── style.css       # Professional styling
└── README.md           # This file
```

## 🔧 Technical Details

### Backend (Flask - Python)
- `generate_schedule()`: Core algorithm for timetable generation
- Teacher conflict detection using time slot tracking
- Credit-based scheduling logic
- PDF generation using ReportLab
- CSV export functionality

### Frontend (JavaScript)
- Dynamic form generation for multi-year input
- Real-time validation
- Professional timetable rendering
- Export functionality with proper file downloads

## 🎨 UI Features
- Modern gradient design
- Responsive layout
- Professional college timetable format
- Print-friendly PDF output
- Excel-compatible CSV output

## 📌 Important Notes

1. **4-Credit Subjects**: Automatically scheduled 4 times per week on Monday-Friday
2. **Teacher Conflicts**: System ensures no teacher has overlapping classes
3. **Sports & Yoga**: Automatically added to the last period (VIII) for all days
4. **Lunch Break**: Fixed at 13:20-14:20

## 🔄 Future Enhancements
- Lab session handling (2-hour slots)
- Room allocation
- Batch/section management
- Multiple departments
- Semester-wise templates
- Import from Excel

## 📞 Support
For issues or questions, check that:
1. All required fields are filled (Subject Name, Code, Teacher)
2. Flask is running on port 5000
3. reportlab is installed

## 📜 License
Educational project for college timetable management.

---

**Developed for**: RAJKIYA ENGINEERING COLLEGE, MAINPURI
**Department**: Computer Science and Engineering
