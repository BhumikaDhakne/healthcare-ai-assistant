class EmailService:

    def send_email(
        self,
        recipient: str,
        subject: str,
        body: str
    ) -> bool:

        try:

            print("=" * 50)
            print("EMAIL SERVICE")
            print(f"Recipient : {recipient}")
            print(f"Subject   : {subject}")
            print(f"Body      : {body}")
            print("=" * 50)

            return True

        except Exception as e:

            print(e)

            return False