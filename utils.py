"""_This file contains useful classes that can be accessed from all data structures._
"""
import csv

class Review:
    """This class was designed specifically based on the data from the project dataset.
    ### SQLITE code from the file:
    ```
    CREATE TABLE Reviews (
    Id INTEGER PRIMARY KEY,
    ProductId TEXT,
    UserId TEXT,
    ProfileName TEXT,
    HelpfulnessNumerator INTEGER,
    HelpfulnessDenominator INTEGER,
    Score INTEGER,
    Time INTEGER,
    Summary TEXT,
    Text TEXT);
    ```
    """
    def __init__(self,
                rev_id: int,
                product_id: str,
                user_id: str,
                profile_name: str,
                helpfulness_numerator: int,
                helpfulness_denominator: int,
                score: int,
                time: int,
                summary: str,
                text: str):
        # I replaced id with rev_id because id is apparently a function and I didn't want to shadow it and cause bugs later
        self.rev_id = rev_id
        self.product_id = product_id
        self.user_id = user_id
        self.profile_name = profile_name
        self.helpfulness_numerator = helpfulness_numerator
        self.helpfulness_denominator = helpfulness_denominator
        self.score = score
        self.time = time
        self.summary = summary
        self.text = text
    def __repr__(self):
        return f"Review({self.rev_id}, {self.product_id}, {self.user_id}, {self.profile_name}, {self.helpfulness_numerator}, {self.helpfulness_denominator}, {self.score}, {self.time}, {self.summary}, {self.text})"

def import_data(filename:str='Reviews') -> list[Review]:
        # while testing, please check to see if we need something to differentiate between two reviews (other than the object itself)
        # in that case, this method should return a dict[int, Review] where int is the rev_id
        path = f"archive/{filename}.csv"
        try:
            with open(path, newline='', encoding='utf-8') as csvfile:
                data = []
                reader = csv.reader(csvfile)
                for row in reader:
                    if row[0] == 'Id': continue
                    data.append(Review(
                        row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9]
                    ))
            return data
        except FileNotFoundError:
            print(f"Warning: File with filepath {path} was not found! Returned empty set. Please check to see that the file actually exists in that directory. (See this class's docstring for more info.)")
            return []
    def to_point(self) -> tuple:
        """This function turns a Review into a 4D point for our rectangles and trees. I used the four properties in the project instructions."""
        return (self.score, self.time, self.helpfulness_numerator, self.helpfulness_denominator)

def import_data(filename:str='Reviews') -> list[Review]:
        # while testing, please check to see if we need something to differentiate between two reviews (other than the object itself)
        # in that case, this method should return a dict[int, Review] where int is the rev_id
        path = f"data/{filename}.csv"
        try:
            with open(path, newline='', encoding='utf-8') as csvfile:
                data = []
                reader = csv.reader(csvfile)
                for row in reader:
                    if row[0] == 'Id': continue
                    data.append(Review(
                        int(row[0]), row[1], row[2], row[3], int(row[4]), int(row[5]), int(row[6]), int(row[7]), row[8], row[9]
                    ))
            return data
        except FileNotFoundError:
            print(f"Warning: File with filepath {path} was not found! Returned empty set. Please check to see that the file actually exists in that directory. (See this class's docstring for more info.)")
            return []

def normalize(value, min, max) -> float:
    """For better graphic representation, this function can help normalize any value to a percentage (between 0 and 1)
    of the range (min, max). I propose we use it when saving data to our trees (for normalizing the rectangle points)."""
    try:
        return (value - min) / (max - min)
    except ZeroDivisionError:
        # no point in normalizing when all values are the same
        return 1.0


# test
data = import_data()
print(data[0])
print(data[1])