class SQLValidator:
    ALLOWED=(
        "select",
        "with",
        "explain"
    )

    BLOCKED=(
        "insert",
        "update",
        "delete",
        "drop",
        "alter",
        "truncate",
        "create",
        "grant",
        "revoke"
    )

    def validate(self,sql: str)-> bool:
        query=sql.strip().lower()

        if not query.startswith(self.ALLOWED):
            return False
        
        for keyword in self.BLOCKED:
            if keyword in query:
                return False
            
        return True