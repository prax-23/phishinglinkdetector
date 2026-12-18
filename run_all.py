# run_all.py
# Runs every AI step of the project in the right order and saves what each one
# prints in the reports folder (reports/<name>_output.txt). This is the proof
# that every AI concept really runs.
#
# Run: python run_all.py      then: streamlit run app.py

import subprocess
import sys

STEPS = [
    ("explore_data.py", "Unit 5: types of data, data quality, preprocessing"),
    ("tune_model.py", "Unit 2: hill climbing search for the best settings"),
    ("train.py", "Unit 5: supervised learning (Random Forest)"),
    ("neural_network.py", "Unit 6: perceptron + multilayer perceptron (backpropagation)"),
    ("clustering.py", "Unit 5: unsupervised learning (K-Means)"),
    ("expert_system.py", "Units 3, 4, 6: expert system, forward + backward chaining"),
    ("nlp.py", "Unit 1: NLP tokenization of URLs"),
    ("fuzzy_logic.py", "Unit 4: fuzzy logic risk level"),
    ("agent.py", "Unit 1: everything together as an intelligent agent"),
]

for script, what in STEPS:
    print(f"\n=== {script}  ({what}) ===")
    result = subprocess.run([sys.executable, script], capture_output=True, text=True)
    log_name = "reports/" + script.replace(".py", "_output.txt")
    with open(log_name, "w", encoding="utf-8") as log:
        log.write(result.stdout + result.stderr)
    if result.returncode != 0:
        print(result.stdout + result.stderr)
        print(f"Stopped: {script} failed.")
        sys.exit(1)
    # Show the last 3 lines so you can see it worked
    print("\n".join(result.stdout.strip().splitlines()[-3:]))
    print(f"(full output saved in {log_name})")

print("\nAll steps done. Now run: streamlit run app.py")
