#!/usr/bin/env python3

import requests
import json
from typing import Dict, List, Optional
import time

class CornellCourseViewer:
    BASE_URL = "https://classes.cornell.edu/api/2.0"
    
    def __init__(self, roster: str = "FA25"):
        self.roster = roster
        self.subjects = []
        self.courses = {}
    
    def get_subjects(self) -> List[Dict]:
        """Fetch all available subjects for the roster"""
        url = f"{self.BASE_URL}/config/subjects.json"
        params = {"roster": self.roster}
        
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            self.subjects = data.get("data", {}).get("subjects", [])
            return self.subjects
        return []
    
    def get_courses_for_subject(self, subject: str) -> List[Dict]:
        """Fetch all courses for a specific subject"""
        url = f"{self.BASE_URL}/search/classes.json"
        params = {
            "roster": self.roster,
            "subject": subject
        }
        
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            return data.get("data", {}).get("classes", [])
        return []
    
    def get_all_courses(self, delay: float = 0.5) -> Dict[str, List[Dict]]:
        """Fetch all courses for all subjects (with rate limiting)"""
        if not self.subjects:
            self.get_subjects()
        
        for subject in self.subjects:
            subject_code = subject.get("value", "")
            if subject_code:
                print(f"Fetching courses for {subject_code}...")
                courses = self.get_courses_for_subject(subject_code)
                self.courses[subject_code] = courses
                time.sleep(delay)  # Be nice to the API
        
        return self.courses
    
    def save_to_json(self, filename: str = "cornell_courses.json"):
        """Save all course data to a JSON file"""
        with open(filename, 'w') as f:
            json.dump({
                "roster": self.roster,
                "subjects": self.subjects,
                "courses": self.courses
            }, f, indent=2)
        print(f"Data saved to {filename}")
    
    def print_course_summary(self):
        """Print a summary of courses by subject"""
        total_courses = 0
        for subject, courses in self.courses.items():
            course_count = len(courses)
            total_courses += course_count
            print(f"{subject}: {course_count} courses")
        
        print(f"\nTotal: {total_courses} courses across {len(self.courses)} subjects")
    
    def search_courses(self, search_term: str) -> List[Dict]:
        """Search for courses by title or description"""
        results = []
        search_lower = search_term.lower()
        
        for subject, courses in self.courses.items():
            for course in courses:
                title = course.get("titleLong", "").lower()
                description = course.get("description", "").lower()
                
                if search_lower in title or search_lower in description:
                    results.append({
                        "subject": subject,
                        "catalogNbr": course.get("catalogNbr", ""),
                        "title": course.get("titleLong", ""),
                        "credits": course.get("enrollGroups", [{}])[0].get("unitsMinimum", ""),
                        "description": course.get("description", "")[:200] + "..."
                    })
        
        return results


def main():
    # Example usage
    viewer = CornellCourseViewer("FA25")
    
    print("Fetching subjects...")
    subjects = viewer.get_subjects()
    print(f"Found {len(subjects)} subjects\n")
    
    print("\nFetching all courses (this will take a few minutes)...")
    all_courses = viewer.get_all_courses()
    viewer.print_course_summary()
    viewer.save_to_json()

if __name__ == "__main__":
    main()