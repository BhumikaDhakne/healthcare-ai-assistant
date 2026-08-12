class DirectoryService:

    TEAM_DIRECTORY = {

    "Customer Support": "support@company.com",

    "Diagnostics Operations": "diagnostics@company.com",

    "Pharmacy Operations": "pharmacy@company.com",

    "Claims Operations": "claims.operations@example.com",

    "Cashless Operations": "cashless@company.com",

    "Inventory Management": "inventory@company.com",

    "Hospital Operations": "hospital@company.com",

    "Provider Network": "provider@company.com"

    }

    def get_email(self, team_name: str):

        return self.TEAM_DIRECTORY.get(team_name)
