from datetime import date
from typing import List, Dict


def get_dummy_emails(start_date: str, end_date: str) -> List[Dict[str, str]]:

    sample = [
        {
            "name": "Ava Green",
            "email": "ava.green@example.com",
            "subject": "Sprint Retrospective Notes",
            "body": "Thanks team — here are the notes from today's retrospective. Please review."
        },
        {
            "name": "Ethan Brown",
            "email": "ethan.brown@example.com",
            "subject": "Deployment Notice",
            "body": "The deployment will happen tonight at 11:00 PM. Expect a short downtime window."
        },
        {
            "name": "Maya Patel",
            "email": "maya.patel@example.com",
            "subject": "Invoice for Services",
            "body": "Attached invoice for the recent work. Let me know if you need any clarification."
        },
        {
            "name": "Liam Thompson",
            "email": "liam.thompson@example.com",
            "subject": "Welcome Guide",
            "body": "Welcome! Please find the onboarding guide attached and confirm your start date."
        },
    ]

    for item in sample:
        item.update({
            "start_date": start_date,
            "end_date": end_date,
            "emails_count": len(sample)
        })

    return sample
