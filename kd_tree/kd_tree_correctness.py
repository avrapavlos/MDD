
import pandas as pd
from pathlib import Path
import sys

# Βρίσκουμε τον κεντρικό φάκελο του έργου
project_root = Path(__file__).resolve().parents[1]

# Προσθέτουμε τον κεντρικό φάκελο στις διαδρομές αναζήτησης
sys.path.insert(0, str(project_root))

# Εισάγουμε τη δομή KD-Tree
from kd_tree import KDTree

# Ορίζουμε τη διαδρομή του προετοιμασμένου dataset
file_path = project_root / "data" / "prepared_reviews.csv"

# Ελέγχουμε αν υπάρχει το αρχείο
if not file_path.is_file():
    raise FileNotFoundError(
        f"Δεν βρέθηκε το αρχείο:\n{file_path}\n"
        "Εκτέλεσε πρώτα το prepare_dataset.py."
    )

# Φορτώνουμε μόνο τις απαραίτητες στήλες
columns = [
    "Id",
    "Score",
    "Time",
    "HelpfulnessNumerator",
    "HelpfulnessDenominator"
]

df = pd.read_csv(file_path, usecols=columns)

# Δημιουργούμε τα σημεία του KD-Tree
points = []

for _, row in df.iterrows():
    point = (
        row["Score"],
        row["Time"],
        row["HelpfulnessNumerator"],
        row["HelpfulnessDenominator"]
    )

    review_id = row["Id"]

    points.append((point, review_id))

# Κατασκευάζουμε το KD-Tree
tree = KDTree(k=4)
tree.build(points)

# Ορίζουμε τα όρια της αναζήτησης
min_values = (3, 1200000000, 0, 1)
max_values = (5, 1350000000, 5, 10)

# Εκτελούμε αναζήτηση περιοχής στο KD-Tree
kd_results = tree.range_query(min_values, max_values)

# Παίρνουμε τα αναγνωριστικά των αποτελεσμάτων
kd_ids = {
    node.review_id for node in kd_results
}

# Εκτελούμε την ίδια αναζήτηση με απλή σάρωση του dataset
brute_force_results = df[
    (df["Score"] >= min_values[0])
    & (df["Score"] <= max_values[0])
    & (df["Time"] >= min_values[1])
    & (df["Time"] <= max_values[1])
    & (
        df["HelpfulnessNumerator"] >= min_values[2]
    )
    & (
        df["HelpfulnessNumerator"] <= max_values[2]
    )
    & (
        df["HelpfulnessDenominator"] >= min_values[3]
    )
    & (
        df["HelpfulnessDenominator"] <= max_values[3]
    )
]

brute_force_ids = set(brute_force_results["Id"])

# Συγκρίνουμε τα αποτελέσματα των δύο μεθόδων
missing_ids = brute_force_ids - kd_ids
extra_ids = kd_ids - brute_force_ids

print("\nΕΛΕΓΧΟΣ ΟΡΘΟΤΗΤΑΣ KD-TREE")

print("\nΑΡΙΘΜΟΣ ΑΠΟΤΕΛΕΣΜΑΤΩΝ")
print("KD-Tree:", len(kd_ids))
print("Απλή σάρωση:", len(brute_force_ids))

print("\nΕΛΛΕΙΠΟΝΤΑ ΑΠΟΤΕΛΕΣΜΑΤΑ:", len(missing_ids))
print("ΕΠΙΠΛΕΟΝ ΑΠΟΤΕΛΕΣΜΑΤΑ:", len(extra_ids))

# Εμφανίζουμε αν τα αποτελέσματα συμφωνούν
if kd_ids == brute_force_ids:
    print("\nΕΠΙΤΥΧΙΑ: Τα αποτελέσματα είναι ίδια!")
else:
    print("\nΑΠΟΤΥΧΙΑ: Τα αποτελέσματα διαφέρουν.")

    print("\nΠΡΩΤΑ ΕΛΛΕΙΠΟΝΤΑ ΑΝΑΓΝΩΡΙΣΤΙΚΑ:")
    print(list(missing_ids)[:10])

    print("\nΠΡΩΤΑ ΕΠΙΠΛΕΟΝ ΑΝΑΓΝΩΡΙΣΤΙΚΑ:")
    print(list(extra_ids)[:10])
