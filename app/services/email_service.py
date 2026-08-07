import os
import smtplib

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


class EmailService:

    def send_email(
        self,
        recipient: str,
        subject: str,
        body: str
    ) -> bool:

        try:

            email = EmailMessage()

            email["From"] = os.getenv("EMAIL_ADDRESS")
            email["To"] = recipient
            email["Subject"] = subject

            email.set_content(body)

            with smtplib.SMTP("smtp.gmail.com", 587) as smtp:

                smtp.starttls()

                smtp.login(
                    os.getenv("EMAIL_ADDRESS"),
                    os.getenv("EMAIL_PASSWORD")
                )
                print("Email:", os.getenv("EMAIL_ADDRESS"))
                print("Password Length:", len(os.getenv("EMAIL_PASSWORD")))
                smtp.send_message(email)

            print("=" * 50)
            print("EMAIL SENT SUCCESSFULLY")
            print("=" * 50)

            return True

        except Exception as e:

            print(e)

            return False

        