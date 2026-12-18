from pathlib import Path
import sys
import random
import heapq
import math
from collections import Counter
from rect import Rect

rng = random.Random(42)   # fixed seed, so a failure can be reproduced
failures = []             # names of failed checks; the script exits with an error if not empty


def report(name, ok, details=""):
    print(f"[{'OK' if ok else 'FAIL'}] {name}" + (f": {details}" if details and not ok else ""))
    if not ok:
        failures.append(name)


def brute_range(reviews, min_values, max_values):
    """Brute-force scan. Deliberately does NOT use Rect or to_point, so a bug there cannot hide."""
    return {
        r.rev_id for r in reviews
        if min_values[0] <= r.score <= max_values[0]
        and min_values[1] <= r.time <= max_values[1]
        and min_values[2] <= r.helpfulness_numerator <= max_values[2]
        and min_values[3] <= r.helpfulness_denominator <= max_values[3]
    }


def random_query(reviews):
    """Box spanned by two random reviews (so it is never empty and the sizes vary)."""
    a, b = rng.choice(reviews).to_point(), rng.choice(reviews).to_point()
    return tuple(map(min, a, b)), tuple(map(max, a, b))


# Βρίσκουμε τον κεντρικό φάκελο του έργου
project_root = Path(__file__).resolve().parents[1]

# Προσθέτουμε τον κεντρικό φάκελο στις διαδρομές αναζήτησης
sys.path.insert(0, str(project_root))

# Εισάγουμε τη δομή R-Tree
from r_tree import rTree, rEntry
from utils import Review, import_data
from rect import Rect

# Ορίζουμε τη διαδρομή του προετοιμασμένου dataset
file_path = project_root / "data" / "prepared_reviews.csv"

# Ελέγχουμε αν υπάρχει το αρχείο
if not file_path.is_file():
    raise FileNotFoundError(
        f"Δεν βρέθηκε το αρχείο:\n{file_path}\n"
        "Εκτέλεσε πρώτα το prepare_dataset.py."
    )

data = import_data(str(file_path))

id_counts = Counter(r.rev_id for r in data)
dupes = [i for i, c in id_counts.items() if c > 1]
report("Unique Ids in the dataset", not dupes, f"{len(dupes)} duplicates, e.g. {dupes[:5]}")
report("Dataset is not empty", len(data) > 0, "import_data returned [] (wrong path?)")

# Δημιουργούμε τα σημεία του R-Tree
tree = rTree()
for review in data:
    tree.insert(rEntry(review))

leaf_ids = Counter(e.data.rev_id for e in tree.leaf_entries())
report("tree.size == len(data)", tree.size == len(data), f"{tree.size} vs {len(data)}")
report("Each review stored exactly once", leaf_ids == id_counts,
       f"missing={len(set(id_counts) - set(leaf_ids))}, "
       f"duplicated={sum(1 for c in leaf_ids.values() if c > 1)}")
def check_structure(tree):
    errors, warnings = [], []
    leaf_depths = set()

    def visit(node, depth):
        n = len(node.entries)
        if node is tree.root:
            if node.parent is not None:
                errors.append("root has a parent")
            if not node.is_leaf and n < 2:
                errors.append(f"internal root has {n} entries (< 2)")
            if n > tree.max_epn:
                errors.append(f"root overflows: {n} > M")
        elif not (tree.min_epn <= n <= tree.max_epn):
            errors.append(f"node at depth {depth} has {n} entries (allowed {tree.min_epn}..{tree.max_epn})")

        if node.is_leaf:
            leaf_depths.add(depth)
            for e in node.entries:
                if e.data is None or e.child is not None:
                    errors.append("leaf contains a non-leaf entry")
                elif e.point != e.data.to_point() or e.rect.min_vals != e.point or e.rect.max_vals != e.point:
                    errors.append(f"leaf entry {e.data.rev_id}: point/rect do not match its review")
        else:
            for e in node.entries:
                if e.child is None:
                    errors.append("internal node contains a leaf entry")
                    continue
                if e.child.parent is not node:
                    errors.append(f"wrong parent pointer at depth {depth + 1}")
                real = e.child.mbr()
                if not e.rect.contains(real):
                    errors.append(f"entry rect does not cover its child (depth {depth})")
                elif e.rect.min_vals != real.min_vals or e.rect.max_vals != real.max_vals:
                    warnings.append(f"entry rect is not tight (depth {depth})")
                visit(e.child, depth + 1)

    visit(tree.root, 1)
    if len(leaf_depths) > 1:
        errors.append(f"leaves at different depths: {sorted(leaf_depths)}")
    elif leaf_depths and leaf_depths != {tree.height()}:
        errors.append(f"leaf depth {leaf_depths} != tree.height() {tree.height()}")
    return errors, warnings


errors, warnings = check_structure(tree)
report("Structural invariants", not errors, f"{len(errors)} errors, first: {errors[:3]}")
if warnings:
    print(f"  (warning: {len(warnings)} non-tight MBRs, e.g. {warnings[:2]})")

def check_range(name, min_values, max_values, reviews=data):
    got = [e.data.rev_id for e in tree.range_query(min_values, max_values)]
    expected = brute_range(reviews, min_values, max_values)
    ok = len(got) == len(set(got)) and set(got) == expected   # also catches duplicate results
    report(name, ok, f"tree={len(got)} (unique {len(set(got))}), brute={len(expected)}")
    return ok

# random boxes
bad = 0
for i in range(30):
    mins, maxs = random_query(data)
    got = {e.data.rev_id for e in tree.range_query(mins, maxs)}
    if got != brute_range(data, mins, maxs):
        bad += 1
        print("  failed query:", mins, maxs)
report("30 random range queries", bad == 0, f"{bad} failed")

# edge cases
all_pts = [r.to_point() for r in data]
global_min = tuple(map(min, *all_pts))
global_max = tuple(map(max, *all_pts))
check_range("Whole space returns everything", global_min, global_max)
p = rng.choice(data).to_point()
check_range("Degenerate box (a single point)", p, p)
check_range("Box outside the data returns nothing",
            tuple(v + 1 for v in global_max), tuple(v + 2 for v in global_max))
check_range("Box touching the border (inclusive bounds)", global_max, global_max)

bad = 0
for r in rng.sample(data, 200):
    found = tree.match(r.to_point())
    if not any(e.data is r for e in found):
        bad += 1
    elif {e.data.rev_id for e in found} != brute_range(data, r.to_point(), r.to_point()):
        bad += 1
report("match() finds 200 random reviews", bad == 0, f"{bad} failed")
def check_knn(point, k):
    res = tree.knn(point, k)
    got = [math.dist(e.point, point) for e in res]
    expected = heapq.nsmallest(k, (math.dist(r.to_point(), point) for r in data))
    ok = (len(res) == min(k, len(data))
          and got == sorted(got)                                         # ascending
          and all(math.isclose(a, b) for a, b in zip(got, expected)))
    return ok, got[:3], expected[:3]

bad = 0
for k in (1, 5, 20):
    for _ in range(5):
        q = rng.choice(data).to_point()
        ok, g, e = check_knn(q, k)
        if not ok:
            bad += 1
            print(f"  kNN k={k} at {q}: tree {g} vs brute {e}")
report("kNN (15 queries, k=1/5/20)", bad == 0, f"{bad} failed")
ok, *_ = check_knn(global_max, len(data) + 10)
report("kNN with k > size returns all", ok)

# Ορίζουμε τα όρια της αναζήτησης
min_values = (3, 1200000000, 0, 1)
max_values = (5, 1350000000, 5, 10)

# Εκτελούμε αναζήτηση περιοχής στο R-Tree
r_results = tree.range_query(min_values, max_values)

# Παίρνουμε τα αναγνωριστικά των αποτελεσμάτων
r_ids = {
    node.data.rev_id for node in r_results
}

# Εκτελούμε την ίδια αναζήτηση με απλή σάρωση του dataset
brute_force_ids = brute_range(data, min_values, max_values)

# Συγκρίνουμε τα αποτελέσματα των δύο μεθόδων
missing_ids = brute_force_ids - r_ids
extra_ids = r_ids - brute_force_ids

print("\nΕΛΕΓΧΟΣ ΟΡΘΟΤΗΤΑΣ R-TREE")

print("\nΑΡΙΘΜΟΣ ΑΠΟΤΕΛΕΣΜΑΤΩΝ")
print("R-Tree:", len(r_ids))
print("Απλή σάρωση:", len(brute_force_ids))

print("\nΕΛΛΕΙΠΟΝΤΑ ΑΠΟΤΕΛΕΣΜΑΤΑ:", len(missing_ids))
print("ΕΠΙΠΛΕΟΝ ΑΠΟΤΕΛΕΣΜΑΤΑ:", len(extra_ids))

# Εμφανίζουμε αν τα αποτελέσματα συμφωνούν
if r_ids == brute_force_ids:
    print("\nΕΠΙΤΥΧΙΑ: Τα αποτελέσματα είναι ίδια!")
else:
    print("\nΑΠΟΤΥΧΙΑ: Τα αποτελέσματα διαφέρουν.")

    print("\nΠΡΩΤΑ ΕΛΛΕΙΠΟΝΤΑ ΑΝΑΓΝΩΡΙΣΤΙΚΑ:")
    print(list(missing_ids)[:10])

    print("\nΠΡΩΤΑ ΕΠΙΠΛΕΟΝ ΑΝΑΓΝΩΡΙΣΤΙΚΑ:")
    print(list(extra_ids)[:10])
    
victims = rng.sample(data, 1000)
victim_ids = {r.rev_id for r in victims}
report("delete() returns True for 1000 existing reviews", all(tree.delete(r) for r in victims))
report("delete() again returns False", not any(tree.delete(r) for r in victims[:50]))

remaining = [r for r in data if r.rev_id not in victim_ids]
leaf_ids = {e.data.rev_id for e in tree.leaf_entries()}
report("Size after delete", tree.size == len(remaining) == len(leaf_ids))
report("Deleted reviews are gone", not (victim_ids & leaf_ids))
errors, _ = check_structure(tree)
report("Invariants after delete", not errors, f"{errors[:3]}")

bad = sum(
    {e.data.rev_id for e in tree.range_query(*q)} != brute_range(remaining, *q)
    for q in (random_query(remaining) for _ in range(15))
)
report("Range queries after delete", bad == 0, f"{bad} failed")

# update: change a review's coordinates, then it must be found at the new point only
r = rng.choice(remaining)
old_point = r.to_point()
new_score = 1 if r.score != 1 else 5
report("update() returns True", tree.update(r, score=new_score))
report("Found at the new point", any(e.data is r for e in tree.match(r.to_point())))
report("Not at the old point", not any(e.data is r for e in tree.match(old_point)))
report("Size unchanged after update", tree.size == len(remaining))
