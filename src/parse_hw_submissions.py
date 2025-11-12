#!/usr/bin/env python3
import sys
import csv
import os

from typing import Optional
sys.stdout.reconfigure(encoding='utf-8', errors='replace')  # or 'ignore'

class Student:
    def __init__(self):
        self.name: str = ""
        self.member_id: int = -1
        self.personal_id: str = ""
        self.email: str = ""
        self.panther_id: int = -1
        self.university: str = ""
        self.assignments: list[Assignment] = []

class Assignment:
    def __init__(self):
        self.unit: str = ""
        self.time_stamp: str = ""
        self.time_spent: str = ""
        self.problem_set: str = ""
        self.list_of_problems: list[str] = []

class State_Tracker:
    def __init__(self):
        self.roster: dict[str, Student] = {}
        self.current_student: Student = None
        self.current_assignment: Assignment = None

def verify_data(tracker: State_Tracker, col_index: int, csv_data: str):
    match col_index:
        case 0:
            if csv_data not in tracker.roster:
                new_student = Student()
                tracker.roster[csv_data] = new_student
                tracker.current_student = new_student
            else:
                tracker.current_student = tracker.roster[csv_data]
    
        case 1:
            new_assigment = Assignment()
            new_assigment.unit = csv_data
            tracker.current_student.assignments.append(new_assigment)
            tracker.current_assignment = new_assigment
        case 2:
            tracker.current_assignment.time_stamp = csv_data
        
        case 3:
            # print(csv_data)
            tracker.current_student.personal_id = csv_data
        
        case 4:
            tracker.current_student.name = csv_data
        case 5:
            tracker.current_student.email = csv_data
        
        case 6:
            tracker.current_student.panther_id = csv_data
        
        case 7:
            tracker.current_student.university = csv_data
        case 8:
            tracker.current_assignment.unit = csv_data
        
        case 9:
            tracker.current_assignment.problem_set = csv_data
        
        case 10:
            tracker.current_assignment.time_spent = csv_data
        case _:
            if csv_data.strip().lower() != "n/a":
                tracker.current_assignment.list_of_problems.append(csv_data)

def parse_submissions(all_submissions: str, question_number: int) -> str:
    # Trim anything that is before the first quote.
    start = all_submissions.find('def ')
    if start == -1:
        # print(all_submissions)
        # raise Exception('Is that really a submission? Couldn\'t find a def')
        # In the case where we don't find 'def', we just return a generic problem #.
        return "Problem # " + str(question_number)
    
    # If we found def, let's get the function name to start.
    # Since def is 3 characters, 
    name_start = start + 4
    paren_index = all_submissions.find('(', name_start)


    if paren_index != -1:
        function_name = all_submissions[name_start: paren_index]
        if function_name != "__init__":
            print(all_submissions[name_start: paren_index])
            return function_name

    return "Problem_" + str(question_number)

def main():
    # We need to take a CSV file
    # as the first argument
    if len(sys.argv) == 1 or len(sys.argv) > 2:
        print(f"Usage {sys.argv[0]} [csv_file]")
        sys.exit(1)

    # Provided the # of arguments are correct, we
    # then need to check to see if the last 3 chars
    # are valid.
    file_name: str = sys.argv[1]
    if len(file_name) < 5:
        print(f"INVALID file name {file_name}")
        sys.exit(1)
    
    elif file_name[-4:] != '.csv':
        print(f"{file_name} does not have .csv extension!")
        sys.exit(1)

    # Once we validate that this is a proper csv file by name.
    # Now we just need to parse it.

    with open(file_name, newline="", encoding="utf-8") as file:
        state_tracker = State_Tracker()
        file_data = csv.reader(file)

        # Ok, so this is how I omit the rows.
        # I want to skip the first 3 rows all together.
        next(file_data, None)
        next(file_data, None)
        next(file_data, None)
        for row_index, row in enumerate(file_data):
            for column, data in enumerate(row):
                verify_data(state_tracker, column, data)
        for key, student in state_tracker.roster.items():
            user_directory = student.name.replace(" ", "_")
            base_directory = "output/" + user_directory + "/"
            for assignment in student.assignments:
                unit_directory = assignment.unit.replace(" ", "_")

                problem_set = assignment.problem_set.replace(" ", "_")
                problem_set = problem_set.replace(":", "")
                for num, problem in enumerate(assignment.list_of_problems):
                    problem_name = parse_submissions(problem, num)
                    absolute_file_path = f"{base_directory}{unit_directory}/{problem_set}/{problem_name}.py"
                    directory = os.path.dirname(absolute_file_path)

                    if directory:  
                        os.makedirs(directory, exist_ok=True)
                    with open(absolute_file_path, "w", encoding="utf-8", newline="") as problem_file:
                        problem_file.write(problem)

                    # This is just for debugging so I know where my program fails if it does.
                    print(f"{base_directory}{unit_directory}/{problem_set}/{problem_name}")

if __name__ == '__main__':
    main()