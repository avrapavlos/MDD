
import pandas as pd
from pathlib import Path
import sys
import math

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

def check_id_map(tree):

    # Συγκεντρώνουμε όλα τα IDs που υπάρχουν πραγματικά στο δέντρο
    tree_ids = set()
    stack = []

    if tree.root is not None:
        stack.append(tree.root)

    while stack:
        node = stack.pop()

        tree_ids.add(node.review_id)

        if node.left is not None:
            stack.append(node.left)

        if node.right is not None:
            stack.append(node.right)

    # Συγκρίνουμε τα IDs του δέντρου με αυτά του λεξικού
    map_ids = set(tree.id_map.keys())

    missing = tree_ids - map_ids
    extra = map_ids - tree_ids

    # Ελέγχουμε και αν οι αναφορές δείχνουν στους σωστούς κόμβους
    wrong_references = []

    for review_id in tree_ids:
        if tree.id_map.get(review_id) is not find_node(tree.root, review_id):
            wrong_references.append(review_id)

    print("\nID_MAP CONSISTENCY TEST")
    print("IDs στο δέντρο:", len(tree_ids))
    print("IDs στο λεξικό:", len(map_ids))
    print("Ελλείποντα IDs:", missing)
    print("Επιπλέον IDs:", extra)
    print("Λανθασμένες αναφορές:", wrong_references)

    return not missing and not extra and not wrong_references


def find_node(root, review_id):

    if root is None:
        return None

    stack = [root]

    while stack:
        node = stack.pop()

        if node.review_id == review_id:
            return node

        if node.left is not None:
            stack.append(node.left)

        if node.right is not None:
            stack.append(node.right)

    return None


