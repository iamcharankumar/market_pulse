import schedule
import time
from datetime import datetime
from typing import Callable


class Scheduler:
    def __init__(self):
        self.jobs = []

    """
    Schedule a job at specific time
    """

    def add_job(self, time_str: str, job_func: Callable, session_name: str):
        # Schedule the job at the specified time
        getattr(schedule.every().day.at(time_str), "do")(job_func, session_name)
        # Store for reference
        self.jobs.append(
            {
                "time": time_str,
                "session": session_name,
                "next_run": f"Today at: {time_str}",
            }
        )

    """
    Keep the scheduler running
    """

    def run(self):
        print("Market Pulse Scheduler Started")
        print("Next runs:")
        for job in self.jobs:
            print(f"   {job['session']}: {job['next_run']}")
        print("\nWaiting for scheduled times...\n")

        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
