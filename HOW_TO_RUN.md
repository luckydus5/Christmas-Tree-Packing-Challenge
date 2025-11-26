# How to Run the Project

## 🎯 Generate New Submission (Main Command)

```powershell
.venv\Scripts\Activate.ps1
python main.py
```

**Output:** `submissions\optimized_baseline.csv` (Score: ~132.93)

---

## 📁 Project Structure

```
Christmas Tree Packing Challenge/
├── src/                          # Source code (don't modify)
│   ├── geometry/                 # Tree shapes & collision detection
│   ├── packers/                  # Packing algorithms
│   ├── optimizers/               # Simulated annealing
│   ├── validators/               # Submission validation
│   └── utils/                    # I/O utilities
│
├── generate_best_baseline.py    # ⭐ RUN THIS to create submission
├── main.py                       # Advanced CLI (currently has bugs)
├── submissions/                  # Your CSV files to submit
│   └── Christmas_Tree_Packing_Challenge_Olivier.csv
│
├── docs/                         # Documentation
├── tests/                        # Unit tests
├── requirements.txt              # Python dependencies
└── .venv/                        # Virtual environment
```

---

## 🚀 Quick Commands

### Generate Submission
```powershell
python main.py
```

### Rename for Submission
```powershell
Copy-Item "submissions\optimized_baseline.csv" "submissions\Christmas_Tree_Packing_Challenge_Olivier.csv" -Force
```

### Run Tests
```powershell
pytest tests/ -v
```

---

## 📊 Current Best Submission

**File:** `Christmas_Tree_Packing_Challenge_Olivier.csv`
- Score: **132.93**
- No collisions
- All coordinates within ±100 bounds
- Ready for Kaggle!

---

## 🔧 Troubleshooting

**Issue:** `ModuleNotFoundError`
```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Issue:** Want to improve score
- Current approach: Grid packing with optimal spacing
- Next: Add rotation optimization (currently all deg=0)
- Advanced: Simulated annealing for n>50

---

## 📝 Notes

- `main.py` has collision detection bugs - use `generate_best_baseline.py` instead
- You can submit up to 5 times per day to Kaggle
- Focus on optimizing small n (1-20) for biggest score improvements
