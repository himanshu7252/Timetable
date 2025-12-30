const YEARS_CONFIG = {
    1: { name: "1st Year (1st & 2nd Semester)", theory: 5, lab: 4 },
    2: { name: "2nd Year (3rd & 4th Semester)", theory: 6, lab: 3 },
    3: { name: "3rd Year (5th & 6th Semester)", theory: 6, lab: 3 },
    4: { name: "4th Year (7th & 8th Semester)", theory: 3, lab: 2 },
};

const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const TIME_SLOTS = [
    ["10:00", "10:50", "I"],
    ["10:50", "11:40", "II"],
    ["11:40", "12:30", "III"],
    ["12:30", "13:20", "IV"],
    ["01:20", "02:20", "LUNCH"],
    ["02:20", "03:10", "V"],
    ["03:10", "04:00", "VI"],
    ["04:00", "04:50", "VII"],
    ["04:00", "04:50", "VIII"],
];

let lastSchedule = null;

// Test function for debugging
function testDataCollection() {
    const courses = collectCourses();
    console.log('Test - Collected courses:', courses);
    alert('Check console for collected data. Total years with data: ' + Object.keys(courses).filter(y => courses[y].length > 0).length);
}

// Fill sample data for testing
function fillSampleData() {
    // Sample data for 4th year
    const sampleData = [
        {year: '4', type: 'theory', idx: '0', fields: {name: 'Machine Learning', code: 'BCS-701', teacher: 'Dr. SY', credits: '4'}},
        {year: '4', type: 'theory', idx: '1', fields: {name: 'Cloud Computing', code: 'BCS-702', teacher: 'Prof. VT', credits: '4'}},
        {year: '4', type: 'theory', idx: '2', fields: {name: 'Information Security', code: 'BCS-703', teacher: 'Dr. KS', credits: '3'}},
        {year: '4', type: 'lab', idx: '0', fields: {name: 'ML Lab', code: 'BCS-701L', teacher: 'Dr. SY', credits: '2'}},
        {year: '4', type: 'lab', idx: '1', fields: {name: 'Cloud Lab', code: 'BCS-702L', teacher: 'Prof. VT', credits: '2'}},
    ];
    
    sampleData.forEach(item => {
        Object.keys(item.fields).forEach(field => {
            const input = document.querySelector(`[data-year="${item.year}"][data-type="${item.type}"][data-idx="${item.idx}"][data-field="${field}"]`);
            if (input) {
                input.value = item.fields[field];
            }
        });
    });
    
    saveData();
    alert('Sample data filled for 4th year! Now click Generate Timetables.');
}

// Export button event listeners
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('exportPdfBtn').addEventListener('click', () => {
        if (!lastSchedule) {
            alert('⚠️ Please generate timetables first!');
            return;
        }
        
        const year_names = {};
        Object.keys(YEARS_CONFIG).forEach(y => {
            year_names[y] = YEARS_CONFIG[y].name;
        });
        
        fetch("/export/pdf", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ schedule: lastSchedule, year_names }),
        }).then((resp) => {
            if (resp.ok) return resp.blob();
            throw new Error('PDF export failed');
        }).then((blob) => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = "timetable.pdf";
            a.click();
            window.URL.revokeObjectURL(url);
        }).catch(err => {
            alert('❌ Error exporting PDF: ' + err.message);
        });
    });
    
    document.getElementById('exportCsvBtn').addEventListener('click', () => {
        if (!lastSchedule) {
            alert('⚠️ Please generate timetables first!');
            return;
        }
        
        const year_names = {};
        Object.keys(YEARS_CONFIG).forEach(y => {
            year_names[y] = YEARS_CONFIG[y].name;
        });
        
        fetch("/export/csv", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ schedule: lastSchedule, year_names }),
        }).then((resp) => {
            if (resp.ok) return resp.blob();
            throw new Error('CSV export failed');
        }).then((blob) => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = "timetable.csv";
            a.click();
            window.URL.revokeObjectURL(url);
        }).catch(err => {
            alert('❌ Error exporting CSV: ' + err.message);
        });
    });
});

// Auto-save functionality
function saveData() {
    const inputs = document.querySelectorAll(".auto-save");
    const data = {};
    
    inputs.forEach((inp) => {
        const key = `${inp.dataset.year}-${inp.dataset.type}-${inp.dataset.idx}-${inp.dataset.field}`;
        data[key] = inp.value;
    });
    
    localStorage.setItem('timetableData', JSON.stringify(data));
    
    // Show save indicator
    showSaveIndicator();
}

function showSaveIndicator() {
    let indicator = document.getElementById('saveIndicator');
    if (!indicator) {
        indicator = document.createElement('div');
        indicator.id = 'saveIndicator';
        indicator.className = 'auto-save-indicator';
        indicator.innerHTML = '✓ Saved';
        document.body.appendChild(indicator);
    }
    
    indicator.classList.add('show');
    setTimeout(() => {
        indicator.classList.remove('show');
    }, 1500);
}

function loadData() {
    const savedData = localStorage.getItem('timetableData');
    if (!savedData) return;
    
    const data = JSON.parse(savedData);
    const inputs = document.querySelectorAll(".auto-save");
    
    inputs.forEach((inp) => {
        const key = `${inp.dataset.year}-${inp.dataset.type}-${inp.dataset.idx}-${inp.dataset.field}`;
        if (data[key]) {
            inp.value = data[key];
        }
    });
    
    console.log('Data loaded from storage');
}

function clearData() {
    localStorage.removeItem('timetableData');
    console.log('Data cleared');
}

function createYearInputs() {
    const container = document.getElementById("years");
    container.innerHTML = "";

    Object.entries(YEARS_CONFIG).forEach(([yearId, cfg]) => {
        const block = document.createElement("div");
        block.className = "year-block";

        block.innerHTML = `
          <h2>${cfg.name}</h2>
          <h3>Theory Subjects (${cfg.theory})</h3>
          <div class="grid-header">
            <span>Subject Name</span>
            <span>Subject Code</span>
            <span>Teacher</span>
            <span>Credits</span>
          </div>
          <div class="subjects-container" id="theory-${yearId}"></div>
          
          <h3 style="margin-top: 20px;">Lab Subjects (${cfg.lab})</h3>
          <div class="grid-header">
            <span>Lab Name</span>
            <span>Lab Code</span>
            <span>Teacher</span>
            <span>Credits</span>
          </div>
          <div class="subjects-container" id="lab-${yearId}"></div>
        `;
        container.appendChild(block);

        for (let i = 0; i < cfg.theory; i++) {
            addSubjectRow(yearId, "theory", i);
        }
        for (let i = 0; i < cfg.lab; i++) {
            addSubjectRow(yearId, "lab", i);
        }
    });
}

function addSubjectRow(yearId, type, index) {
    const grid = document.getElementById(`${type}-${yearId}`);
    const row = document.createElement("div");
    row.className = "row";
    const placeholder = type === "lab" ? "e.g., Data Structures Lab" : "e.g., Data Structures";
    const codePlaceholder = type === "lab" ? "e.g., BCS-070L" : "e.g., BCS-070";
    
    row.innerHTML = `
      <input placeholder="${placeholder}" data-year="${yearId}" data-type="${type}" data-idx="${index}" data-field="name" class="auto-save"/>
      <input placeholder="${codePlaceholder}" data-year="${yearId}" data-type="${type}" data-idx="${index}" data-field="code" class="auto-save"/>
      <input placeholder="e.g., Dr. Smith" data-year="${yearId}" data-type="${type}" data-idx="${index}" data-field="teacher" class="auto-save"/>
      <select data-year="${yearId}" data-type="${type}" data-idx="${index}" data-field="credits" class="auto-save">
        <option value="1">1 Credit</option>
        <option value="2" ${type === 'lab' ? 'selected' : ''}>2 Credits</option>
        <option value="3" ${type === 'theory' ? 'selected' : ''}>3 Credits</option>
        <option value="4">4 Credits</option>
        <option value="5">5 Credits</option>
      </select>
    `;
    grid.appendChild(row);
}

function collectCourses() {
    const inputs = document.querySelectorAll("#years input, #years select");
    const coursesPerYear = {};

    inputs.forEach((inp) => {
        const y = inp.dataset.year;
        const t = inp.dataset.type;
        const idx = inp.dataset.idx;
        const field = inp.dataset.field;
        
        if (!y || !t || !idx || !field) return; // Skip invalid inputs
        
        if (!coursesPerYear[y]) {
            coursesPerYear[y] = { theory: {}, lab: {} };
        }
        if (!coursesPerYear[y][t]) {
            coursesPerYear[y][t] = {};
        }
        if (!coursesPerYear[y][t][idx]) {
            coursesPerYear[y][t][idx] = { type: t };
        }
        coursesPerYear[y][t][idx][field] = inp.value;
    });

    const payload = {};
    Object.keys(coursesPerYear).forEach((y) => {
        payload[y] = [];
        ["theory", "lab"].forEach((t) => {
            if (coursesPerYear[y][t]) {
                Object.values(coursesPerYear[y][t]).forEach((c) => {
                    if (c.name && c.code && c.teacher) {
                        payload[y].push({
                            name: c.name,
                            code: c.code,
                            teacher: c.teacher,
                            credits: parseInt(c.credits || (t === "lab" ? "2" : "3"), 10),
                            type: c.type,
                        });
                    }
                });
            }
        });
    });
    
    console.log('Final payload:', payload);
    return payload;
}

function renderSchedule(schedule) {
    const container = document.getElementById("result");
    container.innerHTML = "";

    Object.entries(schedule).forEach(([year, yearData]) => {
        const wrapper = document.createElement("div");
        wrapper.className = "timetable-wrapper";
        
        const header = document.createElement("div");
        header.className = "timetable-header";
        header.innerHTML = `
            <h2>RAJKIYA ENGINEERING COLLEGE, MAINPURI</h2>
            <h3>Department of Computer Science and Engineering</h3>
            <h4>Tentative Time Table - ${YEARS_CONFIG[year].name}</h4>
        `;
        wrapper.appendChild(header);

        // Extract and display all labs for this year
        const labs = [];
        const labCodes = new Set();
        
        DAYS.forEach(day => {
            if (yearData[day]) {
                Object.values(yearData[day]).forEach(cls => {
                    if (cls && cls.type === "lab" && !labCodes.has(cls.code)) {
                        labCodes.add(cls.code);
                        labs.push({
                            code: cls.code,
                            name: cls.name,
                            teacher: cls.teacher
                        });
                    }
                });
            }
        });

        // Display lab summary if labs exist
        if (labs.length > 0) {
            const labSection = document.createElement("div");
            labSection.className = "lab-summary";
            labSection.style.cssText = "background: #e8f5e9; padding: 15px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #27ae60;";
            
            const yearName = YEARS_CONFIG[year].name;
            let labHTML = `<div style="font-weight: bold; color: #27ae60; margin-bottom: 10px; font-size: 16px;">📚 Laboratory Courses for ${yearName}:</div>`;
            labHTML += '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 10px;">';
            
            labs.forEach(lab => {
                labHTML += `
                    <div style="background: white; padding: 10px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                        <div style="font-weight: bold; color: #27ae60;">${lab.code}</div>
                        <div style="font-size: 12px; color: #555; margin: 3px 0;">${lab.name}</div>
                        <div style="font-size: 11px; color: #777;">Teacher: ${lab.teacher}</div>
                    </div>
                `;
            });
            
            labHTML += '</div>';
            labSection.innerHTML = labHTML;
            wrapper.appendChild(labSection);
        }

        const table = document.createElement("table");
        table.className = "timetable";
        
        const thead = document.createElement("thead");
        const headRow = document.createElement("tr");
        headRow.innerHTML = `<th class="time-col">DAYS/TIME</th>${DAYS.map((d) => `<th>${d.toUpperCase()}</th>`).join("")}`;
        thead.appendChild(headRow);
        table.appendChild(thead);

        const tbody = document.createElement("tbody");
        
        // Track which cells are part of labs (to skip rendering)
        const skipCells = {};
        DAYS.forEach(day => {
            skipCells[day] = new Set();
        });
        
        // Pre-scan for lab slots
        DAYS.forEach((day) => {
            const labSlots = [
                ["LAB1", "10:00", "11:40", ["I", "II"]],
                ["LAB2", "11:40", "13:20", ["III", "IV"]],
                ["LAB3", "02:20", "04:00", ["V", "VI"]]
            ];
            
            labSlots.forEach(([labId, labStart, labEnd, periods]) => {
                if (yearData[day] && yearData[day][labId]) {
                    // Mark second period as skip
                    skipCells[day].add(periods[1]);
                }
            });
        });
        
        // Combine regular slots and lab slots for display
        const allSlots = [
            ["10:00", "10:50", "I"],
            ["10:50", "11:40", "II"],
            ["11:40", "12:30", "III"],
            ["12:30", "13:20", "IV"],
            ["01:20", "02:20", "LUNCH"],
            ["02:20", "03:10", "V"],
            ["03:10", "04:00", "VI"],
            ["04:00", "04:50", "VII"],
            ["04:00", "04:50", "VIII"],
        ];
        
        allSlots.forEach(([start, end, id]) => {
            const tr = document.createElement("tr");
            const timeLabel = id === "LUNCH" ? "LUNCH" : `${id}<br/>${start}-${end}`;
            tr.innerHTML = `<td class="time-col">${timeLabel}</td>`;
            
            DAYS.forEach((day) => {
                // Skip cells that are part of merged lab cells
                if (skipCells[day].has(id)) {
                    return;
                }
                
                const td = document.createElement("td");
                if (id === "LUNCH") {
                    td.className = "lunch-slot";
                    td.textContent = "Lunch";
                } else {
                    let cls = yearData[day] ? yearData[day][id] : null;
                    let isLabStart = false;
                    
                    // Check if this is the start of a lab slot
                    if (!cls) {
                        const labMappings = [
                            ["LAB1", "I", "10:00", "11:40"],
                            ["LAB2", "III", "11:40", "13:20"],
                            ["LAB3", "V", "02:20", "04:00"]
                        ];
                        
                        for (const [labId, startPeriod, labStart, labEnd] of labMappings) {
                            if (id === startPeriod && yearData[day] && yearData[day][labId]) {
                                cls = yearData[day][labId];
                                isLabStart = true;
                                break;
                            }
                        }
                    }
                    
                    if (cls) {
                        if (cls.type === "activity") {
                            td.className = "slot-activity";
                            td.innerHTML = `<div class="subject-code">${cls.name}</div>`;
                        } else if (cls.type === "lab" || isLabStart) {
                            td.className = "slot-lab";
                            td.setAttribute("rowspan", "2");
                            td.innerHTML = `
                                <div class="subject-code">${cls.code}</div>
                                <div class="subject-name" style="font-size: 10px; margin: 3px 0;">${cls.name}</div>
                                <div class="teacher-name">(${cls.teacher})</div>
                            `;
                        } else {
                            td.className = "slot-theory";
                            td.innerHTML = `
                                <div class="subject-code">${cls.code}</div>
                                <div class="teacher-name">(${cls.teacher})</div>
                            `;
                        }
                    }
                }
                tr.appendChild(td);
            });
            tbody.appendChild(tr);
        });

        table.appendChild(tbody);
        wrapper.appendChild(table);
        container.appendChild(wrapper);
    });
}

document.addEventListener("DOMContentLoaded", () => {
    createYearInputs();
    
    // Load saved data
    setTimeout(loadData, 100);
    
    // Add auto-save listeners to all inputs
    document.addEventListener('input', (e) => {
        if (e.target.classList.contains('auto-save')) {
            saveData();
        }
    });
    
    document.addEventListener('change', (e) => {
        if (e.target.classList.contains('auto-save')) {
            saveData();
        }
    });

    document.getElementById("generateBtn").addEventListener("click", async () => {
        console.log('Generate button clicked');
        saveData();
        const courses = collectCourses();
        console.log('Collected courses:', courses);
        
        if (Object.values(courses).every((arr) => arr.length === 0)) {
            alert("⚠️ Please enter at least one course for any year!");
            return;
        }
        
        // Show loading state
        const resultSection = document.getElementById('results-section');
        const resultDiv = document.getElementById('result');
        resultSection.style.display = 'block';
        resultDiv.innerHTML = '<div style="text-align: center; padding: 40px; font-size: 18px;">⏳ Generating timetables...</div>';
        
        // Scroll to results
        resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        
        try {
            const response = await fetch("/generate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ courses }),
            });
            
            if (!response.ok) {
                throw new Error('Failed to generate timetable');
            }
            
            const data = await response.json();
            console.log('Received schedule:', data);
            
            if (data.error) {
                resultDiv.innerHTML = `<div style="color: red; text-align: center; padding: 20px;">${data.error}</div>`;
                return;
            }
            
            lastSchedule = data.schedule;
            resultDiv.innerHTML = '';
            renderSchedule(data.schedule);
            
        } catch (error) {
            console.error('Error generating timetable:', error);
            resultDiv.innerHTML = `<div style="color: red; text-align: center; padding: 20px;">❌ Error: ${error.message}</div>`;
        }
    });
});
